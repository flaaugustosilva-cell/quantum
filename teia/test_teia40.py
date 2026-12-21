import unittest,tempfile
from pathlib import Path
from random import Random
from teia40 import Teia
from quantum_teia_v20 import bloco
class Casos(unittest.TestCase):
    def setUp(self):
        self.t=Teia();self.addCleanup(self.t.close)
    def test_texto(self):
        self.t.aprender('O pinguim possui asas e penas. Ele não possui voo.',origem='texto A')
        self.assertIn('Fonte: texto A',self.t.consultar('O pinguim tem asas e penas?'))
        self.assertTrue(self.t.consultar('Ele voa?').startswith('Não.'))
    def test_lote(self):
        self.t.aprender('a possui x;b possui y')
        antes=self.t.db.total_changes
        self.assertEqual(self.t.perguntas('a tem x?;b tem y?').count('Sim.'),2)
        self.assertEqual(antes,self.t.db.total_changes)
    def test_sentidos(self):
        self.t.sentidos('banco',['instituição','assento'])
        with self.assertRaises(ValueError):self.t.consultar('banco possui x?')
        self.t.aprender('assento possui pernas')
        self.assertTrue(self.t.consultar('assento tem pernas?').startswith('Sim.'))
    def test_revisao(self):
        self.t.aprender('a antes de b;b antes de c')
        self.assertIn('Dedução',self.t.consultar('a antes de c?'))
        self.t.corrigir('b não antes de c')
        self.assertIn('Ainda não sei',self.t.consultar('a antes de c?'))
        self.assertEqual(self.t.db.execute('select count(*) from revisao').fetchone()[0],1)
    def test_revisao_recusada(self):
        self.t.aprender('a antes de b;b antes de c;c não antes de a')
        with self.assertRaises(ValueError):self.t.corrigir('c antes de a')
        self.assertEqual(self.t.db.execute('select count(*) from revisao').fetchone()[0],0)
    def test_rollback(self):
        with self.assertRaises(ValueError):self.t.aprender('a possui x;a não possui x')
        self.assertIsNone(self.t.id('x'))
    def test_persistencia(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'b.db'
            t=Teia(p);t.aprender('a possui x',origem='origem');t.close()
            t=Teia(p);self.assertIn('origem',t.consultar('a tem x?'));t.close()
    def test_motor(self):
        rng=Random(91)
        for _ in range(100):
            n=8;pos=[0]*n;neg=[0]*n
            t=Teia()
            for i in range(n):
                t.id('n'+str(i),True)
            t.db.commit()
            fatos=[]
            # garantia de que todos os nós são alcançáveis
            for i in range(n):
                for j in range(n):
                    for tipo,masc in [('influencia',pos),('inibe',neg)]:
                        if rng.random()<.2 or (tipo=='influencia' and j==(i+1)%n):
                            fatos.append(f'n{i} {tipo} n{j}');masc[j]|=1<<i
            t.aprender(';'.join(fatos))
            estado=bytes([2]+[0]*(n-1));vistos={estado:0}
            for k in range(1,65):
                estado=bloco((0,list(zip(pos,neg)),estado))
                if estado in vistos:
                    p=k-vistos[estado];tipo='estável' if p==1 else 'oscilação';break
                vistos[estado]=k
            else:p=None;tipo='limite'
            obt=t.simular('n0')
            self.assertEqual(obt[:2],(tipo,p))
            self.assertEqual(bytes(obt[2].get(t.id('n'+str(i)),0) for i in range(n)),estado)
            t.close()
    def test_motor_amplo(self):
        self.t.aprender(';'.join(f'n{i} influencia n{i+1}' for i in range(1024)))
        self.assertEqual(self.t.simular('n0')[3],1025)
    def test_compostas(self):
        self.t.aprender('a possui x, y e z')
        self.assertEqual(self.t.consultar('a possui x e z?').count('Sim.'),2)
if __name__=='__main__':unittest.main()
