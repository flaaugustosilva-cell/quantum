from unittest import TestCase

from teia740 import RegraDeComposicao
from teia790 import PlanoTransferencia, RegistroComTransferencia


class TransferenciaTest(TestCase):
    def test_sinais_e_revisoes(self):
        db=RegistroComTransferencia()
        self.addCleanup(db.close)
        plano=PlanoTransferencia(RegraDeComposicao('R','S','T'),('C1','C2'),(('s','sonda','x'),))
        chave=('D','a','T','b')
        db.observar_lote([('R',('D','a','R','x'),1,'F'),('S',('D','x','S','b'),1,'F'),
                          ('P1',('C1','s','sonda','x'),-1,'F'),('P2',('C2','s','sonda','x'),-1,'F')])
        self.assertEqual(db.consultar_transferencia(chave,plano).estado,'alvo_indeterminado')
        db.observar('PD',('D','s','sonda','x'),-1,fonte='G')
        self.assertEqual(db.consultar_transferencia(chave,plano).estado,'derivada')
        db.revisar('V','P2',ativa=False,autor='A',motivo='M')
        self.assertEqual(db.consultar_transferencia(chave,plano).estado,'referencia_divergente')
        db.observar('N',chave,-1,fonte='G')
        self.assertEqual(db.consultar_transferencia(chave,plano).estado,'refutada')
