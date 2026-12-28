"""Lembrar se a escuta da chamada ficou ligada (`escuta_lembrada.py`). Só arquivos temporários."""

import os
import tempfile
import unittest
from unittest.mock import patch

import escuta_lembrada


class TestEscutaLembrada(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.arquivo = os.path.join(pasta.name, "escuta.txt")
        troca = patch.object(escuta_lembrada, "ARQUIVO_ESCUTA", self.arquivo)
        troca.start()
        self.addCleanup(troca.stop)

    def conteudo(self):
        with open(self.arquivo, "rb") as leitura:
            return leitura.read()

    def test_sem_arquivo_vale_desligada_e_ler_nao_cria_nada(self):
        self.assertFalse(escuta_lembrada.ficou_ligada())
        self.assertFalse(os.path.exists(self.arquivo))

    def test_guarda_so_uma_palavra_e_troca_a_anterior(self):
        for ligada, palavra in ((True, b"ligada"), (True, b"ligada"), (False, b"desligada"), (True, b"ligada")):
            self.assertTrue(escuta_lembrada.lembrar(ligada))
            self.assertEqual(self.conteudo(), palavra)
            self.assertEqual(escuta_lembrada.ficou_ligada(), ligada)

    def test_na_duvida_vale_desligada(self):
        for conteudo in (b"", b"lig", b"ligada\n", b"LIGADA", b"desligada", b"ligada" * 1000, b"\xff\xfe"):
            with open(self.arquivo, "wb") as saida:
                saida.write(conteudo)
            self.assertFalse(escuta_lembrada.ficou_ligada(), conteudo[:20])

    def test_disco_que_falha_avisa_quem_chamou(self):
        os.mkdir(self.arquivo)
        self.assertFalse(escuta_lembrada.lembrar(True))
        self.assertFalse(escuta_lembrada.ficou_ligada())

    def test_o_padrao_fica_na_pasta_dados(self):
        self.assertEqual(escuta_lembrada.caminho_dados("quantum_escuta.txt"), os.path.join("dados", "quantum_escuta.txt"))


if __name__ == "__main__":
    unittest.main()
