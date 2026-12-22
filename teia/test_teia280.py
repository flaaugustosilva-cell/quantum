import unittest
from teia280 import Teia
from teia240 import extrair_controlado

class Teste28(unittest.TestCase):
    def setUp(self):self.t=Teia();self.addCleanup(self.t.close)
    def test_conversar_nao_escreve(self):
        self.t.conversar('gato possui pelo')
        self.assertEqual(self.t.db.execute('SELECT count(*) FROM fato').fetchone()[0],0)
        self.assertEqual(self.t.consultar_mensagem('gato possui pelo?')['estado'],'desconhecido')
    def test_ensino(self):
        self.assertIn('Registro',self.t.conversar(':ensinar Gato tem pelo.'))
        self.assertEqual(self.t.consultar_mensagem('gato possui pelo?')['valor'],1)
        m=self.t.consultar_mensagem('gato não possui pelo?')
        self.assertEqual(m['valor'],-1)
        # The proposition embedded in a composed answer round-trips exactly.
        frase=self.t.compor_mensagem(m).split(': ',1)[1].split('. ',1)[0]
        self.assertEqual(extrair_controlado(frase),m['proposicao'])
    def test_alegacoes(self):
        self.t.conversar(':observar fonte 1|gato possui pelo')
        m=self.t.consultar_mensagem('gato possui pelo?')
        self.assertEqual((m['estado'],m['valor']),('somente alegações',0))
        self.t.conversar(':observar fonte 2|gato não possui pelo')
        self.assertEqual(self.t.consultar_mensagem('gato possui pelo?')['estado'],'alegações conflitantes')
        self.t.conversar(':ensinar gato possui pelo')
        m=self.t.consultar_mensagem('gato possui pelo?')
        self.assertEqual((m['valor'],m['alegacoes']['contrarias']),(1,1))
    def test_deducao(self):
        self.t.conversar(':ensinar gato é um mamífero')
        self.t.conversar(':ensinar mamífero é um animal')
        self.assertEqual(self.t.consultar_mensagem('gato é um animal?')['origem'],'dedução local')
    def test_invalido(self):
        self.assertIn('Não interpretado',self.t.conversar(':ensinar todo animal possui patas'))
        self.assertIn('Não interpretado',self.t.conversar('ele possui patas?'))
