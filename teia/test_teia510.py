import unittest

from teia510 import Teia


class Ativacao(unittest.TestCase):
    def test_sincronia_e_orcamento(self):
        with self.subTest('convergência e inibição'):
            t = Teia()
            self.addCleanup(t.close)
            t.aprender('alfa influencia ponte; beta inibe ponte; ponte influencia fim')
            self.assertEqual(t.selecionar_evidencias(['alfa', 'beta'])['evidencias'], [])
            r = t.selecionar_evidencias(['alfa'])
            self.assertIn('fim', {e['destino'] for e in r['evidencias']})
            self.assertTrue(t.selecionar_evidencias(['alfa'], orcamento=1)['truncado'])
