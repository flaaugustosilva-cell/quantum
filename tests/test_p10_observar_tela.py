"""P10: observar a tela só sob pedido, s/n do portão, imagem só em memória, nenhuma ação."""

import ast
import base64
import io
import os
import tempfile
import json
import unittest
from unittest import mock

from PIL import Image

import observar_tela as ot
from autorizacao import PortaoAutorizacao


def _tela(largura=1920, altura=1080):
    return Image.new("RGB", (largura, altura), (30, 120, 200))


class TestReduzir(unittest.TestCase):
    def test_lado_maior_vira_1024_e_cabe_no_teto_da_ponte(self):
        url, (l, a) = ot.reduzir_e_codificar(_tela())
        self.assertEqual((l, a), (1024, 576))
        self.assertTrue(url.startswith("data:image/jpeg;base64,"))
        self.assertLessEqual(len(url), ot.MAX_DATA_URL)
        Image.open(io.BytesIO(base64.b64decode(url.split(",", 1)[1]))).verify()

    def test_tela_pequena_nao_aumenta(self):
        _url, tamanho = ot.reduzir_e_codificar(_tela(800, 600))
        self.assertEqual(tamanho, (800, 600))

    def test_ruido_que_nao_cabe_vira_erro(self):
        with mock.patch.object(ot, "MAX_DATA_URL", 100):
            with self.assertRaises(ot.ErroCaptura):
                ot.reduzir_e_codificar(_tela())


class TestFluxo(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)
        self.enviados = []

        def enviar(mensagens, imagem):
            self.enviados.append((mensagens, imagem))
            return "Vejo o Bloco de Notas. 1) Clique em Arquivo."

        self.obs = ot.ObservadorTela(capturar=_tela, enviar=enviar)
        self.saida = []

    def _portao(self, resposta):
        return PortaoAutorizacao(
            registro=self.obs.registro(),
            ler_terminal=lambda _p: resposta,
            escrever=self.saida.append,
            arquivo_auditoria=os.path.join(self.pasta.name, "auditoria.jsonl"),
        )

    def test_sim_envia_uma_vez_e_descarta(self):
        texto = self.obs.observar(self._portao("s"), "como salvo?")
        self.assertIn("Bloco de Notas", texto)
        self.assertEqual(len(self.enviados), 1)
        mensagens, imagem = self.enviados[0]
        self.assertTrue(imagem.startswith("data:image/jpeg;base64,"))
        self.assertIn("como salvo?", mensagens[0]["texto"])
        self.assertIn("nunca diga que fez algo", mensagens[0]["texto"])
        self.assertFalse(self.obs.tem_captura())

    def test_nao_nada_sai_e_descarta(self):
        texto = self.obs.observar(self._portao("n"), "")
        self.assertIn("nada saiu", texto)
        self.assertEqual(self.enviados, [])
        self.assertFalse(self.obs.tem_captura())

    def test_portao_mostra_destino_e_tamanho_nunca_a_imagem(self):
        self.obs.observar(self._portao("n"), "")
        tela = "\n".join(map(str, self.saida))
        self.assertIn(ot.DESTINO, tela)
        self.assertIn("1024", tela)
        self.assertNotIn("base64", tela)
        with open(os.path.join(self.pasta.name, "auditoria.jsonl"), encoding="utf-8") as f:
            self.assertNotIn("base64", f.read())

    def test_aviso_diz_que_a_captura_ja_foi_tirada(self):
        """B2 (22a): "feche antes" chegava tarde, porque a pergunta vem depois da captura."""
        self.obs.observar(self._portao("n"), "")
        tela = "\n".join(map(str, self.saida))
        self.assertIn("JÁ foi tirada", tela)
        self.assertNotIn("feche o que for privado antes", tela)

    def test_freio_recusa_sem_envio(self):
        portao = self._portao("s")
        portao.acionar_freio()
        self.obs.observar(portao, "")
        self.assertEqual(self.enviados, [])
        self.assertFalse(self.obs.tem_captura())

    def test_pergunta_padrao(self):
        self.obs.observar(self._portao("s"), "   ")
        self.assertIn(ot.PERGUNTA_PADRAO, self.enviados[0][0][0]["texto"])

    def test_falha_de_captura_nao_chega_ao_portao(self):
        def quebra():
            raise OSError("sem tela")
        obs = ot.ObservadorTela(capturar=quebra, enviar=lambda *a: "x")
        self.assertIn("Não consegui capturar", obs.observar(mock.Mock(), ""))

    def test_captura_aprovada_vale_uma_vez_e_so_com_o_codigo_certo(self):
        dados = self.obs.capturar()
        self.assertIsNone(self.obs._retirar("0" * 64))
        self.assertFalse(self.obs.tem_captura())
        with self.assertRaises(ot.ErroCaptura):
            self.obs._enviar_captura(dados["captura"], "p")

    def test_falha_no_envio_tambem_descarta(self):
        def falha(_m, _i):
            raise ot.ErroCaptura("ponte fora")
        obs = ot.ObservadorTela(capturar=_tela, enviar=falha)
        portao = PortaoAutorizacao(registro=obs.registro(), ler_terminal=lambda _p: "s",
                                   escrever=lambda *_: None,
                                   arquivo_auditoria=os.path.join(self.pasta.name, "a.jsonl"))
        self.assertIn("Não consegui enviar", obs.observar(portao, ""))
        self.assertFalse(obs.tem_captura())


class TestSemAcao(unittest.TestCase):
    def test_modulo_nao_importa_nada_que_aja_no_pc(self):
        caminho = os.path.join(os.path.dirname(ot.__file__), "observar_tela.py")
        with open(caminho, encoding="utf-8") as f:
            arvore = ast.parse(f.read())
        nomes = set()
        for no in ast.walk(arvore):
            if isinstance(no, ast.Import):
                nomes.update(a.name.split(".")[0] for a in no.names)
            elif isinstance(no, ast.ImportFrom) and no.module:
                nomes.add(no.module.split(".")[0])
        proibidos = {"pyautogui", "pynput", "keyboard", "mouse", "ctypes", "win32api", "subprocess", "os"}
        self.assertEqual(nomes & proibidos, set())

    def test_imagem_nunca_vai_para_disco(self):
        with open(os.path.join(os.path.dirname(ot.__file__), "observar_tela.py"), encoding="utf-8") as f:
            texto = f.read()
        self.assertNotIn("open(", texto)
        self.assertNotIn(".save(", texto.replace('imagem.save(buffer', ''))



class TestEnvioPelaPonte(unittest.TestCase):
    def test_usa_a_chave_e_nao_a_tupla(self):
        """P12b: carregar_aparelho devolve (chave, criada); passar a tupla dava AttributeError no PC."""
        import sys
        import types
        from cryptography.hazmat.primitives.asymmetric import ec
        from ferramentas import conta_pc
        chave = ec.generate_private_key(ec.SECP256R1())
        enviados = {}

        class Resposta:
            status_code = 200
            content = b'{"resposta":"ok"}'

            def json(self):
                return {"resposta": "ok"}

        class Cliente:
            def __init__(self, **_k):
                pass

            def __enter__(self):
                return self

            def __exit__(self, *_a):
                return False

            def post(self, url, content, headers):
                enviados["autorizacao"] = headers["authorization"]
                enviados["corpo"] = json.loads(content)
                return Resposta()

        falso_httpx = types.SimpleNamespace(Client=Cliente, HTTPError=Exception)
        with mock.patch.dict(sys.modules, {"httpx": falso_httpx}), \
                mock.patch.object(conta_pc, "carregar_aparelho", return_value=(chave, False)), \
                mock.patch.object(conta_pc, "ler_ponte", return_value="https://ponte.exemplo.workers.dev"):
            self.assertEqual(ot._enviar_pela_ponte([{"papel": "estudante", "texto": "x"}], "data:image/jpeg;base64,AA"), "ok")
        self.assertTrue(enviados["autorizacao"].startswith("QP2 "))
        # Sem "contexto": vazio, ele ligaria as instruções da conversa livre na ponte (ponte/worker.js).
        self.assertEqual(set(enviados["corpo"]), {"versao", "mensagens", "imagem"})

if __name__ == "__main__":
    unittest.main()
