from unittest import TestCase

from teia740 import RegraDeComposicao
from teia780 import ModeloMultimarcador
from teia790 import PlanoTransferencia
from teia800 import RegistroIntegrado


class IntegracaoTest(TestCase):
    def test_excecao_e_sonda_em_uma_leitura(self):
        db=RegistroIntegrado()
        self.addCleanup(db.close)
        regra=RegraDeComposicao('R','S','T')
        modelo=ModeloMultimarcador(regra,'tipo',('A','B'),())
        plano=PlanoTransferencia(regra,('origem-1','origem-2'),(('p','sonda','v'),))
        chave=('destino','a','T','b')
        db.observar_lote([('R',('destino','a','R','x'),1,'F'),('S',('destino','x','S','b'),1,'F'),
                          ('P1',('origem-1','p','sonda','v'),1,'F'),('P2',('origem-2','p','sonda','v'),1,'F')])
        self.assertEqual(db.consultar_integrado(chave,modelo,plano).estado,'alvo_indeterminado')
        db.observar('P3',('destino','p','sonda','v'),1,fonte='F')
        self.assertEqual(db.consultar_integrado(chave,modelo,plano).estado,'derivada')
        db.observar('M',('destino','x','tipo','B'),1,fonte='F')
        self.assertEqual(db.consultar_integrado(chave,modelo,plano).marcador.identificador,'M')
        self.assertEqual(db.consultar(chave).estado,'desconhecida')
