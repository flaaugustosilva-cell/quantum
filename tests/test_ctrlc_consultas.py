"""Ctrl+C durante pesquisar, wikipedia e artigos: sem erro longo. Sem internet."""

import unittest
from unittest.mock import patch

import main
from tests.test_t18a_verificacao_cruzada import rodar


def _interrompe(termo):
    raise KeyboardInterrupt


class TestCtrlCConsultas(unittest.TestCase):
    def _fontes_que_interrompem(self):
        return {
            "wikipedia": (_interrompe, "à Wikipédia", "Wikipédia"),
            "wikipédia": (_interrompe, "à Wikipédia", "Wikipédia"),
            "artigos": (_interrompe, "ao OpenAlex", "OpenAlex"),
        }

    def test_ctrl_c_em_wikipedia_e_artigos_volta_ao_prompt(self):
        for comando in ("wikipedia átomo", "artigos efeito fotoelétrico"):
            with patch.object(
                main, "_FONTES_CIENTIFICAS", self._fontes_que_interrompem()
            ):
                memoria, engine, saida = rodar([comando, "s"])
            self.assertIn("Consulta interrompida.", saida)
            self.assertIn("QUANTUM encerrado.", saida)  # o laço continuou
            engine.gerar_resposta.assert_not_called()
            self.assertEqual(memoria.mensagens, [])

    def test_ctrl_c_em_pesquisar_volta_ao_prompt(self):
        with (
            patch.object(main, "servico_pesquisa_web", return_value="tavily"),
            patch.object(main, "pesquisar_web", side_effect=KeyboardInterrupt),
        ):
            memoria, engine, saida = rodar(["pesquisar o que é um átomo", "s"])
        self.assertIn("Consulta interrompida.", saida)
        self.assertIn("QUANTUM encerrado.", saida)
        engine.gerar_resposta.assert_not_called()
        self.assertEqual(memoria.mensagens, [])

    def test_depois_do_ctrl_c_o_programa_continua_funcionando(self):
        with patch.object(
            main, "_FONTES_CIENTIFICAS", self._fontes_que_interrompem()
        ):
            memoria, engine, saida = rodar(["wikipedia átomo", "s", "Pergunta?"])
        self.assertIn("Consulta interrompida.", saida)
        self.assertIn("QUANTUM: Resposta do modelo.", saida)
        engine.gerar_resposta.assert_called_once()


if __name__ == "__main__":
    unittest.main()
