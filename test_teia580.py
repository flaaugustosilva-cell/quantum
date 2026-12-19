import unittest

from teia580 import Teia


class Autoavaliacao(unittest.TestCase):
    def test_exclui_ramo_refutado_e_superconjunto(self):
        t = Teia()
        self.addCleanup(t.close)
        t.aprender('gato não tem voo')
        q = ('gato tem voo e gato tem plumagem ou gato tem cauda e gato tem pelo '
             'ou gato tem cauda?')
        r = t.autoavaliar(t.ciclo(q))
        self.assertEqual(r['resolvidas'], 1)
        self.assertEqual(r['rotas_de_confirmacao'], [['gato possui cauda?']])
        self.assertEqual(len(r['lacunas']), 4)
        self.assertEqual(t.autoavaliar(t.ciclo('gato tem voo?'))['rotas_de_confirmacao'], [])
