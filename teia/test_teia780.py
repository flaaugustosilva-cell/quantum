from unittest import TestCase

from teia740 import RegraDeComposicao
from teia780 import RegistroMultimarcador


class MultimarcadorTest(TestCase):
    def test_aprende_dois_e_remove_redundancia(self):
        db=RegistroMultimarcador()
        self.addCleanup(db.close)
        regra=RegraDeComposicao('R','S','T')
        exemplos=[]
        for i in range(12):
            c,a,x,b=str(i%2),f'a{i}',f'x{i}',f'b{i}'
            itens=[(a+'R',(c,a,'R',x),1,'F'),(a+'S',(c,x,'S',b),1,'G')]
            if i>=4:
                valor='alfa' if i<8 else 'beta'
                itens.append((a+'M',(c,x,'tipo',valor),1,'F'))
                if i<8:
                    itens.append((a+'Z',(c,x,'tipo','z-repetido'),1,'G'))
            db.observar_lote(itens)
            exemplos.append(((c,a,'T',b),i<4))
        self.assertEqual(db.ajustar_excecao(regra,'tipo',exemplos).valor,'alfa')
        modelo=db.ajustar_marcadores(regra,'tipo',exemplos)
        self.assertEqual(modelo.valores,('alfa','beta'))
        self.assertEqual(db.consultar_marcadores(exemplos[-1][0],modelo).marcador.chave[-1],'beta')
        self.assertEqual(db.consultar_marcadores(exemplos[0][0],modelo).estado,'derivada')
