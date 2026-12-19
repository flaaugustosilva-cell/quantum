import unittest,os,random
from teia260 import Teia,TeiaCompacta

class Teste26(unittest.TestCase):
    def setUp(self):
        self.t=Teia();self.addCleanup(self.t.close)
        self.t.aprender('alfa influencia beta; beta influencia gama; gama inibe alfa')
    def test_rodada_simultanea(self):
        g=self.t.teia_compacta();a,b,c=[self.t.id(x) for x in ('alfa','beta','gama')]
        x=g.estado({a:3});y=g.rodada(x)
        self.assertEqual([g.nivel(y,i) for i in (a,b,c)],[2,2,0])
        z=g.rodada(y)
        self.assertEqual([g.nivel(z,i) for i in (a,b,c)],[1,3,1])
        self.assertEqual(len(x),1)
    def test_snapshot(self):
        g=self.t.teia_compacta()
        self.t.aprender('beta influencia delta')
        self.assertEqual(g.n,3)
        self.assertEqual(self.t.teia_compacta().n,4)
    def test_alegacao_excluida(self):
        self.t.observar('alfa influencia gama','f')
        self.t.aprender('alfa não influencia gama')
        self.assertEqual(self.t.teia_compacta().m,3)
    def test_limites(self):
        for kw in ({'max_n':2},{'max_m':2}):
            with self.assertRaises(ValueError):self.t.teia_compacta(**kw)
        g=self.t.teia_compacta()
        with self.assertRaises(ValueError):g.rodada(b'\xff')
        with self.assertRaises(ValueError):g.rodada(b'\0',2)
    def test_csr_invalido(self):
        with self.assertRaises(ValueError):TeiaCompacta([1],[0,1],[1],[1])
    def test_grafo_vazio_de_arestas(self):
        self.t.aprender('alfa possui pelos')
        g=TeiaCompacta([1],[0,0],[],[])
        self.assertEqual(g.rodada(g.estado({1:3})),b'\x02')
    @unittest.skipUnless(os.environ.get('TEIA_NATIVE'),'motor opcional não compilado')
    def test_paridade_nativo(self):
        rng=random.Random(260)
        for n in (1,2,3,4,5,31,32,33,1001):
            offset=[0];origem=[];peso=[]
            for i in range(n):
                for _ in range(rng.randrange(7)):
                    origem.append(rng.randrange(n));peso.append(rng.choice([-1,1]))
                offset.append(len(origem))
            g=TeiaCompacta(range(1,n+1),offset,origem,peso)
            g.habilitar_nativo(os.environ['TEIA_NATIVE'])
            x=g.estado({i:rng.randrange(4) for i in range(1,n+1)})
            ref=g.propagar(x,5)
            for threads in (1,2,4):self.assertEqual(g.propagar(x,5,threads,True),ref)
