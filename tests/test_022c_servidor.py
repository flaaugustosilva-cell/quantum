"""Testes do servidor do guardião (Etapa 02.2, pacote 02.2c).

O servidor roda num fio: `AF_UNIX` numa pasta temporária, ou `AF_PIPE` com nome aleatório no Windows (é lá que o
Flavio roda o verificador). Nenhum teste usa rede, `dados/` nem a pasta real do guardião.
"""

import ast
import json
import os
import tempfile
import threading
import time
import unittest
from multiprocessing import connection
from pathlib import Path

from guardiao import auditoria as A
from guardiao import protocolo as P
from guardiao import servidor as S

RAIZ = Path(__file__).resolve().parent.parent
FAMILIA = "AF_PIPE" if os.name == "nt" else "AF_UNIX"
SEM_CANAL = FAMILIA not in connection.families


def endereco_teste(pasta):
    if FAMILIA == "AF_PIPE":
        return r"\\.\pipe\qg-teste-" + P.nova_sessao()
    return os.path.join(pasta, "g.sock")


def dados_ok(texto="feito"):
    return {"executada": True, "decisao": "executada", "estado_execucao": "concluida", "erro": None,
            "resultado": texto, "hash": None, "verificacao": None}


class Agente:
    """Cliente mínimo de teste (a PortaGuardiao de verdade é a 02.2d)."""

    def __init__(self, endereco, chave):
        self.con = connection.Client(endereco, family=FAMILIA, authkey=chave)
        self.sessao = P.nova_sessao()
        self.contador = P.Contador()
        self.seq_guardiao = None

    def enviar(self, tipo, **campos):
        self.con.send_bytes(P.codificar(P.montar(tipo, self.sessao, self.contador.proximo(), **campos)))

    def receber(self, tempo=5):
        if not self.con.poll(tempo):
            raise AssertionError("o guardião não respondeu")
        msg = P.decodificar(self.con.recv_bytes(P.MAX_MENSAGEM))
        if self.seq_guardiao is None:
            self.seq_guardiao = P.Sequencia(msg["sessao"])
        assert self.seq_guardiao.conferir(msg) is None, "resposta do guardião fora de ordem"
        return msg

    def ola(self):
        self.enviar("ola", origem="teste")
        return self.receber()

    def propor(self, pedido_id, ferramenta="criar_nota"):
        self.enviar("propor", id=pedido_id, ferramenta=ferramenta, argumentos={"nome": "a"}, motivo="teste",
                    efeitos={"le": False, "processa": "nenhum", "transmite": None}, risco=None)

    def fechar(self):
        self.con.close()


@unittest.skipIf(SEM_CANAL, "canal local indisponível neste sistema")
class BaseServidor(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.pasta = os.path.join(self._tmp.name, "dados_guardiao")
        self.execucoes = []
        self.comecou = threading.Event()
        self.liberar = threading.Event()
        self.liberar.set()
        self.cancelamentos = []
        self.freios = []
        self.avisos = []
        self.guardiao = None

    def tearDown(self):
        self.liberar.set()
        if self.guardiao is not None:
            self.guardiao.parar()
        self._tmp.cleanup()

    def executar(self, msg, cancelado):
        self.execucoes.append(msg["id"])
        self.cancelamentos.append(cancelado)
        self.comecou.set()
        self.liberar.wait(10)
        return dados_ok()

    def subir(self, executar=None, endereco=None, tempo=S.TEMPO_AUTENTICACAO_S):
        endereco = endereco or endereco_teste(self._tmp.name)
        self.guardiao = S.Guardiao(endereco, executar or self.executar, lambda m, c: dados_ok("desfeito"),
                                   lambda: [{"codigo": "a1b2c3d4e5f6", "ferramenta": "criar_nota"}], self.pasta,
                                   familia=FAMILIA, ao_frear=lambda: self.freios.append(time.monotonic()),
                                   avisar=self.avisos.append, tempo_autenticacao=tempo).iniciar()
        self.endereco = endereco
        return self.guardiao

    def reiniciar(self):
        self.guardiao.parar()
        self.guardiao = None
        return self.subir()

    def esperar(self, condicao, tempo=5):
        limite = time.monotonic() + tempo
        while time.monotonic() < limite:
            if condicao():
                return True
            time.sleep(0.02)
        return False

    def agente(self):
        return Agente(self.endereco, A.ler_chave(self.pasta))

    def eventos(self):
        with open(os.path.join(self.pasta, A.ARQUIVO), encoding="utf-8") as f:
            return [json.loads(l) for l in f if l.strip()]


class TestParadaTerminaDeGravar(BaseServidor):
    """26/12/2026: `parar` voltava com fios ainda gravando na auditoria, depois de `guardiao_fim`."""

    def conferir_fim(self):
        self.assertEqual(self.eventos()[-1]["tipo"], "guardiao_fim")
        self.assertEqual([f for f in self.guardiao._fios if f.is_alive()], [])

    def test_espera_a_desconexao_ser_gravada(self):
        g = self.subir()
        original = g.auditoria.registrar
        entrou = threading.Event()

        def lento(tipo, dados=None):
            if tipo == "desconexao":
                entrou.set()
                time.sleep(0.4)
            return original(tipo, dados)
        g.auditoria.registrar = lento
        ag = self.agente()
        ag.ola()
        ag.fechar()
        self.assertTrue(entrou.wait(5))
        self.assertTrue(g.parar())
        self.assertIn("desconexao", [e["tipo"] for e in self.eventos()])
        self.conferir_fim()

    def test_agente_ligado_e_parado_nao_segura_a_parada(self):
        g = self.subir()
        ag = self.agente()
        self.addCleanup(ag.fechar)
        ag.ola()
        inicio = time.monotonic()
        self.assertTrue(g.parar())
        self.assertLess(time.monotonic() - inicio, S.TEMPO_PARADA_S)
        self.conferir_fim()

    def test_conexao_calada_nao_segura_a_parada_nem_conta_como_recusa(self):
        g = self.subir()
        muda = connection.Client(self.endereco, family=FAMILIA)
        self.addCleanup(muda.close)
        self.assertTrue(self.esperar(lambda: g._fios))
        self.assertTrue(g.parar())
        self.assertNotIn("autenticacao_recusada", [e["tipo"] for e in self.eventos()])
        self.conferir_fim()

    def test_acao_demorada_nao_e_cortada_nem_anunciada_como_fim(self):
        self.liberar.clear()
        g = self.subir()
        ag = self.agente()
        self.addCleanup(ag.fechar)
        ag.ola()
        ag.propor(P.novo_id())
        self.assertTrue(self.comecou.wait(5))
        self.assertFalse(g.parar())
        with self.assertRaises(OSError):                     # o endereço segue ocupado: nenhum outro guardião na mesma auditoria
            S.Guardiao(g.endereco, None, None, None, g.auditoria.pasta, familia=g.familia)
        self.assertTrue(self.cancelamentos[0].is_set())
        self.assertNotIn("guardiao_fim", [e["tipo"] for e in self.eventos()])
        self.liberar.set()
        self.assertTrue(g.parar())
        tipos = [e["tipo"] for e in self.eventos()]
        self.assertLess(tipos.index("resultado"), tipos.index("guardiao_fim"))
        self.conferir_fim()
        with self.assertRaises(RuntimeError):
            g._novo_fio("teste", lambda: None)

    def test_envio_preso_e_solto_fechando_o_canal(self):
        g = self.subir()
        ag = self.agente()                          # nunca lê o que o guardião manda
        self.addCleanup(ag.fechar)
        ag.enviar("ola", origem="teste")
        self.assertTrue(self.esperar(lambda: g._ativa is not None))
        con = g._ativa
        enviados = []

        def encher():
            while g._enviar(con, "erro", id=None, erro="ocupado"):
                enviados.append(1)
        g._novo_fio("teste-envio", encher)

        def preso():
            antes = len(enviados)
            time.sleep(0.2)
            return antes and len(enviados) == antes
        self.assertTrue(self.esperar(preso, 10))
        if os.name == "nt":                         # onde o guardião roda: fechar o pipe solta o envio
            self.assertTrue(g.parar())
        else:                                       # no Linux só o outro lado solta: a parada não pode mentir
            self.assertFalse(g.parar())
            self.assertNotIn("guardiao_fim", [e["tipo"] for e in self.eventos()])
            ag.fechar()
            self.assertTrue(self.esperar(lambda: not [f for f in g._fios if f.is_alive()]))
            self.assertTrue(g.parar())
        self.conferir_fim()

    def test_fio_do_celular_sai_na_parada(self):
        self.liberar.clear()
        g = self.subir()
        ag = self.agente()
        self.addCleanup(ag.fechar)
        ag.ola()
        ag.propor(P.novo_id())
        self.assertTrue(self.comecou.wait(5))
        self.assertTrue(g.enviar_ao_celular(None))
        self.assertIn("guardiao-celular", [f.name for f in g._fios])
        self.liberar.set()
        self.assertTrue(g.parar())
        self.assertFalse(g.enviar_ao_celular(None))
        self.conferir_fim()

    def test_fio_que_nao_nasce_devolve_a_vaga(self):
        g = self.subir()
        original, falhas = g._novo_fio, []

        def falhar(nome, *resto):
            falhas.append(nome)
            raise RuntimeError("sem fio")
        g._novo_fio = falhar
        for i in range(S.AUTENTICACOES_PENDENTES + 2):
            connection.Client(self.endereco, family=FAMILIA).close()
            self.assertTrue(self.esperar(lambda: len(falhas) > i))
        g._novo_fio = original
        ag = self.agente()
        self.addCleanup(ag.fechar)
        self.assertEqual(ag.ola()["tipo"], "pronto")
        g._novo_fio = falhar
        ag.propor(P.novo_id())
        self.assertEqual(ag.receber()["dados"]["decisao"], "recusada_falha_porta")
        self.assertIsNone(g._em_curso)
        self.assertEqual(self.execucoes, [])


class TestConexao(BaseServidor):
    def test_ola_pronto_e_execucao(self):
        self.subir()
        ag = self.agente()
        self.assertEqual(ag.ola()["tipo"], "pronto")
        pid = P.novo_id()
        ag.propor(pid)
        resp = ag.receber()
        self.assertEqual((resp["tipo"], resp["id"], resp["dados"]["decisao"]), ("resultado", pid, "executada"))
        tipos = [e["tipo"] for e in self.eventos()]
        self.assertLess(tipos.index("inicio_execucao"), tipos.index("resultado"))
        ag.fechar()

    def test_chave_errada_e_recusada_e_auditada(self):
        self.subir()
        with self.assertRaises((connection.AuthenticationError, EOFError, OSError)):
            Agente(self.endereco, b"x" * 32).ola()
        self.assertTrue(self.esperar(lambda: "autenticacao_recusada" in [e["tipo"] for e in self.eventos()]))

    def test_chave_nova_a_cada_inicio_e_so_do_dono(self):
        self.subir()
        primeira = A.ler_chave(self.pasta)
        self.reiniciar()
        self.assertNotEqual(primeira, A.ler_chave(self.pasta))
        if os.name != "nt":
            self.assertEqual(os.stat(os.path.join(self.pasta, A.CHAVE)).st_mode & 0o777, 0o600)

    def test_primeira_mensagem_precisa_ser_ola(self):
        self.subir()
        ag = self.agente()
        ag.enviar("recibos")
        self.assertEqual(ag.receber()["erro"], "mensagem_invalida")

    def test_repeticao_e_fora_de_ordem_sao_recusadas(self):
        self.subir()
        ag = self.agente()
        ag.ola()
        bruto = P.codificar(P.montar("recibos", ag.sessao, 2))
        ag.con.send_bytes(bruto)
        self.assertEqual(ag.receber()["tipo"], "lista_recibos")
        ag.con.send_bytes(bruto)   # a mesma mensagem de novo
        self.assertEqual(ag.receber()["erro"], "fora_de_ordem")

    def test_sessao_errada_e_recusada(self):
        self.subir()
        ag = self.agente()
        ag.ola()
        ag.con.send_bytes(P.codificar(P.montar("recibos", P.nova_sessao(), 5)))
        self.assertEqual(ag.receber()["erro"], "sessao_errada")

    def test_bytes_que_nao_sao_json_nem_pickle_sao_recusados(self):
        self.subir()
        ag = self.agente()
        ag.ola()
        ag.con.send_bytes(b"\x80\x04\x95\x00")   # cabeçalho de pickle
        self.assertEqual(ag.receber()["erro"], "mensagem_invalida")
        self.assertIn("mensagem_invalida", [e["tipo"] for e in self.eventos()])
        self.assertEqual(self.execucoes, [])

    def test_mensagem_grande_demais_fecha_a_conexao(self):
        self.subir()
        ag = self.agente()
        ag.ola()
        try:
            ag.con.send_bytes(b"{" + b" " * (P.MAX_MENSAGEM + 10))   # o guardião fecha ao ver o tamanho
        except OSError:
            pass
        self.assertTrue(self.esperar(lambda: "conexao_encerrada" in [e["tipo"] for e in self.eventos()]))
        with self.assertRaises((EOFError, OSError)):
            ag.enviar("recibos")
            ag.con.recv_bytes(P.MAX_MENSAGEM)

    def test_um_agente_por_vez(self):
        self.subir()
        primeiro = self.agente()
        primeiro.ola()
        segundo = self.agente()
        self.assertEqual(segundo.receber()["erro"], "ocupado")
        primeiro.fechar()

    def test_recibos_so_codigo_e_ferramenta(self):
        self.subir()
        ag = self.agente()
        ag.ola()
        ag.enviar("recibos")
        self.assertEqual(ag.receber()["recibos"], [{"codigo": "a1b2c3d4e5f6", "ferramenta": "criar_nota"}])


class TestNuncaRepete(BaseServidor):
    def test_mesmo_id_devolve_o_resultado_guardado_sem_executar_de_novo(self):
        self.subir()
        ag = self.agente()
        ag.ola()
        pid = P.novo_id()
        ag.propor(pid)
        primeiro = ag.receber()["dados"]
        ag.propor(pid)
        self.assertEqual(ag.receber()["dados"], primeiro)
        self.assertEqual(self.execucoes, [pid])

    def test_queda_durante_a_execucao_termina_e_guarda_para_consultar(self):
        self.liberar.clear()
        self.subir()
        ag = self.agente()
        ag.ola()
        pid = P.novo_id()
        ag.propor(pid)
        self.assertTrue(self.comecou.wait(5))
        ag.fechar()                  # o agente cai no meio
        self.assertTrue(self.esperar(lambda: self.guardiao._ativa is None))
        self.liberar.set()           # a ação termina no guardião
        self.assertTrue(self.esperar(lambda: self.guardiao._em_curso is None))
        novo = self.agente()
        novo.ola()
        novo.enviar("consultar", id=pid)
        resp = novo.receber()
        self.assertEqual((resp["tipo"], resp["dados"]["decisao"]), ("resultado", "executada"))
        novo.propor(pid)             # reconectar e repetir o pedido não executa de novo
        self.assertEqual(novo.receber()["tipo"], "resultado")
        self.assertEqual(self.execucoes, [pid])
        self.assertTrue(self.cancelamentos[0].is_set())   # a queda avisou o executor (retirar a pergunta)

    def test_consultar_id_desconhecido_e_em_curso(self):
        self.liberar.clear()
        self.subir()
        ag = self.agente()
        ag.ola()
        ag.enviar("consultar", id=P.novo_id())
        self.assertEqual(ag.receber()["erro"], "desconhecido_id")
        pid = P.novo_id()
        ag.propor(pid)
        self.assertTrue(self.comecou.wait(5))
        ag.enviar("consultar", id=pid)
        self.assertEqual(ag.receber()["erro"], "ocupado")
        outro = P.novo_id()
        ag.propor(outro)             # uma ação por vez
        self.assertEqual(ag.receber()["erro"], "ocupado")
        self.liberar.set()
        self.assertEqual(ag.receber()["id"], pid)
        self.assertEqual(self.execucoes, [pid])

    def test_executor_que_falha_vira_indeterminado(self):
        def quebra(msg, cancelado):
            raise RuntimeError("bug")
        self.subir(quebra)
        ag = self.agente()
        ag.ola()
        ag.propor(P.novo_id())
        dados = ag.receber()["dados"]
        self.assertEqual((dados["decisao"], dados["estado_execucao"]), ("resultado_indeterminado", "indeterminada"))

    def test_resultado_fora_do_contrato_vira_indeterminado(self):
        self.subir(lambda msg, c: {"executada": True})
        ag = self.agente()
        ag.ola()
        ag.propor(P.novo_id())
        self.assertEqual(ag.receber()["dados"]["decisao"], "resultado_indeterminado")

    def test_auditoria_que_falha_impede_a_execucao(self):
        self.subir()
        ag = self.agente()
        ag.ola()
        self.guardiao.auditoria._quebrada = True
        ag.propor(P.novo_id())
        self.assertEqual(ag.receber()["dados"]["decisao"], "recusada_auditoria")
        self.assertEqual(self.execucoes, [])
        self.guardiao.auditoria._quebrada = False

    def test_auditoria_nao_grava_argumentos(self):
        self.subir()
        ag = self.agente()
        ag.ola()
        ag.enviar("propor", id=P.novo_id(), ferramenta="criar_nota", argumentos={"texto": "segredo pessoal"},
                  motivo="m", efeitos={"le": False, "processa": "nenhum", "transmite": None}, risco=None)
        ag.receber()
        with open(os.path.join(self.pasta, A.ARQUIVO), encoding="utf-8") as f:
            self.assertNotIn("segredo pessoal", f.read())


class TestFreio(BaseServidor):
    def test_freio_em_menos_de_1s_com_acao_em_curso(self):
        self.liberar.clear()
        self.subir()
        ag = self.agente()
        ag.ola()
        pid = P.novo_id()
        ag.propor(pid)
        self.assertTrue(self.comecou.wait(5))
        inicio = time.monotonic()
        ag.enviar("freio")
        resp = ag.receber(2)
        self.assertLess(time.monotonic() - inicio, 1.0)
        self.assertEqual(resp["erro"], "freio_acionado")
        self.assertTrue(self.cancelamentos[0].is_set())
        self.assertEqual(len(self.freios), 1)
        self.liberar.set()
        ag.receber()                 # o resultado da ação em curso ainda chega
        ag.propor(P.novo_id())       # depois do freio, nada novo até reiniciar
        self.assertEqual(ag.receber()["erro"], "freio_acionado")
        self.assertEqual(self.execucoes, [pid])
        self.assertIn("freio", [e["tipo"] for e in self.eventos()])

    def test_freio_antes_do_inicio_nao_deixa_comecar(self):
        self.subir()
        guardiao = self.guardiao
        original = guardiao._registrar

        def registrar_e_frear(tipo, dados=None):
            ok = original(tipo, dados)
            if tipo == "inicio_execucao":
                guardiao.acionar_freio("teste")   # freio entre o pedido e o começo
            return ok
        guardiao._registrar = registrar_e_frear
        ag = self.agente()
        ag.ola()
        ag.propor(P.novo_id())
        # 02.2e: o freio dado fora do agente também é empurrado para ele (erro sem id) antes do resultado.
        aviso = ag.receber()
        self.assertEqual((aviso["tipo"], aviso["erro"], aviso["id"]), ("erro", "freio_acionado", None))
        self.assertEqual(ag.receber()["dados"]["decisao"], "recusada_freio")
        self.assertEqual(self.execucoes, [])


class TestInstanciaUnica(BaseServidor):
    @unittest.skipIf(os.name == "nt", "no Windows o pipe já recusa a segunda instância (roteiro da 02.2f)")
    def test_segundo_guardiao_falha_sem_mexer_no_primeiro(self):
        self.subir()
        chave = A.ler_chave(self.pasta)
        with open(os.path.join(self.pasta, A.ARQUIVO), "rb") as f:
            auditoria = f.read()
        with self.assertRaises(OSError):
            S.Guardiao(self.endereco, self.executar, None, lambda: [], self.pasta, familia=FAMILIA)
        self.assertEqual(A.ler_chave(self.pasta), chave)
        with open(os.path.join(self.pasta, A.ARQUIVO), "rb") as f:
            self.assertEqual(f.read(), auditoria)
        ag = self.agente()
        self.assertEqual(ag.ola()["tipo"], "pronto")   # o primeiro continua atendendo


class TestTempoLimite(BaseServidor):
    def test_conexoes_caladas_nao_prendem_o_guardiao(self):
        self.subir(tempo=0.3)
        caladas = [connection.Client(self.endereco, family=FAMILIA) for _ in range(S.AUTENTICACOES_PENDENTES)]
        try:
            self.assertTrue(self.esperar(lambda: self.guardiao._pendentes._value == S.AUTENTICACOES_PENDENTES, 3))
            ag = self.agente()
            self.assertEqual(ag.ola()["tipo"], "pronto")
        finally:
            for c in caladas:
                c.close()

    def test_quem_nao_manda_ola_e_desligado(self):
        self.subir(tempo=0.3)
        calado = self.agente()       # autentica e fica quieto
        self.assertTrue(self.esperar(lambda: "ola_ausente" in [e["tipo"] for e in self.eventos()], 3))
        calado.fechar()
        self.assertTrue(self.esperar(lambda: self.guardiao._ativa is None))
        ag = self.agente()
        self.assertEqual(ag.ola()["tipo"], "pronto")


class TestRecuperacao(BaseServidor):
    def test_id_ja_recebido_nunca_executa_depois_de_reiniciar(self):
        self.subir()
        ag = self.agente()
        ag.ola()
        pid = P.novo_id()
        ag.propor(pid)
        ag.receber()
        ag.fechar()
        self.reiniciar()
        novo = self.agente()
        novo.ola()
        novo.propor(pid)
        self.assertEqual(novo.receber()["dados"]["decisao"], "resultado_indeterminado")
        novo.enviar("consultar", id=pid)
        self.assertEqual(novo.receber()["dados"]["decisao"], "resultado_indeterminado")
        self.assertEqual(self.execucoes, [pid])

    def test_id_sem_desfecho_nao_executa_depois_de_reiniciar(self):
        aud = A.Auditoria(self.pasta)
        pid = "e" * 32
        aud.registrar("inicio_execucao", {"id": pid, "ferramenta": "criar_nota"})
        self.subir()
        ag = self.agente()
        ag.ola()
        ag.propor(pid)
        self.assertEqual(ag.receber()["dados"]["estado_execucao"], "indeterminada")
        self.assertEqual(self.execucoes, [])

    def test_aviso_nao_leva_texto_estranho_ao_terminal(self):
        aud = A.Auditoria(self.pasta)
        aud.registrar("inicio_execucao", {"id": "d" * 32, "ferramenta": "\x1b[2Jfalso"})
        self.subir()
        self.assertEqual(self.guardiao.sem_desfecho[0]["ferramenta"], "?")
        self.assertFalse(any("\x1b" in a for a in self.avisos))

    def test_execucao_sem_desfecho_e_avisada_e_nunca_repetida(self):
        aud = A.Auditoria(self.pasta)
        aud.registrar("inicio_execucao", {"id": "f" * 32, "ferramenta": "criar_nota"})
        self.subir()
        self.assertEqual(self.guardiao.sem_desfecho, [{"id": "f" * 32, "ferramenta": "criar_nota"}])
        self.assertTrue(any("sem desfecho" in a for a in self.avisos))
        self.assertIn("desfecho_desconhecido", [e["tipo"] for e in self.eventos()])
        self.assertEqual(A.execucoes_sem_desfecho(self.pasta), [])
        self.assertEqual(self.execucoes, [])


class TestRegrasDoCodigo(unittest.TestCase):
    def test_sentinela_continua_bloqueando_rede_e_unix_fora_do_temporario(self):
        import socket
        from tests import sentinela_rede
        antes = sentinela_rede.tentativas_de_conexao()
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                with self.assertRaises(RuntimeError):
                    s.connect(("127.0.0.1", 9))
            self.assertEqual(sentinela_rede.tentativas_de_conexao(), antes + 1)
        finally:
            sentinela_rede._tentativas = antes   # esta tentativa foi de propósito; o teste final conta as outras
        if hasattr(socket, "AF_UNIX"):
            class Falso:
                family = socket.AF_UNIX
            self.assertFalse(sentinela_rede._unix_temporario(Falso(), "/run/docker.sock"))
            self.assertFalse(sentinela_rede._unix_temporario(Falso(), "\0abstrato"))
            self.assertTrue(sentinela_rede._unix_temporario(Falso(), os.path.join(tempfile.gettempdir(), "x.sock")))

    def test_servidor_so_usa_bytes_e_nao_executa_nada(self):
        arvore = ast.parse((RAIZ / "guardiao" / "servidor.py").read_text(encoding="utf-8"))
        chamadas = {n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "")
                    for n in ast.walk(arvore) if isinstance(n, ast.Call)}
        self.assertEqual(chamadas & {"recv", "send", "eval", "exec", "compile", "__import__", "system", "popen",
                                     "open", "loads", "getattr", "setattr"}, set())
        import auditoria_codigo as AC
        self.assertTrue(AC._so_conexao_local((RAIZ / "guardiao" / "servidor.py").read_text(encoding="utf-8")))
        self.assertIn("send_bytes", chamadas)
        self.assertIn("recv_bytes", chamadas)


    def test_excecao_da_r1_e_estreita(self):
        import auditoria_codigo as AC
        self.assertEqual(AC._CONEXAO_LOCAL_PERMITIDA, {"guardiao/servidor.py", "tests/test_022c_servidor.py",
                                                      "porta_guardiao.py", "tests/test_022d_porta_guardiao.py",
                                                      "tests/test_022e_aprovacao.py"})
        self.assertTrue(AC._so_conexao_local("from multiprocessing import connection\nx.recv_bytes(1)"))
        for ruim in ("import multiprocessing", "import multiprocessing.connection", "from multiprocessing import Pool",
                     "from multiprocessing import connection, Process", "from multiprocessing.connection import Client",
                     "from multiprocessing import connection\nc.recv()", "from multiprocessing import connection\nc.send(1)",
                     "from multiprocessing import connection\nf = c.recv", "from multiprocessing import connection\nconnection._ForkingPickler",
                     "from multiprocessing import connection\nconnection.Connection", "from multiprocessing import connection\nusar(connection)",
                     "from multiprocessing import connection\nconnection = 1", "from multiprocessing import connection\nconnection.reduction"):
            with self.subTest(codigo=ruim):
                self.assertFalse(AC._so_conexao_local(ruim))
        # Fora da lista, o mesmo import continua achado.
        self.assertIn((1, "importa multiprocessing"), AC._achados_r1("from multiprocessing import connection"))


if __name__ == "__main__":
    unittest.main()
