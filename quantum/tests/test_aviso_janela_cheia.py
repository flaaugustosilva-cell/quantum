"""Aviso de janela de contexto quase cheia no chat local (item "Soltos").
Só texto para a tela, calculado das contagens que o Ollama informa."""

import unittest

import main


class TestAvisoJanelaCheia(unittest.TestCase):
    def test_com_folga_nao_avisa(self):
        medicao = {"contexto_tokens": 1000, "tokens": 500}
        self.assertIsNone(main.aviso_janela_cheia(medicao, 4096))

    def test_perto_do_limite_avisa_com_os_numeros(self):
        medicao = {"contexto_tokens": 3000, "tokens": 400}
        aviso = main.aviso_janela_cheia(medicao, 4096)
        self.assertIsNotNone(aviso)
        self.assertIn("3400 de 4096", aviso)

    def test_limite_exato_de_80_por_cento_avisa(self):
        medicao = {"contexto_tokens": 800, "tokens": 0}
        self.assertIsNotNone(main.aviso_janela_cheia(medicao, 1000))
        medicao = {"contexto_tokens": 799, "tokens": 0}
        self.assertIsNone(main.aviso_janela_cheia(medicao, 1000))

    def test_sem_contagem_confiavel_nao_avisa(self):
        self.assertIsNone(main.aviso_janela_cheia(None, 4096))
        self.assertIsNone(main.aviso_janela_cheia({}, 4096))
        self.assertIsNone(main.aviso_janela_cheia({"tokens": 4000}, 4096))
        self.assertIsNone(
            main.aviso_janela_cheia({"contexto_tokens": "x", "tokens": 4000}, 4096)
        )
        self.assertIsNone(
            main.aviso_janela_cheia({"contexto_tokens": True, "tokens": 4000}, 4096)
        )

    def test_limite_invalido_nao_quebra(self):
        medicao = {"contexto_tokens": 3000, "tokens": 400}
        self.assertIsNone(main.aviso_janela_cheia(medicao, 0))
        self.assertIsNone(main.aviso_janela_cheia(medicao, "4096"))

    def test_usa_o_num_ctx_do_programa_por_padrao(self):
        medicao = {"contexto_tokens": main.OLLAMA_NUM_CTX, "tokens": 1}
        self.assertIsNotNone(main.aviso_janela_cheia(medicao))

    def test_aviso_nao_traz_texto_do_usuario(self):
        medicao = {"contexto_tokens": 4000, "tokens": 50, "texto": "segredo"}
        self.assertNotIn("segredo", main.aviso_janela_cheia(medicao, 4096))


if __name__ == "__main__":
    unittest.main()
