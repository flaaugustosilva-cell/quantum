"""Visual da janela (2.0): cores legíveis, iguais às do App, e módulo que só cuida da aparência."""

import ast
import pathlib
import re
import unittest

import visual_janela as V

RAIZ = pathlib.Path(__file__).resolve().parent.parent


def _luz(cor):
    partes = [int(cor[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    partes = [p / 12.92 if p <= 0.04045 else ((p + 0.055) / 1.055) ** 2.4 for p in partes]
    return 0.2126 * partes[0] + 0.7152 * partes[1] + 0.0722 * partes[2]


def contraste(a, b):
    maior, menor = sorted((_luz(a), _luz(b)), reverse=True)
    return (maior + 0.05) / (menor + 0.05)


class TestVisual(unittest.TestCase):
    def test_todo_texto_tem_contraste_de_leitura(self):
        pares = [(V.TEXTO, V.FUNDO), (V.APOIO, V.FUNDO), (V.DESTAQUE, V.FUNDO), (V.TEXTO, V.SUPERFICIE),
                 (V.DESTAQUE, V.SUPERFICIE), (V.BRANCO, V.MARCA)]
        for fundo, texto, por_cima, desligado in V._CORES.values():
            pares += [(texto, fundo), (texto, por_cima), (desligado, fundo)]
        for texto, fundo in pares:
            with self.subTest(texto=texto, fundo=fundo):
                self.assertGreaterEqual(contraste(texto, fundo), 4.5 if (texto, fundo) != (V.APOIO, V.MARCA) else 3)

    def test_cores_iguais_as_do_app_no_modo_escuro(self):
        pagina = (RAIZ / "universidade" / "index.html").read_text(encoding="utf-8").lower()
        for cor in (V.FUNDO, V.SUPERFICIE, V.TEXTO, V.APOIO, V.LINHA, V.DESTAQUE, V.MARCA):
            with self.subTest(cor=cor):
                self.assertRegex(pagina, r"--q-[\w-]+:\s*" + re.escape(cor.lower()))

    def test_so_aparencia(self):
        arvore = ast.parse((RAIZ / "visual_janela.py").read_text(encoding="utf-8"))
        self.assertFalse([no for no in ast.walk(arvore) if isinstance(no, (ast.Import, ast.ImportFrom))])


if __name__ == "__main__":
    unittest.main()
