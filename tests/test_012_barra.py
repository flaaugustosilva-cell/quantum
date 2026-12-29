"""A barra de título na cor do tema: só a própria janela, só cor, e a exceção da auditoria não se alarga."""

import ast
import unittest
from pathlib import Path
from unittest import mock

import auditoria_codigo as AC
import barra_janela

RAIZ = Path(__file__).resolve().parent.parent
TEXTO = (RAIZ / "barra_janela.py").read_text(encoding="utf-8")


class JanelaFalsa:
    def wm_frame(self):
        return "0x1a2b"


class TestPintar(unittest.TestCase):
    def _pintar(self, resposta=0):
        dwmapi = mock.Mock()
        dwmapi.DwmSetWindowAttribute.return_value = resposta
        with mock.patch.object(barra_janela.ctypes, "WinDLL", create=True, return_value=dwmapi) as abrir, \
                mock.patch.object(barra_janela.ctypes, "byref", lambda objeto: objeto):
            feito = barra_janela.pintar(JanelaFalsa(), "#102030", "#a0b0c0", True)
        abrir.assert_called_once_with("dwmapi")
        return feito, dwmapi.DwmSetWindowAttribute.call_args_list

    def test_so_tres_atributos_de_cor_na_janela_recebida(self):
        feito, chamadas = self._pintar()
        self.assertTrue(feito)
        self.assertEqual([(c.args[0].value, c.args[1], c.args[2].value) for c in chamadas],
                         [(0x1a2b, 20, 1), (0x1a2b, 35, 0x302010), (0x1a2b, 36, 0xc0b0a0)])

    def test_windows_recusa_ou_nao_tem_a_biblioteca(self):
        self.assertFalse(self._pintar(resposta=-2147024809)[0])
        with mock.patch.object(barra_janela.ctypes, "WinDLL", create=True, side_effect=OSError):
            self.assertFalse(barra_janela.pintar(JanelaFalsa(), "#102030", "#a0b0c0", False))


class TestExcecaoFechada(unittest.TestCase):
    def test_o_arquivo_real_e_o_permitido(self):
        self.assertTrue(AC._so_pinta_barra(TEXTO))

    def test_qualquer_alargamento_e_recusado(self):
        for nome, ruim in {
            "outra biblioteca": TEXTO.replace('WinDLL("dwmapi")', 'WinDLL("user32")'),
            "outra função": TEXTO.replace("DwmSetWindowAttribute", "DwmGetWindowAttribute"),
            "outro atributo": TEXTO.replace("(20, int(escura))", "(13, int(escura))"),
            "outra janela": TEXTO.replace("int(janela.wm_frame(), 16)", "int(janela, 16)"),
            "linha a mais": TEXTO + "\nctypes.windll.user32.LockWorkStation()\n",
        }.items():
            with self.subTest(nome):
                self.assertNotEqual(ruim, TEXTO)
                self.assertFalse(AC._so_pinta_barra(ruim))

    def test_so_a_janela_usa_o_modulo(self):
        usam = set()
        for pasta in (".", "guardiao", "ferramentas"):
            for caminho in (RAIZ / pasta).glob("*.py"):
                for no in ast.walk(ast.parse(caminho.read_text(encoding="utf-8-sig"))):
                    nomes = [a.name for a in no.names] if isinstance(no, ast.Import) else \
                        [no.module] if isinstance(no, ast.ImportFrom) else []
                    if "barra_janela" in nomes:
                        usam.add(caminho.name)
        self.assertEqual(usam, {"janela.py"})


if __name__ == "__main__":
    unittest.main()
