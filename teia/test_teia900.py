from unittest import TestCase
from teia740 import RegraDeComposicao
from teia880 import Hipotese
from teia900 import RegistroDeliberativo


class DeliberacaoTest(TestCase):
    def test_ambiguidade_e_fato_direto(self):
        db=RegistroDeliberativo()
        self.addCleanup(db.close)
        k=('C','a','T','b')
        s=('C','p','S','v')
        r=RegraDeComposicao('R','S','T')
        alternativas=[(Hipotese('A',((s,1),)),r),(Hipotese('B',((s,-1),)),r)]
        self.assertEqual(db.decidir(k,alternativas,[],[(s,1)]).sonda.chave,s)
        db.observar('F',k,-1,fonte='origem')
        self.assertEqual(db.decidir(k,alternativas,[],[(s,1)]).estado,'refutada')
