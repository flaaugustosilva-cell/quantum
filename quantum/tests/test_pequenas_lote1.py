"""Pequenas correções do lote 1 (07/11/2026): A2 com NFD e termo longo; roteiro valida antes de perguntar."""
import unicodedata
import unittest
from unittest.mock import Mock

import avaliar_roteiro
import proposta_comando as pc


class TestA2(unittest.TestCase):
    def test_acento_decomposto_nao_traz_pedaco_da_frase(self):
        nfc = "pesquise na wikipédia sobre xátomo"
        nfd = unicodedata.normalize("NFD", nfc)
        a, b = pc.identificar_proposta(nfc), pc.identificar_proposta(nfd)
        self.assertEqual(b.comando, "wikipedia")
        self.assertEqual(b.argumento, "xátomo")
        self.assertEqual((a.argumento, a.comando_completo), (b.argumento, b.comando_completo))

    def test_artigos_com_nfd(self):
        nfd = unicodedata.normalize("NFD", "procure artigos sobre fotossíntese")
        self.assertEqual(pc.identificar_proposta(nfd).argumento, "fotossíntese")

    def test_termo_de_200_passa_e_de_201_nao_vira_proposta(self):
        for comando in ("pesquise na wikipédia sobre ", "procure artigos sobre "):
            ok = pc.identificar_proposta(comando + "a" * 200)
            self.assertIsNotNone(ok, comando)
            self.assertEqual(len(ok.argumento), 200)
            self.assertIsNone(pc.identificar_proposta(comando + "a" * 201), comando)


class TestRoteiroValidaAntes(unittest.TestCase):
    def principal(self, argumentos):
        perguntar = Mock(return_value="sim")
        codigo = avaliar_roteiro.principal(argumentos, perguntar=perguntar)
        return codigo, perguntar

    def test_modelo_de_nuvem_do_ollama_e_recusado_sem_perguntar(self):
        codigo, perguntar = self.principal(["gpt-oss:120b-cloud"])
        self.assertEqual(codigo, 1)
        perguntar.assert_not_called()

    def test_nome_invalido_e_recusado_sem_perguntar(self):
        codigo, perguntar = self.principal(["nome inválido!"])
        self.assertEqual(codigo, 1)
        perguntar.assert_not_called()

    def test_pensamento_invalido_e_recusado_sem_perguntar(self):
        codigo, perguntar = self.principal(["gemma4:e2b", "talvez"])
        self.assertEqual(codigo, 1)
        perguntar.assert_not_called()

    def test_validacao_aceita_modelo_local_normal(self):
        avaliar_roteiro.validar_modelo_e_pensamento("gemma4:e2b", "ligado")


if __name__ == "__main__":
    unittest.main()
