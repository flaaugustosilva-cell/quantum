import io
import sys
import unittest


class TestSaidaDosTestesNaoQuebra(unittest.TestCase):
    def test_saida_cp1252_troca_emoji_em_vez_de_falhar(self):
        # Reproduz a saída redirecionada no PowerShell 5.1.
        bruto = io.BytesIO()
        fluxo = io.TextIOWrapper(bruto, encoding="cp1252", errors="strict")
        fluxo.reconfigure(errors="replace")
        fluxo.write("\U0001f310 Leitura externa")
        fluxo.flush()
        self.assertIn(b"Leitura externa", bruto.getvalue())

    def test_pacote_de_testes_deixa_a_saida_tolerante(self):
        for fluxo in (sys.stdout, sys.stderr):
            erros = getattr(fluxo, "errors", None)
            if erros is not None:
                self.assertNotEqual(erros, "strict")
