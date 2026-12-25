from unittest import TestCase

from teia880 import Hipotese, RegistroComHipoteses


class HipoteseTest(TestCase):
    def test_revisao_muda_veredito_sem_remover_hipotese(self):
        db = RegistroComHipoteses()
        self.addCleanup(db.close)
        chave = ('C','a','r','b')
        h = Hipotese('h', ((chave, 1),))
        m = [('A','A'),('B','B')]
        db.observar_lote([('A',chave,-1,'A'),('B',chave,-1,'B')])
        self.assertEqual(db.diagnosticar_hipoteses([h],m)[0].estado,'contradita')
        db.revisar('off','A',ativa=False,autor='C',motivo='controle')
        self.assertEqual(db.diagnosticar_hipoteses([h],m)[0].estado,'indeterminada')
        with self.assertRaises(ValueError):
            db.diagnosticar_hipoteses([h,h],m)
