from concurrent.futures import ThreadPoolExecutor
from itertools import repeat
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from teia690 import Apoio, RegistroContinuo, Teia


class RegistroContinuoTest(TestCase):
    chave = ('turno', 'A', 'aciona', 'B')

    def test_revisao_reversivel_e_retry(self):
        db = Teia.abrir_registro_continuo()
        self.addCleanup(db.close)
        self.assertTrue(db.observar('E1', self.chave, 1, fonte='F'))
        db.observar('E2', self.chave, -1, fonte='G')
        self.assertEqual(db.consultar(self.chave).estado, 'contraditória')
        self.assertTrue(db.revisar('R1', 'E1', ativa=False, autor='A', motivo='erro'))
        self.assertFalse(db.observar('E1', self.chave, 1, fonte='F'))
        self.assertEqual(db.consultar(self.chave), Apoio(0, 1))
        db.revisar('R2', 'E1', ativa=True, autor='A', motivo='restaura')
        self.assertFalse(db.revisar('R1', 'E1', ativa=False, autor='A', motivo='erro'))
        with self.assertRaises(ValueError):
            db.observar('E1', self.chave, -1, fonte='F')
        with self.assertRaises(ValueError):
            db.revisar('R1', 'E1', ativa=True, autor='A', motivo='erro')
        self.assertEqual(db.consultar(self.chave), Apoio(1, 1))

    def test_limite_de_chave(self):
        db = RegistroContinuo()
        self.addCleanup(db.close)
        with self.assertRaises(ValueError):
            db.observar('E', repeat('a'), 1, fonte='F')
        with self.assertRaises(ValueError):
            db.consultar('abcd')
        self.assertEqual(db.consultar(self.chave), Apoio(0, 0))

    def test_dois_escritores_e_reabertura(self):
        with TemporaryDirectory() as pasta:
            caminho = Path(pasta) / 'registro.db'

            def gravar(prefixo):
                db = RegistroContinuo(caminho)
                try:
                    for i in range(16):
                        db.observar(f'{prefixo}-{i}', self.chave, 1, fonte=prefixo)
                finally:
                    db.close()

            with ThreadPoolExecutor(2) as pool:
                tuple(pool.map(gravar, ('F1', 'F2')))
            db = RegistroContinuo(caminho)
            try:
                self.assertEqual(db.consultar(self.chave), Apoio(32, 0))
                self.assertEqual(db.consultar(('outro', *self.chave[1:])), Apoio(0, 0))
            finally:
                db.close()
