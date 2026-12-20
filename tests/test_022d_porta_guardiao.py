"""Testes da PortaGuardiao (Etapa 02.2, pacote 02.2d): o contrato 2 da porta, falando com o guardião de verdade
(servidor num fio, `AF_UNIX` numa pasta temporária ou `AF_PIPE` com nome aleatório no Windows). Sem rede."""

import os
import tempfile
import threading
import time
import unittest
from multiprocessing import connection

import porta_acao
import porta_guardiao as PG
from guardiao import auditoria as A
from guardiao import protocolo as P
from guardiao import servidor as S

FAMILIA = "AF_PIPE" if os.name == "nt" else "AF_UNIX"
SEM_CANAL = FAMILIA not in connection.families
CAMPOS = {"executada", "decisao", "resultado", "erro", "hash", "verificacao", "estado_execucao"}


def endereco_teste(pasta):
    if FAMILIA == "AF_PIPE":
        return r"\\.\pipe\qg-porta-" + P.nova_sessao()
    return os.path.join(pasta, "g.sock")


def dados_ok():
    return {"executada": True, "decisao": "executada", "estado_execucao": "concluida", "erro": None,
            "resultado": "nota criada", "hash": "a" * 64, "verificacao": "ok"}


@unittest.skipIf(SEM_CANAL, "canal local indisponível neste sistema")
class BasePorta(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.pasta = os.path.join(self._tmp.name, "dados_guardiao")
        self.endereco = endereco_teste(self._tmp.name)
        self.execucoes = []
        self.comecou = threading.Event()
        self.liberar = threading.Event()
        self.liberar.set()
        self.resposta = dados_ok
        self.guardiao = None
        self.porta = None

    def tearDown(self):
        self.liberar.set()
        if self.porta is not None:
            self.porta.fechar()
        if self.guardiao is not None:
            self.guardiao.parar()
        self._tmp.cleanup()

    def executar(self, msg, cancelado):
        self.execucoes.append((msg["ferramenta"], dict(msg["argumentos"])))
        self.comecou.set()
        self.liberar.wait(10)
        return self.resposta()

    def subir(self):
        self.guardiao = S.Guardiao(self.endereco, self.executar, lambda m, c: dados_ok(),
                                   lambda: [{"codigo": "a1b2c3d4e5f6", "ferramenta": "criar_nota"}], self.pasta,
                                   familia=FAMILIA).iniciar()

    def abrir(self, **opcoes):
        # Auditoria sempre em pasta temporária: nunca no dados/ real (sentinela no Windows).
        opcoes.setdefault("arquivo_auditoria", os.path.join(self._tmp.name, "auditoria.jsonl"))
        self.porta = PG.PortaGuardiao({}, endereco=self.endereco, familia=FAMILIA, pasta=self.pasta, **opcoes)
        return self.porta


class TestContrato(BasePorta):
    def test_e_uma_porta_de_acao_com_o_contrato_2(self):
        self.assertTrue(issubclass(PG.PortaGuardiao, porta_acao.PortaDeAcao))
        self.assertEqual(PG.PortaGuardiao.versao_contrato, "2")

    def test_propor_executa_no_guardiao_e_devolve_o_contrato(self):
        self.subir()
        r = self.abrir().propor("criar_nota", {"nome": "aula", "texto": "oi"}, motivo="teste")
        self.assertEqual(set(r), CAMPOS)
        self.assertEqual((r["executada"], r["estado_execucao"]), (True, "concluida"))
        self.assertEqual(self.execucoes, [("criar_nota", {"nome": "aula", "texto": "oi"})])

    def test_desfazer_e_recibos(self):
        self.subir()
        porta = self.abrir()
        self.assertEqual(porta.desfazer("a1b2c3d4e5f6")["decisao"], "executada")
        self.assertEqual(porta.recibos_pendentes(), [{"codigo": "a1b2c3d4e5f6", "ferramenta": "criar_nota"}])

    def test_guardiao_desligado_recusa_sem_executar(self):
        os.makedirs(self.pasta)
        A.gravar_chave(self.pasta, b"k" * 32)   # chave que sobrou de um início antigo
        r = self.abrir().propor("criar_nota", {"nome": "a"})
        self.assertEqual((r["executada"], r["decisao"], r["estado_execucao"]),
                         (False, "recusada_falha_porta", "nao_iniciada"))
        self.assertIsNone(self.abrir().recibos_pendentes())   # guardião sem resposta: "não sei", não "nada"

    def test_sem_chave_recusa(self):
        r = self.abrir().propor("criar_nota", {})
        self.assertEqual((r["decisao"], r["estado_execucao"]), ("recusada_falha_porta", "nao_iniciada"))

    def test_argumento_fora_do_formato_e_recusado_sem_sair(self):
        self.subir()
        r = self.abrir().propor("criar_nota", {"lista": [1, 2]})
        self.assertEqual((r["decisao"], r["estado_execucao"]), ("recusada_argumentos", "nao_iniciada"))
        self.assertEqual(self.execucoes, [])


class TestSemRepeticao(BasePorta):
    def test_tempo_esgotado_vira_indeterminado_e_nao_repete(self):
        self.liberar.clear()
        self.subir()
        porta = self.abrir(tempo_acao=0.3)
        r = porta.propor("criar_nota", {"nome": "a"})
        self.assertEqual((r["decisao"], r["estado_execucao"]), ("resultado_indeterminado", "indeterminada"))
        self.liberar.set()
        deadline = time.monotonic() + 5
        while self.guardiao._em_curso is not None and time.monotonic() < deadline:
            time.sleep(0.02)
        self.assertEqual(porta.consultar(porta.ultimo_pedido)["decisao"], "executada")
        self.assertEqual(len(self.execucoes), 1)

    def test_queda_do_guardiao_no_meio_vira_indeterminado(self):
        # Guardião falso: autentica, responde ao `ola`, recebe o `propor` e "cai" (o processo morreria).
        chave = b"q" * 32
        os.makedirs(self.pasta)
        A.gravar_chave(self.pasta, chave)
        ouvinte = connection.Listener(self.endereco, family=FAMILIA, authkey=chave)
        recebeu = threading.Event()
        vistos = []

        def falso():
            con = ouvinte.accept()
            vistos.append(P.decodificar(con.recv_bytes(P.MAX_MENSAGEM))["tipo"])
            sessao = P.nova_sessao()
            con.send_bytes(P.codificar(P.montar("pronto", sessao, 1, guardiao="falso")))
            P.decodificar(con.recv_bytes(P.MAX_MENSAGEM))
            recebeu.set()
            con.close()
        fio_falso = threading.Thread(target=falso, daemon=True)
        fio_falso.start()
        try:
            r = self.abrir().propor("criar_nota", {"nome": "a"})
        finally:
            ouvinte.close()
        self.assertTrue(recebeu.is_set())
        self.assertEqual(vistos, ["ola"])
        self.assertEqual((r["decisao"], r["estado_execucao"]), ("resultado_indeterminado", "indeterminada"))

    def test_cada_propor_e_um_pedido_novo(self):
        self.subir()
        porta = self.abrir()
        porta.propor("criar_nota", {"nome": "a"})
        primeiro = porta.ultimo_pedido
        porta.propor("criar_nota", {"nome": "a"})
        self.assertNotEqual(porta.ultimo_pedido, primeiro)
        self.assertEqual(len(self.execucoes), 2)


class TestFreio(BasePorta):
    def test_freio_vale_na_porta_mesmo_sem_guardiao(self):
        porta = self.abrir()
        porta.acionar_freio()
        self.assertTrue(porta.freio_acionado)
        r = porta.propor("criar_nota", {})
        self.assertEqual((r["decisao"], r["estado_execucao"]), ("recusada_freio", "nao_iniciada"))

    def test_freio_com_acao_em_curso_chega_ao_guardiao_rapido(self):
        self.liberar.clear()
        self.subir()
        porta = self.abrir()
        fio = threading.Thread(target=lambda: porta.propor("criar_nota", {"nome": "a"}), daemon=True)
        fio.start()
        self.assertTrue(self.comecou.wait(5))
        inicio = time.monotonic()
        porta.acionar_freio()
        self.assertLess(time.monotonic() - inicio, 1.5)
        self.assertTrue(self.guardiao.freio.is_set())
        self.liberar.set()
        fio.join(5)
        self.assertEqual(porta.propor("criar_nota", {})["decisao"], "recusada_freio")
        self.assertEqual(len(self.execucoes), 1)

    def test_freio_do_guardiao_e_respeitado_pela_porta(self):
        self.subir()
        porta = self.abrir()
        self.guardiao.acionar_freio("terminal")
        r = porta.propor("criar_nota", {})
        self.assertEqual(r["decisao"], "recusada_freio")
        self.assertTrue(porta.freio_acionado)


class GuardiaoFalso:
    """Guardião falso controlado pelo teste: aperto de mão só depois de `soltar`; depois responde a cada
    mensagem com `responder(msg, sessao, contador)` (None = não responde). Registra os tipos recebidos."""

    def __init__(self, caso, responder=None, aceitar=True, segurar=False):
        self.chave = b"f" * 32
        os.makedirs(caso.pasta, exist_ok=True)
        A.gravar_chave(caso.pasta, self.chave)
        self.ouvinte = connection.Listener(caso.endereco, family=FAMILIA, authkey=self.chave)
        self.soltar = threading.Event()
        if not segurar:
            self.soltar.set()
        self.tipos = []
        self.recebeu = threading.Event()
        self.responder = responder
        self.sessao = P.nova_sessao()
        self.contador = P.Contador()
        if aceitar:
            threading.Thread(target=self._rodar, daemon=True).start()

    def _rodar(self):
        self.soltar.wait(10)
        try:
            con = self.ouvinte.accept()
        except Exception:
            return
        try:
            while True:
                msg = P.decodificar(con.recv_bytes(P.MAX_MENSAGEM))
                self.tipos.append(msg["tipo"])
                self.recebeu.set()
                if msg["tipo"] == "ola":
                    resposta = ("pronto", {"guardiao": "falso"})
                elif msg["tipo"] == "freio":
                    resposta = ("erro", {"id": None, "erro": "freio_acionado"})
                else:
                    resposta = self.responder(msg) if self.responder else None
                if resposta is not None:
                    tipo, campos = resposta
                    contador = campos.pop("_contador", None) or self.contador.proximo()
                    sessao = campos.pop("_sessao", None) or self.sessao
                    con.send_bytes(P.codificar(P.montar(tipo, sessao, contador, **campos)))
        except Exception:
            pass
        finally:
            con.close()

    def fechar(self):
        self.soltar.set()
        try:
            self.ouvinte.close()
        except OSError:
            pass                             # a pasta temporária já foi apagada no tearDown


class TestRevisao(BasePorta):
    """Casos levantados na revisão independente da 02.2d."""

    def falso(self, **opcoes):
        g = GuardiaoFalso(self, **opcoes)
        self.addCleanup(g.fechar)
        return g

    def test_freio_durante_o_aperto_de_mao_nao_deixa_o_pedido_sair(self):
        g = self.falso(responder=lambda m: ("resultado", {"id": m["id"], "dados": dados_ok()}), segurar=True)
        porta = self.abrir()
        saida = {}
        fio = threading.Thread(target=lambda: saida.update(r=porta.propor("criar_nota", {"nome": "a"})),
                               daemon=True)
        fio.start()
        time.sleep(0.2)                      # o propor está preso no aperto de mão
        porta.acionar_freio()                # não consegue a trava: o freio fica pendente
        g.soltar.set()
        fio.join(10)
        self.assertEqual((saida["r"]["decisao"], saida["r"]["estado_execucao"]), ("recusada_freio", "nao_iniciada"))
        deadline = time.monotonic() + 5
        while "freio" not in g.tipos and time.monotonic() < deadline:
            time.sleep(0.02)
        self.assertNotIn("propor", g.tipos)
        self.assertIn("freio", g.tipos)      # o guardião ficou sabendo do freio

    def test_guardiao_congelado_nao_trava_propor_nem_freio(self):
        self.falso(aceitar=False)            # escuta, mas nunca faz o aperto de mão
        porta = self.abrir(tempo_resposta=0.3)
        inicio = time.monotonic()
        r = porta.propor("criar_nota", {"nome": "a"})
        self.assertLess(time.monotonic() - inicio, 3)
        self.assertEqual((r["decisao"], r["estado_execucao"]), ("recusada_falha_porta", "nao_iniciada"))
        inicio = time.monotonic()
        porta.acionar_freio()
        self.assertLess(time.monotonic() - inicio, 1.5)

    def test_interrupcao_na_espera_fecha_o_canal(self):
        g = self.falso()                     # recebe o propor e não responde
        porta = self.abrir()
        original = PG._Canal.aguardar

        def interrompe(canal, chave, espera, tempo):
            if chave not in ("ola", "freio"):
                raise KeyboardInterrupt
            return original(canal, chave, espera, tempo)
        PG._Canal.aguardar = interrompe
        try:
            with self.assertRaises(KeyboardInterrupt):
                porta.propor("criar_nota", {"nome": "a"})
        finally:
            PG._Canal.aguardar = original
        self.assertFalse(porta._canal.vivo)
        deadline = time.monotonic() + 5
        while "propor" not in g.tipos and time.monotonic() < deadline:
            time.sleep(0.02)
        self.assertIn("propor", g.tipos)

    def test_resposta_com_sessao_errada_nao_e_aceita(self):
        self.falso(responder=lambda m: ("resultado", {"id": m["id"], "dados": dados_ok(),
                                                      "_sessao": P.nova_sessao()}))
        r = self.abrir(tempo_acao=2).propor("criar_nota", {"nome": "a"})
        self.assertEqual((r["decisao"], r["estado_execucao"]), ("resultado_indeterminado", "indeterminada"))

    def test_resposta_com_contador_repetido_nao_e_aceita(self):
        self.falso(responder=lambda m: ("resultado", {"id": m["id"], "dados": dados_ok(), "_contador": 1}))
        r = self.abrir(tempo_acao=2).propor("criar_nota", {"nome": "a"})
        self.assertEqual((r["decisao"], r["estado_execucao"]), ("resultado_indeterminado", "indeterminada"))

    def test_resultado_de_outro_pedido_nao_e_aceito(self):
        self.falso(responder=lambda m: ("resultado", {"id": "0" * 32, "dados": dados_ok()}))
        r = self.abrir(tempo_acao=0.5).propor("criar_nota", {"nome": "a"})
        self.assertEqual(r["decisao"], "resultado_indeterminado")

    def test_ocupado_vira_falha_da_porta_sem_inicio(self):
        self.falso(responder=lambda m: ("erro", {"id": m["id"], "erro": "ocupado"}))
        r = self.abrir().propor("criar_nota", {"nome": "a"})
        self.assertEqual((r["executada"], r["decisao"], r["estado_execucao"]),
                         (False, "recusada_falha_porta", "nao_iniciada"))

    def test_falha_no_envio_vira_nao_iniciada(self):
        self.subir()
        porta = self.abrir()
        original = PG._Canal.enviar

        def quebra(canal, tipo, **campos):
            if tipo == "propor":
                raise OSError("cano quebrado")
            return original(canal, tipo, **campos)
        PG._Canal.enviar = quebra
        try:
            r = porta.propor("criar_nota", {"nome": "a"})
        finally:
            PG._Canal.enviar = original
        self.assertEqual((r["decisao"], r["estado_execucao"]), ("recusada_falha_porta", "nao_iniciada"))
        self.assertEqual(self.execucoes, [])

    def test_argumentos_que_nao_sao_pares_sao_recusados(self):
        r = self.abrir().propor("criar_nota", 5)
        self.assertEqual((r["decisao"], r["estado_execucao"]), ("recusada_argumentos", "nao_iniciada"))

    def test_consultar_id_desconhecido(self):
        self.subir()
        self.assertIsNone(self.abrir().consultar("0" * 32))

    def test_ultimo_pedido_comeca_vazio(self):
        self.assertIsNone(self.abrir().ultimo_pedido)

    def test_freio_dado_no_guardiao_aparece_na_porta_sem_novo_pedido(self):
        self.subir()
        porta = self.abrir()
        porta.recibos_pendentes()            # abre o canal
        self.guardiao.acionar_freio("terminal")
        porta.desfazer("a1b2c3d4e5f6")
        self.assertTrue(porta.freio_acionado)


class TestImportacoes(unittest.TestCase):
    def test_porta_guardiao_so_importa_o_permitido(self):
        import ast
        caminho = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "porta_guardiao.py")
        with open(caminho, encoding="utf-8") as f:
            arvore = ast.parse(f.read())
        nomes = set()
        for no in ast.walk(arvore):
            if isinstance(no, ast.Import):
                nomes.update(a.name.split(".")[0] for a in no.names)
            elif isinstance(no, ast.ImportFrom):
                nomes.add((no.module or "").split(".")[0])
        self.assertEqual(nomes, {"threading", "time", "multiprocessing", "types", "porta_acao", "guardiao"})
        usados = {no.attr for no in ast.walk(arvore) if isinstance(no, ast.Attribute)}
        usados |= {no.id for no in ast.walk(arvore) if isinstance(no, ast.Name)}
        for proibido in ("pickle", "recv", "send", "subprocess", "socket", "Pipe", "ConnectionWrapper"):
            self.assertNotIn(proibido, usados)


class TestNuvem(unittest.TestCase):
    def test_envio_a_nuvem_usa_a_auditoria_de_sempre(self):
        with tempfile.TemporaryDirectory() as tmp:
            arquivo = os.path.join(tmp, "auditoria.jsonl")
            porta = PG.PortaGuardiao({}, endereco="x", pasta=tmp, arquivo_auditoria=arquivo)
            porta.preparar_envio_nuvem("plano_b", "groq", "a" * 64, "m")
            porta.auditar_envio_nuvem("plano_b", "groq", "a" * 64, "m")
            with open(arquivo, encoding="utf-8") as f:
                self.assertEqual(len(f.read().splitlines()), 1)   # preparar só confere; auditar grava

    def test_envio_a_nuvem_recusado_com_freio(self):
        with tempfile.TemporaryDirectory() as tmp:
            porta = PG.PortaGuardiao({}, endereco=os.path.join(tmp, "nada.sock"), pasta=tmp,
                                     arquivo_auditoria=os.path.join(tmp, "a.jsonl"))
            porta.acionar_freio()
            with self.assertRaises(porta_acao.AcaoNaoAutorizada):
                porta.preparar_envio_nuvem("plano_b", "groq", "a" * 64, "m")

    def test_ferramentas_so_leitura(self):
        porta = PG.PortaGuardiao({}, endereco="x", pasta=tempfile.gettempdir(),
                                 arquivo_auditoria=os.path.join(tempfile.gettempdir(), "qg-teste-aud.jsonl"))
        with self.assertRaises(TypeError):
            porta.ferramentas()["y"] = 2


if __name__ == "__main__":
    unittest.main()
