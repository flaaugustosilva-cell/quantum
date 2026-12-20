from unittest import TestCase
from teia820 import RegistroComFotografia
from teia920 import consultar_caminho


class CaminhoTest(TestCase):
    def test_orcamento_e_ciclo(self):
        db=RegistroComFotografia()
        self.addCleanup(db.close)
        db.observar_lote([('A',('C','a','r','x'),1,'F'),('B',('C','x','s','a'),1,'F'),
                          ('D',('C','a','t','b'),1,'G')])
        f=db.fotografar_contexto('C')
        k=('C','a','consulta','b')
        self.assertEqual(consultar_caminho(f,k,'rst',orcamento=2).estado,'limite')
        prova=consultar_caminho(f,k,'rst',orcamento=3)
        self.assertEqual([p.identificador for p in prova.premissas],['A','B','D'])
        self.assertEqual(prova.expansoes,3)
