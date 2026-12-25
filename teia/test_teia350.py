import unittest
from teia350 import Teia
class Teste35(unittest.TestCase):
    def setUp(self):
        self.t=Teia();self.addCleanup(self.t.close)
    def test_documento(self):
        self.assertEqual(self.t.aprender_documento('gato possui pelo e cauda.','a')[0],2)
        self.assertEqual(self.t.consultar_mensagem('gato possui pelo?')['valor'],0)
    def test_recusa(self):
        self.assertEqual(self.t.aprender_documento('gato possui pelo e talvez cauda.','a')[0],0)
    def test_abstracao(self):
        self.t.aprender_documento('gato possui pelo. cão possui pelo.','a')
        self.assertEqual(self.t.abstrair(['gato','cão'])['atributos'],['pelo'])
    def test_conjuncao(self):
        self.t.conversar(':ensinar gato possui pelo')
        self.assertEqual(self.t.compreender('gato possui pelo e gato possui asa?')['valor'],0)
    def test_composicao(self):
        self.assertIn('Indeterminado',self.t.responder_composto('gato possui asa?'))
    def test_ciclo(self):
        self.t.ciclo(':documento fonte|gato possui pelo.')
        self.assertIn('Indeterminado',self.t.ciclo('gato possui pelo?')['resposta'])
