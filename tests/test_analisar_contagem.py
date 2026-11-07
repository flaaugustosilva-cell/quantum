"""`analisar`: o total de caracteres nunca é menor que o analisado (teste real da R1, 28/10)."""
import unittest

import main


def fonte(texto):
    return {"id": "F1", "rotulo": "x", "url": "https://x.test", "texto": texto}


class TestContagem(unittest.TestCase):
    def test_limpeza_que_expande_nao_faz_enviado_passar_do_total(self):
        # "…" vira "..." na normalização: 3000 reticências viram 9000 caracteres.
        fontes, _, enviados, total = main._limitar_fontes([fonte("…" * 3000)])
        self.assertEqual(total, 9000)
        self.assertEqual(enviados, len(fontes[0]["texto"]))
        self.assertLessEqual(enviados, total)

    def test_invariante_em_varios_textos(self):
        for texto in ("abc", "…" * 50, "a​b" * 20, "ﬁ" * 5000, "🙂" * 5000, "", "x" * 9000):
            with self.subTest(texto=texto[:10]):
                _, _, enviados, total = main._limitar_fontes([fonte(texto)])
                self.assertLessEqual(enviados, total)

    def test_invisiveis_removidos_saem_do_total(self):
        _, removidos, enviados, total = main._limitar_fontes([fonte("a​b​c")])
        self.assertEqual((removidos, enviados, total), (2, 3, 3))

    def test_varias_fontes_somam(self):
        _, _, enviados, total = main._limitar_fontes([fonte("a" * 10), fonte("…" * 10)])
        self.assertEqual((enviados, total), (40, 40))


if __name__ == "__main__":
    unittest.main()
