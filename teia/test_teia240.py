import unittest
from teia240 import Teia,extrair_controlado

class Teste24(unittest.TestCase):
    def test_tipos(self):
        self.assertEqual(extrair_controlado('O sabiá é um tipo de ave.'),('sabiá','é um tipo de','ave',1))
        self.assertEqual(extrair_controlado('O sabiá é uma ave.'),('sabiá','é um tipo de','ave',1))
    def test_nega(self):
        self.assertEqual(extrair_controlado('gato não tem asas'),('gato','possui','asas',-1))
    def test_rejeita(self):
        for s in ['Todo pássaro possui asas','ele possui asas','o gato possui asas e patas','o gato tem que voar',
                  'gato possui asas?','gato possui nada','gato talvez possui asas','gato possui asas, patas',
                  'gato possui asas porque voa','gato possui asas..','gato possui "asas"']:
            with self.subTest(s=s),self.assertRaises(ValueError):extrair_controlado(s)
    def test_separacao(self):
        t=Teia();self.addCleanup(t.close)
        n,r=t.observar('O gato tem pelo. Gato possui asas?','texto')
        self.assertEqual((n,len(r)),(1,1))
        self.assertEqual(t.avaliar_alegacao('gato','possui','pelo')['estado'],'hipótese')
        self.assertEqual(t.db.execute('select count(*) from fato').fetchone()[0],0)
