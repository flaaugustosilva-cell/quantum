import os
import unittest
from unittest.mock import Mock, patch

from limpeza_texto import limpar_paragrafos
from web_search import MAX_WEB_ANSWER_LENGTH, pesquisar_web


class TestSemServicoDePesquisa(unittest.TestCase):
    """Sem TAVILY_API_KEY não há serviço de pesquisa: nada é enviado."""

    def setUp(self):
        ambiente = patch.dict(os.environ)
        ambiente.start()
        self.addCleanup(ambiente.stop)
        os.environ.pop("TAVILY_API_KEY", None)
        self.engine = Mock()

    def test_sem_chave_avisa_que_nao_ha_servico_e_nao_envia_nada(self):
        post = Mock()

        resultado = pesquisar_web(self.engine, "pergunta qualquer", post=post)

        self.assertFalse(resultado["success"])
        self.assertIn("TAVILY_API_KEY", resultado["error"])
        self.assertEqual(resultado["answer"], "")
        self.assertEqual(resultado["sources"], [])
        post.assert_not_called()
        self.assertEqual(self.engine.mock_calls, [])

    def test_pergunta_vazia_nao_chama_nada(self):
        post = Mock()

        resultado = pesquisar_web(self.engine, "  ", post=post)

        self.assertFalse(resultado["success"])
        self.assertTrue(resultado["error"])
        post.assert_not_called()
        self.assertEqual(self.engine.mock_calls, [])


class TestLimpezaDaResposta(unittest.TestCase):
    def test_limita_tamanho_e_remove_escape_de_terminal(self):
        resposta = "A" * 2000 + "\x1b[2J" + "B" * 5000

        limpa = limpar_paragrafos(resposta, MAX_WEB_ANSWER_LENGTH)

        self.assertEqual(len(limpa), 4000)
        self.assertNotIn("\x1b", limpa)

    def test_preserva_paragrafos_e_listas(self):
        resposta = (
            "## Resumo\r\n\r\n"
            "Parágrafo   um.\n\n\n\n"
            "* item 1\n"
            "* item 2\n\n"
            "1. passo\n"
            "2. passo"
        )

        self.assertEqual(
            limpar_paragrafos(resposta, MAX_WEB_ANSWER_LENGTH),
            "## Resumo\n\nParágrafo um.\n\n* item 1\n* item 2\n\n1. passo\n2. passo",
        )

    def test_remove_sequencias_de_terminal_sem_perder_quebras_de_linha(self):
        resposta = (
            "Linha 1\x1b[31m vermelha\x1b[0m\n"
            "Linha 2 \x1b]0;titulo forjado\x07fim\n"
            "Linha 3\tcom\x00controle‮ e bidi"
        )

        limpa = limpar_paragrafos(resposta, MAX_WEB_ANSWER_LENGTH)

        self.assertEqual(
            limpa, "Linha 1 vermelha\nLinha 2 fim\nLinha 3 com controle e bidi"
        )
        for caractere in ("\x1b", "\x07", "\x00", "\t", "‮"):
            self.assertNotIn(caractere, limpa)


if __name__ == "__main__":
    unittest.main()
