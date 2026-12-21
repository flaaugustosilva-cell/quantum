import sqlite3
from unittest import TestCase

from teia690 import Apoio
from teia860 import RegistroComSubstituicao


class SubstituicaoTest(TestCase):
    def test_idempotencia_e_outra_fonte(self):
        db=RegistroComSubstituicao()
        self.addCleanup(db.close)
        k=('C','a','r','b')
        db.observar_lote([('F',k,1,'fonte'),('G',k,1,'outra')])
        self.assertTrue(db.substituir('V','F','N',-1,autor='A',motivo='M'))
        self.assertEqual(db.consultar(k),Apoio(1,1))
        db.revisar('off','N',ativa=False,autor='A',motivo='M')
        self.assertFalse(db.substituir('V','F','N',-1,autor='A',motivo='M'))
        self.assertEqual(db.consultar(k),Apoio(1,0))
        with self.assertRaises(ValueError):
            db.substituir('V','F','N',1,autor='A',motivo='M')

    def test_erro_reverte_operacao(self):
        db=RegistroComSubstituicao()
        self.addCleanup(db.close)
        k=('C','a','r','b')
        db.observar('F',k,1,fonte='origem')
        db._db.execute("""
            CREATE TEMP TRIGGER falha BEFORE UPDATE ON apoio69 BEGIN
                SELECT RAISE(ABORT,'falha');
            END
        """)
        with self.assertRaises(sqlite3.IntegrityError):
            db.substituir('V','F','N',-1,autor='A',motivo='M')
        self.assertEqual(db.consultar(k),Apoio(1,0))
        db._db.execute('DROP TRIGGER falha')
        self.assertTrue(db.substituir('V','F','N',-1,autor='A',motivo='M'))
        self.assertEqual(db.consultar(k),Apoio(0,1))
