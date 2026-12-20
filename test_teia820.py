from itertools import repeat
from unittest import TestCase

from teia740 import RegraDeComposicao
from teia820 import RegistroComFotografia


class FotografiaTest(TestCase):
    def test_fotografia_estavel_apos_revisao(self):
        db=RegistroComFotografia()
        self.addCleanup(db.close)
        regra=RegraDeComposicao('R','S','T')
        k=('C','a','T','b')
        db.observar_lote([('R',('C','a','R','x'),1,'F'),('S',('C','x','S','b'),1,'G')])
        foto=db.fotografar_contexto('C')
        prova=db.consultar_derivacao_indexada(k,[regra])
        self.assertEqual(foto.consultar_lote([k,k],[regra]),(prova,prova))
        db.revisar('off','S',ativa=False,autor='A',motivo='M')
        self.assertEqual(foto.consultar_lote([k],[regra]),(prova,))
        self.assertEqual(db.fotografar_contexto('C').consultar_lote([k],[regra])[0].estado,'desconhecida')
        with self.assertRaises(ValueError):
            foto.consultar_lote(repeat(k),[regra])
        with self.assertRaises(ValueError):
            foto.consultar_lote([('D',*k[1:])],[regra])
