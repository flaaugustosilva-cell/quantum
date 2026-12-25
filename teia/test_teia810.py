from unittest import TestCase

from teia740 import RegraDeComposicao
from teia810 import RegistroIndexado


class PremissasIndexadasTest(TestCase):
    def test_revisao_atualiza_elegibilidade(self):
        db=RegistroIndexado()
        self.addCleanup(db.close)
        regra=RegraDeComposicao('R','S','T')
        chave=('C','a','T','b')
        db.observar_lote([
            ('R',('C','a','R','x'),1,'F'),('RN',('C','a','R','x'),-1,'G'),
            ('S',('C','x','S','b'),1,'F'),
        ])
        self.assertEqual(db.consultar_derivacao_indexada(chave,[regra]).estado,'desconhecida')
        db.revisar('off','RN',ativa=False,autor='A',motivo='M')
        self.assertEqual(db.consultar_derivacao_indexada(chave,[regra]).estado,'derivada')
        db.revisar('on','RN',ativa=True,autor='A',motivo='M')
        self.assertEqual(db.consultar_derivacao_indexada(chave,[regra]).estado,'desconhecida')
