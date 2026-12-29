"""P11: pedidos do celular para o PC. Sem rede (ponte simulada), sem disco além de pasta temporária."""
import datetime
import json
import os
import tempfile
import unittest

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

import fila_celular as F
from ferramentas import conta_pc as C
from sugestao_frase import PROIBIDOS

CODIGO = "ABCD-EFGH-JKLM-NPQR-STUV-WXYZ-2345-6789"
CHAVE = C.derivar_chave(CODIGO)


EM = "2026-12-21T10:00:00.000Z"      # formato do `toISOString` do App
AGORA = datetime.datetime(2026, 12, 21, 11, 0, tzinfo=datetime.timezone.utc)


def item(id_, pedido, chave=CHAVE, em=EM):
    iv = os.urandom(12)
    claro = json.dumps({"pedido": pedido, "em": em}).encode()
    return {"id": id_, "em": "x", "dados": {"f": "qc/1", "iv": C.b64url(iv), "c": C.b64url(AESGCM(chave).encrypt(iv, claro, b"qc/1")), "z": 0}}


class PonteFalsa:
    def __init__(self, itens, erro=None):
        self.itens, self.erro, self.apagados = itens, erro, None

    def ler(self):
        if self.erro:
            raise F.ErroFila(self.erro)
        return self.itens

    def apagar(self, ids):
        self.apagados = list(ids)


def rodar(ponte, respostas, codigo=CODIGO):
    saida, feitos = [], []
    resp = iter(respostas)
    F.tratar(ponte, lambda _: codigo, lambda _: next(resp), saida.append, feitos.append, PROIBIDOS,
             agora=lambda: AGORA)
    return "".join(saida), feitos


class TestBloqueio(unittest.TestCase):
    def test_variacoes_que_mudam_modo_sao_barradas(self):
        for ruim in ("verificar desligada", "Verificar ligado.", "pensar ligada", "pensar ligado!", "planejar ligada",
                     "corrigir rota nuvem.", "registrar experiência", "registrar experiencia.", "desfazer.",
                     "desfazer abc", "parar!", "analisar nuvem.", "limpar fontes.", "usar  nuvem", "Usar Groq",
                     "sintetizar nuvem 1 2", "Sair", "sair.", "fila.", "FILA", "tela agora", "propor melhorias"):
            self.assertIsNone(F.pedido_valido(ruim, PROIBIDOS), ruim)

    def test_pedido_comum_de_tela_e_barrado(self):
        for ruim in ("clique em Arquivo", "abra o Chrome", "Por favor, abra o Bloco de Notas e escreva oi",
                     "digite Olá no campo Nome"):
            self.assertIsNone(F.pedido_valido(ruim, PROIBIDOS), ruim)

    def test_permitidos(self):
        for bom in ("criar nota resumo_u03", "Criar nota x", "wikipedia Popper", "o que é falseabilidade?",
                    "pesquisar Kuhn paradigmas"):
            self.assertEqual(F.pedido_valido(bom, PROIBIDOS), bom)


class TestTratar(unittest.TestCase):
    def test_so_faz_com_sim_e_apaga_os_tratados(self):
        p = PonteFalsa([item("a", "criar nota resumo_u03"), item("b", "wikipedia Popper")])
        saida, feitos = rodar(p, ["sim", "nao"])
        self.assertEqual(feitos, ["criar nota resumo_u03"])
        self.assertEqual(p.apagados, ["a", "b"])
        self.assertIn("Nada é feito sem o seu sim", saida)

    def test_recusa_comandos_proibidos_e_texto_invalido(self):
        p = PonteFalsa([item("a", "fila"), item("b", "sair"), item("c", "usar nuvem"), item("d", "tela agora"),
                        item("e", "x" * 401), item("f", "linha1\nlinha2\u0007"), item("g", 123), item("h", "pensar ligado")])
        saida, feitos = rodar(p, [])
        self.assertEqual(feitos, [])
        self.assertEqual(sorted(p.apagados), list("abcdefgh"))

    def test_codigo_errado_nao_apaga_nada(self):
        outra = C.derivar_chave("ABCD-EFGH-JKLM-NPQR-STUV-WXYZ-2345-6788")
        p = PonteFalsa([item("a", "criar nota x", chave=outra)])
        saida, feitos = rodar(p, [])
        self.assertEqual((feitos, p.apagados), ([], []))
        self.assertIn("Fica na fila", saida)
        p2 = PonteFalsa([item("a", "criar nota x")])
        saida, feitos = rodar(p2, [], codigo="curto")
        self.assertIsNone(p2.apagados)
        self.assertIn("continuam na fila", saida)

    def test_fila_vazia_e_erro_da_ponte(self):
        self.assertIn("Nenhum pedido", rodar(PonteFalsa([]), [])[0])
        self.assertIn("Deploy", rodar(PonteFalsa([], erro="Deploy"), [])[0])

    def test_interromper_mantem_os_nao_tratados(self):
        def resposta(_):
            raise KeyboardInterrupt
        p = PonteFalsa([item("a", "criar nota x"), item("b", "criar nota y")])
        saida = []
        F.tratar(p, lambda _: CODIGO, resposta, saida.append, lambda t: None, PROIBIDOS)
        self.assertEqual(p.apagados, [])


class TestData(unittest.TestCase):
    """B3 (22f): vale a data de dentro do pedido cifrado, não a que a ponte informa."""

    def test_mostra_a_data_do_celular_e_ignora_a_da_ponte(self):
        falso = dict(item("a", "criar nota x"), em="\x1b[2J2099-01-01T00:00")
        saida, feitos = rodar(PonteFalsa([falso]), ["sim"])
        esperado = datetime.datetime(2026, 12, 21, 10, 0, tzinfo=datetime.timezone.utc).astimezone()
        self.assertIn("enviado em " + esperado.strftime("%d/%m/%Y %H:%M"), saida)
        self.assertNotIn("2099", saida)
        self.assertNotIn("\x1b", saida)
        self.assertNotIn("Atenção", saida)
        self.assertEqual(feitos, ["criar nota x"])

    def test_data_estranha_avisa_e_ainda_pergunta(self):
        casos = {"2026-12-19T10:00:00.000Z": "antigo", "2026-12-21T12:00:00.000Z": "futuro",
                 "ontem": "data válida", None: "data válida", 5: "data válida", "\x1b[2J": "data válida",
                 "2026-12-21T10:00:00": "data válida", "0001-01-01T00:00:00+23:00": ""}
        for em, trecho in casos.items():
            with self.subTest(em=em):
                p = PonteFalsa([item("a", "criar nota x", em=em)])
                saida, feitos = rodar(p, ["nao"])
                self.assertIn("Atenção", saida)
                self.assertIn(trecho, saida)
                self.assertNotIn("\x1b", saida)
                self.assertEqual((feitos, p.apagados), ([], ["a"]))

    def test_o_mesmo_pedido_duas_vezes_so_e_feito_uma(self):
        p = PonteFalsa([item("a", "criar nota x"), item("b", "criar nota x"),
                        item("c", "criar nota x", em="2026-12-21T10:05:00.000Z")])
        saida, feitos = rodar(p, ["sim", "sim"])
        self.assertEqual(feitos, ["criar nota x"] * 2)       # a e c: datas diferentes são dois pedidos
        self.assertEqual(p.apagados, ["a", "b", "c"])
        self.assertIn("repetição", saida)

    def test_validade_e_a_mesma_da_ponte(self):
        raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(raiz, "ponte", "worker.js"), encoding="utf-8") as f:
            self.assertIn("validadeMs: 24 * 3600 * 1000", f.read())
        self.assertEqual(F.VALIDADE, datetime.timedelta(hours=24))


class TestErroNoMeio(unittest.TestCase):
    def test_erro_ao_processar_ainda_apaga_o_aceito(self):
        p = PonteFalsa([item("a", "criar nota x"), item("b", "criar nota y")])
        def explode(_):
            raise RuntimeError("x")
        with self.assertRaises(RuntimeError):
            F.tratar(p, lambda _: CODIGO, lambda _: "sim", lambda *_: None, explode, PROIBIDOS)
        self.assertEqual(p.apagados, ["a"])

    def test_ctrl_c_ao_processar_para_e_apaga_so_o_aceito(self):
        p = PonteFalsa([item("a", "criar nota x"), item("b", "criar nota y")])
        def corta(_):
            raise KeyboardInterrupt
        F.tratar(p, lambda _: CODIGO, lambda _: "sim", lambda *_: None, corta, PROIBIDOS)
        self.assertEqual(p.apagados, ["a"])


class Resposta:
    def __init__(self, status, corpo):
        self.status_code, self.conteudo, self.headers = status, json.dumps(corpo).encode(), {}

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def iter_bytes(self):
        yield self.conteudo


class Cliente:
    def __init__(self, corpo_get, status_get=200):
        self.get_r = Resposta(status_get, corpo_get)
        self.posts = []

    def stream(self, metodo, url, headers):
        self.url_get, self.cab_get = url, headers
        return self.get_r

    def post(self, url, content, headers):
        self.posts.append((url, json.loads(content), headers))
        return Resposta(200, {"apagados": 1})


class TestPonte(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        C.carregar_aparelho(self.tmp.name)
        C.gravar_ponte("https://ponte.exemplo.invalid", self.tmp.name)

    def test_le_e_apaga_assinado(self):
        cli = Cliente({"fila": [{"id": "a"}, {"x": 1}, "lixo"]})
        p = F.Ponte(cliente=cli, pasta=self.tmp.name)
        self.assertEqual(p.ler(), [{"id": "a"}])
        self.assertEqual(cli.url_get, "https://ponte.exemplo.invalid/v1/fila")
        self.assertTrue(cli.cab_get["authorization"].startswith("QP2 "))
        p.apagar(["a"])
        url, corpo, cab = cli.posts[0]
        self.assertEqual(corpo, {"acao": "apagar", "ids": ["a"]})
        self.assertEqual(cab["origin"], C.ORIGEM_APP)

    def test_ponte_antiga_e_pc_sem_pareamento(self):
        with self.assertRaises(F.ErroFila):
            F.Ponte(cliente=Cliente({"erro": "nao_encontrado"}, 404), pasta=self.tmp.name).ler()
        with tempfile.TemporaryDirectory() as vazio:
            with self.assertRaises(F.ErroFila):
                F.Ponte(cliente=Cliente({}), pasta=vazio).ler()


class TestFonte(unittest.TestCase):
    def test_sem_execucao_nem_gravacao(self):
        with open(F.__file__, encoding="utf-8") as f:
            fonte = f.read()
        for proibido in ("subprocess", "eval(", "exec(", "os.system", "open(", "API_KEY", "environ"):
            self.assertNotIn(proibido, fonte)


if __name__ == "__main__":
    unittest.main()
