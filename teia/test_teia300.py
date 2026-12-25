import unittest
from teia300 import Teia
class Teste30(unittest.TestCase):
    def setUp(self):
        self.t=Teia();self.addCleanup(self.t.close)
        for f in ('chuva influencia rio','rio influencia lago','chuva possui água'):
            self.t.conversar(':ensinar '+f)
    def test_reuso(self):
        self.t.contexto_relacional('chuva possui água?',rodadas=1); g=self.t._snapshot
        m=self.t.contexto_relacional('chuva possui água?',rodadas=1)
        self.assertIs(g,self.t._snapshot)
        self.assertIn('lago',[c['conceito'] for c in m['contexto_associativo']])
    def test_invalidacao(self):
        self.t.contexto_relacional('chuva possui água?');g=self.t._snapshot
        self.t.conversar(':ensinar lago influencia mar')
        self.t.contexto_relacional('chuva possui água?');self.assertIsNot(g,self.t._snapshot)
    def test_limpar(self):
        self.t.contexto_relacional('chuva possui água?');self.t.limpar_contexto();self.assertIsNone(self.t._estado)
    def test_sem_promocao(self):
        for _ in range(3):m=self.t.contexto_relacional('chuva possui lago?')
        self.assertEqual(m['valor'],0)
