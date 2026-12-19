import unittest
from teia400 import Teia
class Teste40(unittest.TestCase):
    def setUp(self):self.t=Teia();self.addCleanup(self.t.close)
    def test_grupos(self):
        self.t.aprender_documento('gato possui pelo. cão possui pelo. ave possui pena.','a')
        self.assertEqual(self.t.descobrir_grupos()['grupos'],[{'atributos':['pelo'],'membros':['cão','gato']}])
        self.assertEqual(self.t.descobrir_grupos(2)['estado'],'limite')
    def test_conflito_grupo(self):
        self.t.aprender_documento('gato possui pelo. cão possui pelo. gato não possui pelo.','a')
        self.assertEqual(self.t.descobrir_grupos()['grupos'],[])
    def test_parafrase(self):
        self.t.observar_parafrase('gato carrega pelo','gato possui pelo')
        self.assertIsNone(self.t.traduzir_parafrase('ave carrega pena?'))
        self.t.observar_parafrase('cão carrega cauda','cão possui cauda')
        self.assertEqual(self.t.traduzir_parafrase('ave carrega pena?'),'ave possui pena?')
        self.assertIn('interpretacao_hipotetica',self.t.ciclo('ave carrega pena?'))
        self.t.observar_parafrase('vento carrega nuvem','vento influencia nuvem')
        self.assertIsNone(self.t.traduzir_parafrase('ave carrega pena?'))
    def test_revisao(self):
        for a in ['alfa','beta','gama','delta']:
            self.t.aprender_documento(f'{a} possui pelo. {a} possui cauda.','a')
        self.t.aprender_documento('novo possui pelo.','a')
        h=self.t.avaliar_alternativas('novo',['cauda','asa'])
        self.assertEqual([x['sinal'] for x in h],[1,0])
        self.t.aprender_documento('alfa não possui cauda.','b')
        self.assertTrue(self.t.revisar_alternativas('novo',h)[0]['mudou'])
