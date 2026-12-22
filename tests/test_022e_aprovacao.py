"""Testes da 02.2e: aprovação e freio no terminal do guardião (guardiao/terminal.py, iniciar_guardiao.py, pedido
`aprovar` do protocolo qg/2 e o caminho de leituras/transmissões da PortaGuardiao). Sem rede: pipe local numa
pasta temporária (`AF_UNIX`) ou `AF_PIPE` com nome aleatório no Windows; ferramentas falsas."""

import hashlib
import json
import os
import queue
import tempfile
import threading
import time
import unittest
from unittest import mock
from multiprocessing import connection

import autorizacao as AZ
import caminhos_dados
import iniciar_guardiao as IG
import notas
import porta_acao as PA
import porta_guardiao as PG
from guardiao import auditoria as A
from guardiao import protocolo as P
from guardiao import servidor as S
from guardiao import terminal as T

FAMILIA = "AF_PIPE" if os.name == "nt" else "AF_UNIX"
SEM_CANAL = FAMILIA not in connection.families


def endereco_teste(pasta):
    if FAMILIA == "AF_PIPE":
        return r"\\.\pipe\qg-aprovar-" + P.nova_sessao()
    return os.path.join(pasta, "g.sock")


def esperar(condicao, segundos=5):
    fim = time.monotonic() + segundos
    while not condicao() and time.monotonic() < fim:
        time.sleep(0.02)
    return condicao()


class TerminalRoteirizado:
    """Terminal do guardião com respostas programadas: cada pergunta aberta recebe a próxima da lista."""

    def __init__(self, respostas=(), ao_frear=None):
        self.fila = queue.Queue()
        self.saida = []
        self.respostas = list(respostas)
        self.terminal = T.Terminal(ler=self._ler, escrever=self._escrever, ao_frear=ao_frear, atraso_minimo=0)
        self.fio = threading.Thread(target=self.terminal.laco, daemon=True)

    def _ler(self, _prompt):
        item = self.fila.get(timeout=30)
        if isinstance(item, BaseException):
            raise item
        return item

    def _escrever(self, texto):
        self.saida.append(str(texto))
        if str(texto).startswith("(responda aqui") and self.respostas:
            self.fila.put(self.respostas.pop(0))

    def texto(self):
        return "\n".join(self.saida)


# ---------------------------------------------------------------------------------------------- terminal

class TestTerminal(unittest.TestCase):
    def test_resposta_digitada_volta_para_quem_perguntou(self):
        r = TerminalRoteirizado(["sim"])
        r.fio.start()
        self.assertEqual(r.terminal.perguntar("Pode?", threading.Event()), "sim")
        r.fila.put("sair")
        r.fio.join(5)
        self.assertFalse(r.fio.is_alive())

    def test_parar_com_pergunta_aberta_vira_recusa_e_freio(self):
        freios = []
        r = TerminalRoteirizado(["parar"], ao_frear=lambda: freios.append(1))
        r.fio.start()
        self.assertEqual(r.terminal.perguntar("Pode?", threading.Event()), "")
        self.assertEqual(freios, [1])
        r.fila.put(EOFError())
        r.fio.join(5)

    def test_ctrl_c_durante_a_pergunta_recusa_e_continua(self):
        r = TerminalRoteirizado([KeyboardInterrupt()])
        r.fio.start()
        self.assertEqual(r.terminal.perguntar("Pode?", threading.Event()), "")
        self.assertTrue(r.fio.is_alive())        # o guardião continua de pé
        r.fila.put(KeyboardInterrupt())          # sem pergunta: Ctrl+C encerra
        r.fio.join(5)
        self.assertFalse(r.fio.is_alive())

    def test_pedido_cancelado_retira_a_pergunta(self):
        r = TerminalRoteirizado()
        r.fio.start()
        cancelado = threading.Event()
        threading.Timer(0.2, cancelado.set).start()
        self.assertEqual(r.terminal.perguntar("Pode?", cancelado), "")
        self.assertIn("Pergunta retirada", r.texto())
        r.fila.put("sair")

    def test_uma_pergunta_por_vez(self):
        r = TerminalRoteirizado()
        r.fio.start()
        primeira = {}
        fio = threading.Thread(target=lambda: primeira.update(r=r.terminal.perguntar("1?", threading.Event())))
        fio.start()
        self.assertTrue(esperar(lambda: "1?" in r.saida))
        self.assertEqual(r.terminal.perguntar("2?", threading.Event()), "")
        r.fila.put("n")
        fio.join(5)
        self.assertEqual(primeira["r"], "n")
        r.fila.put("sair")

    def test_resposta_digitada_antes_da_pergunta_e_ignorada(self):
        saida = []
        fila = queue.Queue()
        terminal = T.Terminal(ler=lambda _p: fila.get(timeout=10), escrever=saida.append, atraso_minimo=0.5)
        fio = threading.Thread(target=terminal.laco, daemon=True)
        fio.start()
        resultado = {}
        perg = threading.Thread(target=lambda: resultado.update(r=terminal.perguntar("Pode?", threading.Event())))
        perg.start()
        self.assertTrue(esperar(lambda: "Pode?" in saida))
        fila.put("s")                               # "s" pensado para a pergunta anterior
        self.assertTrue(esperar(lambda: any("ignorada" in x for x in saida)))
        time.sleep(0.6)
        fila.put("n")
        perg.join(5)
        self.assertEqual(resultado["r"], "n")
        fila.put("sair")

    def test_pergunta_que_nao_aparece_na_tela_e_recusada(self):
        def escrever(texto):
            if "Pode" in texto:
                raise UnicodeEncodeError("cp1252", "x", 0, 1, "sem emoji")
        terminal = T.Terminal(ler=lambda _p: "s", escrever=escrever, atraso_minimo=0)
        self.assertEqual(terminal.perguntar("Pode? 🌐", threading.Event()), "")

    def test_comando_sem_pergunta_nao_aprova_nada(self):
        r = TerminalRoteirizado()
        r.fio.start()
        r.fila.put("sim")
        r.fila.put("sair")
        r.fio.join(5)
        self.assertIn("Nenhuma pergunta aberta", r.texto())


# ---------------------------------------------------------------------------------------------- protocolo

class TestProtocoloAprovar(unittest.TestCase):
    S = P.nova_sessao()

    def test_aprovar_e_resposta_validos(self):
        P.montar("aprovar", self.S, 1, id=P.novo_id(), ferramenta="consultar_cve", pergunta="Executar?\n(s/n)")
        P.montar("resposta", self.S, 2, id=P.novo_id(), texto="s", hash=P.hash_texto("x"))

    def test_formatos_recusados(self):
        casos = [
            ("aprovar", {"id": P.novo_id(), "ferramenta": "x", "pergunta": ""}),
            ("aprovar", {"id": P.novo_id(), "ferramenta": "x", "pergunta": "\x1b[2Jlimpa a tela"}),
            ("aprovar", {"id": P.novo_id(), "ferramenta": "x", "pergunta": "a" * (P.MAX_TEXTO + 1)}),
            ("resposta", {"id": P.novo_id(), "texto": "s\nn", "hash": "a" * 64}),
            ("resposta", {"id": P.novo_id(), "texto": "s" * (P.MAX_RESPOSTA + 1), "hash": "a" * 64}),
            ("resposta", {"id": P.novo_id(), "texto": "s", "hash": "curto"}),
        ]
        for tipo, campos in casos:
            with self.subTest(tipo=tipo):
                with self.assertRaises(P.MensagemInvalida):
                    P.montar(tipo, self.S, 1, **campos)

    def test_categoria_da_resposta_nao_guarda_o_texto(self):
        self.assertEqual(S.categoria_resposta(" Sim "), "sim")
        self.assertEqual(S.categoria_resposta(AZ.FRASE_CONFIRMACAO), "outra")
        self.assertEqual(S.categoria_resposta(""), "vazia")


# ---------------------------------------------------------------------------------------------- de ponta a ponta

@unittest.skipIf(SEM_CANAL, "canal local indisponível neste sistema")
class TestPontaAPonta(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.pasta = os.path.join(self._tmp.name, "dados_guardiao")
        self.endereco = endereco_teste(self._tmp.name)
        self.notas_criadas = []
        self.desfeitas = []
        self.lidas = []
        self.guardiao = None
        self.porta = None
        self.roteiro = None

    def tearDown(self):
        if self.porta is not None:
            self.porta.fechar()
        if self.roteiro is not None:
            self.roteiro.fila.put("sair")
        if self.guardiao is not None:
            self.guardiao.parar()
        self._tmp.cleanup()

    def criar(self, nome, conteudo):
        self.notas_criadas.append(nome)
        caminho = "notas/%s.md" % nome
        return {"caminho": caminho, "recibo": {"caminho": caminho, "sha256": "b" * 64, "tamanho": len(conteudo)}}

    def registro(self):
        return {
            "criar_nota": AZ.Ferramenta(
                nome="criar_nota", risco=AZ.RISCO_REVERSIVEL, executar=self.criar,
                simular=lambda nome, conteudo: "criaria notas/%s.md" % nome,
                verificar=lambda args, resultado: (True, "ok"),
                reverter=lambda recibo: self.desfeitas.append(recibo["caminho"]) or "apagada"),
            "consultar_teste": AZ.Ferramenta(
                nome="consultar_teste", risco=AZ.RISCO_LEITURA_EXTERNA,
                executar=lambda termo: self.lidas.append(termo) or {"texto": "achei"},
                simular=lambda termo: "enviaria %s" % termo, destino="Teste"),
            "ler_local": AZ.Ferramenta(nome="ler_local", risco=AZ.RISCO_LEITURA,
                                       executar=lambda: self.lidas.append("local") or "lido"),
        }

    def subir(self, respostas=(), tempo_pergunta=IG.TEMPO_PERGUNTA_S):
        caixa = {}
        self.roteiro = TerminalRoteirizado(respostas, ao_frear=lambda: caixa["g"].acionar_freio("terminal"))
        self.guardiao, self.executor = IG.montar(
            self.roteiro.terminal, pasta=self.pasta, endereco=self.endereco, familia=FAMILIA,
            registro={"criar_nota": self.registro()["criar_nota"]},
            arquivo_auditoria=os.path.join(self._tmp.name, "portao_guardiao.jsonl"), tempo_pergunta=tempo_pergunta)
        caixa["g"] = self.guardiao
        self.guardiao.iniciar()
        self.roteiro.fio.start()

    def abrir(self, **opcoes):
        self.mostrado = []
        self.porta = PG.PortaGuardiao(self.registro(), endereco=self.endereco, familia=FAMILIA, pasta=self.pasta,
                                      escrever=self.mostrado.append,
                                      arquivo_auditoria=os.path.join(self._tmp.name, "portao_agente.jsonl"),
                                      **opcoes)
        return self.porta

    # --- alteração: o guardião pergunta e executa -------------------------------------------------
    def test_criar_nota_aprovada_no_guardiao_executa_no_guardiao(self):
        self.subir(["sim"])
        r = self.abrir().propor("criar_nota", {"nome": "aula", "conteudo": "oi"})
        self.assertEqual((r["executada"], r["estado_execucao"]), (True, "concluida"))
        self.assertEqual(self.notas_criadas, ["aula"])
        self.assertIn("criaria notas/aula.md", self.roteiro.texto())     # a simulação apareceu NO GUARDIÃO
        self.assertEqual(A.Recibos(self.pasta).pendentes()[0]["ferramenta"], "criar_nota")   # D9
        codigo = self.porta.recibos_pendentes()[0]["codigo"]
        self.roteiro.respostas.append("sim")
        self.assertTrue(self.porta.desfazer(codigo)["executada"])
        self.assertEqual(self.desfeitas, ["notas/aula.md"])
        self.assertEqual(A.Recibos(self.pasta).pendentes(), [])

    def test_criar_nota_recusada_no_guardiao_nao_executa(self):
        self.subir(["n"])
        r = self.abrir().propor("criar_nota", {"nome": "aula", "conteudo": "oi"})
        self.assertEqual((r["decisao"], r["estado_execucao"]), ("negada", "nao_iniciada"))
        self.assertEqual(self.notas_criadas, [])

    # --- 22c: o guardião presta contas ------------------------------------------------------------
    def eventos(self, tipo):
        with open(os.path.join(self.pasta, A.ARQUIVO), encoding="utf-8") as f:
            return [e for e in map(json.loads, f) if e["tipo"] == tipo]

    def test_delegacao_registrada_e_pedido_invalido_nao_gasta_o_teto(self):
        self.subir()
        comando = self.roteiro.terminal.ao_comando
        self.assertIn("Delegado", comando("delegar notas.criar 1 1"))
        self.assertEqual([e["teto"] for e in self.eventos("delegacao_concedida")], [1])
        porta = self.abrir()
        self.assertFalse(porta.propor("criar_nota", {"nome": "aula"})["executada"])        # a simulação falha
        self.assertIn("0/1", comando("delegacoes"))
        r = porta.propor("criar_nota", {"nome": "aula", "conteudo": "oi"})
        self.assertTrue(r["executada"])
        self.assertIn("1/1", comando("delegacoes"))
        self.assertEqual([e["codigo"] for e in self.eventos("delegacao_usada")], [r["hash"]])
        comando("revogar tudo")
        self.assertEqual(len(self.eventos("delegacao_revogada")), 1)

    def test_desfazer_e_aprovar_perguntam_mesmo_com_delegacao(self):
        self.subir(["n", "n"])
        comando = self.roteiro.terminal.ao_comando
        comando("delegar notas.criar 1 5")
        porta = self.abrir()
        codigo = porta.propor("criar_nota", {"nome": "aula", "conteudo": "oi"})["hash"]
        self.assertEqual(porta.desfazer(codigo)["decisao"], "negada")
        self.assertEqual(porta.propor("consultar_teste", {"termo": "x"})["decisao"], "negada")
        self.assertEqual((self.desfeitas, self.lidas), ([], []))
        self.assertIn("1/5", comando("delegacoes"))

    # --- 22d: desfazer depois de reiniciar, só no guardião isolado ---------------------------------
    def reiniciar(self, respostas=(), isolado=True):
        if self.porta is not None:
            self.porta.fechar()
            self.porta = None
        self.guardiao.parar()
        self.guardiao = None
        self.roteiro.fila.put("sair")
        with mock.patch.object(IG, "isolado", return_value=isolado):
            self.subir(respostas)
        return self.abrir()

    def test_desfaz_depois_de_reiniciar_so_com_sim_e_uma_vez(self):
        self.subir(["sim"])
        codigo = self.abrir().propor("criar_nota", {"nome": "aula", "conteudo": "oi"})["hash"]
        porta = self.reiniciar(["n", "sim"])
        self.assertEqual(porta.recibos_pendentes(), [{"codigo": codigo[:AZ.TAMANHO_CODIGO_CURTO], "ferramenta": "criar_nota"}])
        self.assertEqual(porta.desfazer(codigo[:AZ.TAMANHO_CODIGO_CURTO])["decisao"], "negada")
        self.assertEqual(self.desfeitas, [])
        self.assertIn("antes de o guardião reiniciar", self.roteiro.texto())
        self.assertIn("notas/aula.md", self.roteiro.texto())
        self.assertTrue(porta.desfazer(codigo[:AZ.TAMANHO_CODIGO_CURTO])["executada"])
        self.assertEqual(self.desfeitas, ["notas/aula.md"])
        porta = self.reiniciar(["sim"])
        self.assertEqual(porta.recibos_pendentes(), [])
        self.assertFalse(porta.desfazer(codigo)["executada"])
        self.assertEqual(self.desfeitas, ["notas/aula.md"])

    def test_guardiao_nao_isolado_ignora_recibo_gravado(self):
        self.assertFalse(IG.isolado(self.pasta))
        self.subir(["sim"])
        codigo = self.abrir().propor("criar_nota", {"nome": "aula", "conteudo": "oi"})["hash"]
        porta = self.reiniciar(["sim"], isolado=False)
        self.assertEqual(porta.recibos_pendentes(), [])
        self.assertEqual(porta.desfazer(codigo)["decisao"], "recusada_sem_recibo")
        self.assertEqual(self.desfeitas, [])

    def test_isolado_exige_todas_as_condicoes(self):
        programa = os.path.join(self._tmp.name, "programa")
        pasta = os.path.join(programa, "dados_guardiao")
        os.makedirs(pasta)
        sid = os.path.join(pasta, "cliente_sid.txt")
        with open(sid, "w", encoding="utf-8") as f:
            f.write("S-1-5-21-1-2-3-1001")
        falso = mock.Mock(wraps=os)
        falso.path, falso.name = os.path, "nt"
        with mock.patch.object(IG, "os", falso), mock.patch.object(A, "PASTA_ISOLADA", pasta), \
                mock.patch.object(IG, "__file__", os.path.join(programa, "iniciar_guardiao.py")), \
                mock.patch.object(IG.dacl, "sid_da_conta", return_value="S-1-5-21-9"):
            self.assertTrue(IG.isolado(pasta))
            self.assertFalse(IG.isolado(self.pasta))
            with mock.patch.object(falso, "name", "posix"):
                self.assertFalse(IG.isolado(pasta))
            with mock.patch.object(IG, "__file__", os.path.join(self._tmp.name, "repo", "iniciar_guardiao.py")):
                self.assertFalse(IG.isolado(pasta))
            with mock.patch.object(IG.dacl, "sid_da_conta", return_value=None):
                self.assertFalse(IG.isolado(pasta))
            os.remove(sid)
            self.assertFalse(IG.isolado(pasta))

    def test_nota_recriada_volta_ao_fim_da_lista(self):
        antigo = {"caminho": "notas/aula.md", "sha256": "b" * 64, "tamanho": 2}
        codigo = AZ.hash_acao("criar_nota", {"nome": "aula", "conteudo": "oi"})
        porta = PA.PortaLocal(self.registro(), ler_terminal=lambda _p: "sim", escrever=lambda _t: None,
                              arquivo_auditoria=os.path.join(self._tmp.name, "p.jsonl"),
                              recibos_iniciais={codigo: ("criar_nota", antigo), "c" * 64: ("criar_nota", antigo)})
        self.assertTrue(porta.propor("criar_nota", {"nome": "aula", "conteudo": "oi"})["executada"])
        self.assertEqual([r["codigo"] for r in porta.recibos_pendentes()][-1], codigo[:AZ.TAMANHO_CODIGO_CURTO])

    def test_recibo_adulterado_nao_vale_e_o_guardiao_abre(self):
        self.subir(["sim"])
        codigo = self.abrir().propor("criar_nota", {"nome": "aula", "conteudo": "oi"})["hash"]
        caminho = os.path.join(self.pasta, A.RECIBOS)
        with open(caminho, encoding="utf-8") as f:
            texto = f.read()
        for ruim in (texto.replace("notas/aula.md", "notas/../main.py"), texto[:-5], "[]"):
            with self.subTest(ruim=ruim[:40]):
                with open(caminho, "w", encoding="utf-8") as f:
                    f.write(ruim)
                porta = self.reiniciar(["sim"])
                self.assertEqual(porta.desfazer(codigo)["decisao"], "recusada_sem_recibo")
                self.assertIn("recibos gravados", self.roteiro.texto())
        self.assertEqual(self.desfeitas, [])

    def test_freio_vale_para_recibo_gravado(self):
        self.subir(["sim"])
        codigo = self.abrir().propor("criar_nota", {"nome": "aula", "conteudo": "oi"})["hash"]
        self.assertEqual(len(self.reiniciar(["sim"]).recibos_pendentes()), 1)
        self.guardiao.acionar_freio("terminal")
        self.assertEqual(self.executor.porta.desfazer(codigo)["decisao"], "recusada_freio")
        self.assertEqual(self.desfeitas, [])

    def test_portao_recusa_recibo_inicial_fora_do_formato(self):
        bom = {"caminho": "notas/a.md", "sha256": "b" * 64, "tamanho": 2}
        for iniciais in ({"curto": ("criar_nota", bom)}, {"a" * 64: ("ler_local", bom)}, {"a" * 64: ("inexistente", bom)},
                         {"a" * 64: ("criar_nota", "texto")}):
            with self.subTest(iniciais=iniciais), self.assertRaises(ValueError):
                AZ.PortaoAutorizacao(registro=self.registro(), recibos_iniciais=iniciais)

    def test_recibo_gravado_so_apaga_nota_identica(self):
        os.mkdir(os.path.join(self._tmp.name, "notas"))
        nota = os.path.join(self._tmp.name, "notas", "a.md")
        recibo = {"caminho": "notas/a.md", "sha256": hashlib.sha256(b"oi\n").hexdigest(), "tamanho": 3}
        with mock.patch.object(caminhos_dados, "pasta_raiz", return_value=self._tmp.name), \
                mock.patch.object(notas, "_pasta", return_value=os.path.dirname(nota)):
            for texto, apagou in ((b"ei\n", False), (b"oi mais\n", False), (b"oi\n", True)):
                with self.subTest(texto=texto):
                    with open(nota, "wb") as f:
                        f.write(texto)
                    porta = PA.PortaLocal(notas.registro_criar_nota()[0], ler_terminal=lambda _p: "sim",
                                          escrever=lambda _t: None,
                                          arquivo_auditoria=os.path.join(self._tmp.name, "p.jsonl"),
                                          recibos_iniciais={"a" * 64: ("criar_nota", recibo)})
                    self.assertEqual(porta.desfazer("a" * 64)["executada"], apagou)
                    self.assertEqual(os.path.exists(nota), not apagou)

    def test_conferir_no_guardiao_e_aviso_ao_abrir(self):
        self.subir()
        self.assertIn("Nenhuma alteração", self.roteiro.terminal.ao_comando("Conferir  Auditoria"))
        self.guardiao.parar()
        self.guardiao = None
        caminho = os.path.join(self.pasta, A.ARQUIVO)
        with open(caminho, encoding="utf-8") as f:
            texto = f.read()
        with open(caminho, "w", encoding="utf-8") as f:
            f.write(texto.replace('"pid"', '"pib"', 1))
        self.roteiro.fila.put("sair")
        self.subir()
        self.assertIn("ATENÇÃO, auditoria do guardião: encadeamento", self.roteiro.texto())

    # --- leitura externa: o guardião pergunta, o agente executa ----------------------------------
    def test_leitura_externa_aprovada_no_guardiao(self):
        self.subir(["s"])
        r = self.abrir().propor("consultar_teste", {"termo": "gravidade"})
        self.assertEqual((r["executada"], r["decisao"]), (True, "executada"))
        self.assertEqual(self.lidas, ["gravidade"])
        self.assertIn("«gravidade»", self.roteiro.texto())               # o que sai aparece no guardião
        self.assertIn(PG.AVISO_APROVACAO, self.mostrado)

    def test_leitura_externa_recusada_no_guardiao(self):
        self.subir(["n"])
        r = self.abrir().propor("consultar_teste", {"termo": "gravidade"})
        self.assertEqual((r["executada"], r["decisao"]), (False, "negada"))
        self.assertEqual(self.lidas, [])

    def test_sem_guardiao_nada_que_precise_de_aprovacao_executa(self):
        porta = self.abrir()
        self.assertEqual(porta.propor("consultar_teste", {"termo": "x"})["decisao"], "negada")
        self.assertEqual(porta.propor("criar_nota", {"nome": "a", "conteudo": "b"})["decisao"],
                         "recusada_falha_porta")
        self.assertEqual(self.lidas, [])
        self.assertEqual(porta.propor("ler_local")["executada"], True)    # leitura local segue como antes

    def test_resposta_presa_a_pergunta_mostrada(self):
        # Guardião falso que responde "s" com o hash de OUTRA pergunta: vale como recusa.
        chave = b"z" * 32
        os.makedirs(self.pasta)
        A.gravar_chave(self.pasta, chave)
        ouvinte = connection.Listener(self.endereco, family=FAMILIA, authkey=chave)

        def fechar_ouvinte():
            try:
                ouvinte.close()
            except OSError:
                pass
        self.addCleanup(fechar_ouvinte)

        def falso():
            con = ouvinte.accept()
            sessao, contador = P.nova_sessao(), P.Contador()
            try:
                while True:
                    msg = P.decodificar(con.recv_bytes(P.MAX_MENSAGEM))
                    if msg["tipo"] == "ola":
                        con.send_bytes(P.codificar(P.montar("pronto", sessao, contador.proximo(), guardiao="f")))
                    elif msg["tipo"] == "aprovar":
                        con.send_bytes(P.codificar(P.montar("resposta", sessao, contador.proximo(), id=msg["id"],
                                                            texto="s", hash=P.hash_texto("outra pergunta"))))
            except Exception:
                con.close()
        threading.Thread(target=falso, daemon=True).start()
        r = self.abrir().propor("consultar_teste", {"termo": "x"})
        self.assertEqual(r["decisao"], "negada")
        self.assertEqual(self.lidas, [])

    # --- freio ---------------------------------------------------------------------------------------
    def test_parar_no_guardiao_recusa_a_pergunta_aberta_e_trava_a_porta(self):
        self.subir(["parar"])
        porta = self.abrir()
        r = porta.propor("consultar_teste", {"termo": "x"})
        self.assertEqual(r["decisao"], "negada")
        self.assertTrue(self.guardiao.freio.is_set())
        # Sem nenhuma outra chamada ao guardião: a porta já está travada, inclusive para leitura local e nuvem.
        self.assertTrue(porta.freio_acionado)
        self.assertEqual(porta.propor("ler_local")["decisao"], "recusada_freio")
        with self.assertRaises(Exception):
            porta.preparar_envio_nuvem("plano_b", "groq", "a" * 64, "m")
        self.assertEqual(porta.propor("consultar_teste", {"termo": "x"})["decisao"], "recusada_freio")
        self.assertEqual(self.lidas, [])

    def test_parar_no_guardiao_sem_pergunta_chega_ao_agente_conectado(self):
        self.subir()
        porta = self.abrir()
        self.assertTrue(porta.conectar())
        self.roteiro.fila.put("parar")
        self.assertTrue(esperar(lambda: porta.freio_acionado))
        self.assertEqual(porta.propor("ler_local")["decisao"], "recusada_freio")
        self.assertEqual(self.lidas, [])

    def test_agente_que_conecta_depois_do_freio_tambem_para(self):
        self.subir()
        self.guardiao.acionar_freio("terminal")
        porta = self.abrir()
        porta.conectar()
        self.assertTrue(esperar(lambda: porta.freio_acionado))
        self.assertEqual(porta.propor("ler_local")["decisao"], "recusada_freio")

    def test_pergunta_sem_resposta_no_prazo_e_retirada_e_libera_a_vaga(self):
        self.subir(tempo_pergunta=0.5)                 # ninguém responde a primeira
        porta = self.abrir(tempo_acao=10)
        self.assertEqual(porta.propor("consultar_teste", {"termo": "x"})["decisao"], "negada")
        self.assertTrue(any(s.startswith("Pergunta retirada") for s in self.roteiro.saida))
        self.assertTrue(esperar(lambda: self.guardiao._em_curso is None))
        self.roteiro.respostas.append("s")
        self.assertTrue(porta.propor("consultar_teste", {"termo": "y"})["executada"])
        self.assertEqual(self.lidas, ["y"])

    def test_auditoria_do_portao_do_guardiao_fica_na_ancora(self):
        terminal = T.Terminal(ler=lambda _p: "sair", escrever=lambda _t: None)
        executor = IG.Executor(terminal, {}, pasta=self.pasta)
        self.assertTrue(os.path.isabs(executor.arquivo_auditoria))

    def test_pergunta_aberta_nao_vira_execucao_sem_desfecho(self):
        auditoria = A.Auditoria(self.pasta)
        auditoria.registrar("inicio_execucao", {"id": "a" * 32, "ferramenta": "consultar_teste",
                                                "hash_pedido": "b" * 64, "pedido": "aprovar"})
        self.assertEqual(A.execucoes_sem_desfecho(self.pasta), [])
        self.assertIn("a" * 32, A.pedidos_ja_recebidos(self.pasta))

    def test_freio_do_agente_retira_a_pergunta_do_guardiao(self):
        self.subir()                                   # ninguém responde
        porta = self.abrir()
        saida = {}
        fio = threading.Thread(target=lambda: saida.update(r=porta.propor("consultar_teste", {"termo": "x"})),
                               daemon=True)
        fio.start()
        self.assertTrue(esperar(lambda: any(s.startswith("(responda aqui") for s in self.roteiro.saida)))
        inicio = time.monotonic()
        porta.acionar_freio()
        self.assertLess(time.monotonic() - inicio, 1.5)
        fio.join(5)
        self.assertEqual(saida["r"]["decisao"], "negada")
        self.assertTrue(esperar(lambda: any(s.startswith("Pergunta retirada") for s in self.roteiro.saida)))
        self.assertTrue(self.guardiao.freio.is_set())
        self.assertEqual(self.lidas, [])

    def test_auditoria_do_guardiao_guarda_so_hash_e_categoria(self):
        self.subir(["s"])
        self.abrir().propor("consultar_teste", {"termo": "segredo-de-teste"})
        with open(os.path.join(self.pasta, A.ARQUIVO), encoding="utf-8") as f:
            texto = f.read()
        self.assertNotIn("segredo-de-teste", texto)
        self.assertIn('"resposta": "sim"', texto)


class TestCatalogo(unittest.TestCase):
    def test_guardiao_retira_a_pergunta_antes_de_o_agente_desistir(self):
        self.assertLess(IG.TEMPO_PERGUNTA_S, PG.TEMPO_ACAO_S)

    def test_catalogo_do_guardiao_e_o_mesmo_que_a_porta_conhece(self):
        self.assertEqual(set(IG.catalogo()), set(PG.FERRAMENTAS_NO_GUARDIAO))

    def test_catalogo_so_tem_alteracoes(self):
        for nome, definicao in IG.catalogo().items():
            self.assertEqual(definicao.risco, AZ.RISCO_REVERSIVEL, nome)


if __name__ == "__main__":
    unittest.main()
