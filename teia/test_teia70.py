import unittest,itertools
from teia70 import Teia,combinar
from corpus60 import preparar
class Composicao(unittest.TestCase):
    def setUp(self):
        self.t=Teia();self.addCleanup(self.t.close)
        self.t.aprender('a possui x;a não possui y;b possui z;a antes de b;b antes de c')
    def test_tabela(self):
        for a,b in itertools.product((-1,0,1),repeat=2):
            self.assertEqual(combinar('e',a,b),-1 if -1 in (a,b) else 0 if 0 in (a,b) else 1)
            self.assertEqual(combinar('ou',a,b),1 if 1 in (a,b) else 0 if 0 in (a,b) else -1)
    def test_conj(self):self.assertEqual(self.t.compor('a possui x e também b possui z')[0],1)
    def test_neg(self):self.assertEqual(self.t.compor('negação de (a possui x e também a possui y)')[0],1)
    def test_unknown(self):self.assertEqual(self.t.compor('negação de a possui z')[0],0)
    def test_precedencia(self):self.assertEqual(self.t.compor('a possui x ou então a possui y e também a possui y')[0],1)
    def test_parenteses(self):self.assertEqual(self.t.compor('(a possui x ou então a possui y) e também a possui y')[0],-1)
    def test_deducao(self):self.assertEqual(self.t.compor('a antes de c e também negação de c antes de a')[0],1)
    def test_ordem(self):
        for p in itertools.permutations(['a possui x','a possui y','a possui z']):
            self.assertEqual(self.t.compor(' e também '.join(p))[0],-1)
            self.assertEqual(self.t.compor(' ou então '.join(p))[0],1)
    def test_invalida(self):
        for q in ['(a possui x','a possui x e também','a possui x )','negação de','']:
            with self.assertRaises(ValueError):self.t.compor(q)
    def test_sem_mutacao(self):
        n=self.t.db.total_changes;self.t.compor('a possui x e também b possui z');self.assertEqual(n,self.t.db.total_changes)
    def test_revisao(self):
        self.t.corrigir('a não possui x');self.assertEqual(self.t.compor('a possui x e também b possui z')[0],-1)
    def test_aprendida(self):
        preparar(self.t);self.assertEqual(self.t.compor('bichano é dotado de bigodes e também a possui x')[0],1)
    def test_explicacao(self):
        r=self.t.responder('avaliar a possui x e também a possui y?');self.assertTrue(r.startswith('Refutado'));self.assertEqual(self.t.responder('por quê?'),r)
    def test_todos_ramos(self):self.assertEqual(len(self.t.compor('a possui y e também b possui z')[1]),2)
