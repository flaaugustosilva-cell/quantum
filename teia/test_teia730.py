import sqlite3
from itertools import repeat
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from teia690 import Apoio, RegistroContinuo
from teia730 import Teia


class AquisicaoEmLotesTest(TestCase):
    chave = ('turno', 'a', 'ativa', 'b')

    def test_colisao_reverte_lote_e_aquisicao_persiste_em_v69(self):
        with TemporaryDirectory() as pasta:
            caminho = Path(pasta) / 'registro.db'
            db = Teia.abrir_registro_em_lotes(caminho)
            positivo = ('P', self.chave, 1, 'F')
            negativo = ('N', self.chave, -1, 'G')
            try:
                self.assertEqual(db.observar_lote([positivo, positivo]), (True, False))
                with self.assertRaises(ValueError):
                    db.observar_lote([negativo, ('P', self.chave, -1, 'F')])
                self.assertEqual(db.consultar(self.chave), Apoio(1, 0))
                self.assertEqual(db.observar_lote([negativo, positivo]), (True, False))
                with self.assertRaises(ValueError):
                    db.observar_lote(repeat(positivo))
            finally:
                db.close()
            legado = RegistroContinuo(caminho)
            try:
                self.assertEqual(legado.consultar(self.chave), Apoio(1, 1))
                self.assertTrue(legado.revisar('R', 'N', ativa=False, autor='A', motivo='M'))
                self.assertEqual(legado.consultar(self.chave), Apoio(1, 0))
            finally:
                legado.close()

    def test_rollback_entre_observacao_e_contagem(self):
        db = Teia.abrir_registro_em_lotes()
        self.addCleanup(db.close)
        db._db.execute("""
            CREATE TEMP TRIGGER falha BEFORE INSERT ON apoio69 BEGIN
                SELECT RAISE(ABORT, 'falha simulada');
            END
        """)
        item = ('P', self.chave, 1, 'F')
        with self.assertRaises(sqlite3.IntegrityError):
            db.observar_lote([item])
        self.assertEqual(db.consultar(self.chave), Apoio(0, 0))
        db._db.execute('DROP TRIGGER falha')
        self.assertEqual(db.observar_lote([item]), (True,))
