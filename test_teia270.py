import os,random,unittest
from teia260 import Teia as V26
from teia270 import Teia,TeiaCompacta

class Teste27(unittest.TestCase):
    def test_compactacao(self):
        a=V26();b=Teia();self.addCleanup(a.close);self.addCleanup(b.close)
        for t in (a,b):t.aprender('alfa influencia beta; beta influencia gama; gama inibe alfa')
        g,h=a.teia_compacta(),b.teia_compacta()
        self.assertLess(h.bytes_dados,g.bytes_dados)
        self.assertEqual(h.bytes_dados,4*4+4*3+1)
        x=g.estado({a.id('alfa'):3})
        self.assertEqual(g.propagar(x,6),h.propagar(x,6))
    def test_ids_esparsos(self):
        t=Teia();self.addCleanup(t.close)
        with t.db:
            t.db.executemany('INSERT INTO conceito VALUES (?,?)',[(15,'a'),(200,'b'),(999,'c')])
            t.db.execute("INSERT INTO fato VALUES(15,'influencia',999,1,1)")
        g=t.teia_compacta()
        self.assertEqual(g.nivel(g.rodada(g.estado({15:3})),999),2)
        with self.assertRaises(ValueError):g.estado({16:1})
    def test_limites(self):
        with self.assertRaises(ValueError):TeiaCompacta(range(1,3),[0,0,1],[2])
    @unittest.skipUnless(os.environ.get('TEIA_NATIVE27'),'motor opcional não compilado')
    def test_paridade_nativo(self):
        rng=random.Random(271)
        from teia260 import TeiaCompacta as C26
        for n in (1,2,5,127,1003):
            off=[0];orig=[];pesos=[]
            for i in range(n):
                for _ in range(rng.randrange(8)):
                    orig.append(rng.randrange(n));pesos.append(rng.choice([-1,1]))
                off.append(len(orig))
            a=C26(range(1,n+1),off,orig,pesos)
            b=TeiaCompacta(range(1,n+1),off,[j|((1<<31) if s<0 else 0) for j,s in zip(orig,pesos)])
            b.habilitar_nativo(os.environ['TEIA_NATIVE27'])
            x=a.estado({i:rng.randrange(4) for i in range(1,n+1)})
            ref=a.propagar(x,5)
            self.assertEqual(b.propagar(x,5),ref)
            for threads in (1,2,4):self.assertEqual(b.propagar(x,5,threads,True),ref)
