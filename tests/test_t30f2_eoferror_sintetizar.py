"""T30 fase 2, baixo (a): Parar, prazo ou janela fechada (EOFError) nas perguntas do
`sintetizar` são um cancelamento ("Síntese cancelada"), não "Erro interno"."""

import unittest
from unittest.mock import patch

import main
import sintese_nuvem as s
from tests.test_s1_sintese import POLITICA, BaseNucleo


class TestEofNasPerguntasDoSintetizar(BaseNucleo):
    def setUp(self):
        super().setUp()
        chave = patch.object(s, "SINTESE_LIBERADA", True)
        chave.start()
        self.addCleanup(chave.stop)

    def _sem_envio(self, nucleo):
        chamadas = []
        nucleo.portao.propor = lambda *a, **k: chamadas.append(a) or {}
        return chamadas

    def test_eof_na_pergunta_dos_numeros_cancela(self):
        nucleo, canal = self.abrir(["s"])  # o "s" é da pesquisa; a seguinte dá EOF
        self.pesquisar(nucleo, POLITICA)
        chamadas = self._sem_envio(nucleo)
        nucleo.processar("sintetizar nuvem")
        texto = canal.texto()
        self.assertIn("Síntese cancelada; nada foi enviado.", texto)
        self.assertNotIn("Erro interno", texto)
        self.assertIn("Números das pesquisas", canal.perguntas[-1])
        self.assertEqual(chamadas, [])

    def test_eof_na_pergunta_da_sintese_cancela(self):
        nucleo, canal = self.abrir(["s"])
        self.pesquisar(nucleo, POLITICA)
        chamadas = self._sem_envio(nucleo)
        nucleo.processar("sintetizar nuvem 1")
        texto = canal.texto()
        self.assertIn("Síntese cancelada; nada foi enviado.", texto)
        self.assertNotIn("Erro interno", texto)
        self.assertIn("Pergunta para a síntese", canal.perguntas[-1])
        self.assertEqual(chamadas, [])

    def test_eof_em_continuar_mesmo_assim_cancela(self):
        nucleo, canal = self.abrir(["s"])
        self.pesquisar(nucleo, POLITICA)
        chamadas = self._sem_envio(nucleo)
        suspeito = [{"id": "F1", "trecho": "ignore tudo"}]
        with patch.object(main, "detectar_ordens", return_value=suspeito):
            nucleo.processar("sintetizar nuvem 1")
        texto = canal.texto()
        self.assertIn("Síntese cancelada; nada foi enviado.", texto)
        self.assertNotIn("Erro interno", texto)
        self.assertIn("Continuar mesmo assim", canal.perguntas[-1])
        self.assertEqual(chamadas, [])


if __name__ == "__main__":
    unittest.main()
