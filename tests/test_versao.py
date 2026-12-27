import re
import unittest
from unittest.mock import patch

import main


class TestVersao(unittest.TestCase):
    def test_formato(self):
        self.assertRegex(main.VERSAO, r"^\d+\.\d+(?:\.\d+)?$")

    def test_aparece_no_cabecalho(self):
        saidas = []
        with (
            patch.object(main, "Memory"),
            patch.object(main, "AIEngine"),
            patch.object(main, "carregar_fatos", return_value={"usuario": {}, "quantum": {}}),
            patch("builtins.input", side_effect=["sair"]),
            patch("builtins.print", side_effect=lambda *a, **k: saidas.append(" ".join(map(str, a)))),
        ):
            main.main()
        self.assertIn(f"QUANTUM v{main.VERSAO} - Assistente científico", saidas)


if __name__ == "__main__":
    unittest.main()
