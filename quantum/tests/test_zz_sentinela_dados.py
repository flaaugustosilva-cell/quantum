import tempfile
import unittest
from pathlib import Path

import tests
from tests import sentinela_dados as sentinela


class TestSentinelaDados(unittest.TestCase):
    """Roda por último (nome test_zz): a suíte não pode mexer em dados/ real."""

    def test_suite_nao_criou_apagou_nem_alterou_arquivos_em_dados(self):
        depois = sentinela.fotografar()
        achados = sentinela.diferencas(tests.FOTO_DADOS_INICIAL, depois)
        self.assertEqual([], achados, f"A suíte mexeu em dados/: {achados}")


class TestFerramentaDaSentinela(unittest.TestCase):
    def test_detecta_criado_alterado_e_apagado(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            (pasta / "a.txt").write_text("um", encoding="utf-8")
            (pasta / "b.txt").write_text("dois", encoding="utf-8")
            antes = sentinela.fotografar(pasta)
            self.assertEqual([], sentinela.diferencas(antes, sentinela.fotografar(pasta)))

            (pasta / "a.txt").write_text("um mais longo", encoding="utf-8")
            (pasta / "b.txt").unlink()
            (pasta / "c.txt").write_text("novo", encoding="utf-8")
            achados = sentinela.diferencas(antes, sentinela.fotografar(pasta))
            self.assertEqual(
                ["criado: c.txt", "apagado: b.txt", "alterado: a.txt"], achados
            )

    def test_pasta_inexistente_da_foto_vazia(self):
        self.assertEqual({}, sentinela.fotografar(Path("pasta_que_nao_existe_xyz")))

    def test_modulo_nao_le_conteudo_de_arquivos(self):
        texto = Path(sentinela.__file__).read_text(encoding="utf-8")
        for proibido in ("open(", "read_text", "read_bytes"):
            self.assertNotIn(proibido, texto.split('"""', 2)[2])


if __name__ == "__main__":
    unittest.main()
