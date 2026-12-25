import unittest,tempfile,itertools
from pathlib import Path
from teia30 import Teia
class Casos(unittest.TestCase):
    def setUp(self):
        self.t=Teia()
        self.addCleanup(self.t.close)
    def test_persistencia(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'teste.db'
            t=Teia(p)
            t.aprender('gato possui pelos')
            t.sinonimo('felino','gato')
            t.close()
            t=Teia(p)
            self.assertIn('Sim.',t.consultar('felino tem pelos?'))
            t.close()
    def test_rollback(self):
        self.t.aprender('x antes de y;y antes de z')
        with self.assertRaises(ValueError):self.t.aprender('z antes de x;novo possui coisa')
        self.assertIsNone(self.t.id('novo'))
        self.assertIn('Dedução',self.t.consultar('x antes de z?'))
    def test_negativa(self):
        self.t.aprender('x não antes de z;x antes de y')
        with self.assertRaises(ValueError):self.t.aprender('y antes de z')
        self.assertIn('Registro',self.t.consultar('x antes de z?'))
    def test_dialogo(self):
        self.t.aprender('pinguim possui asas;pinguim não possui voo')
        self.assertIn('asas',self.t.responder('O que sabemos sobre o pinguim?'))
        self.assertTrue(self.t.responder('Ele voa?').startswith('Não.'))
    def test_sinonimo(self):
        self.t.aprender('gato possui pelos')
        self.t.sinonimo('felino','gato')
        self.assertTrue(self.t.consultar('felino apresenta pelos?').startswith('Sim.'))
        with self.assertRaises(ValueError):self.t.sinonimo('pelos','gato')
    def test_hipotese(self):
        self.t.aprender('a possui x;a possui y;b possui x;b possui y;b possui z;c possui x;c possui y;c possui z')
        self.assertIn('Hipótese por consenso',self.t.consultar('a possui z?'))
        self.t.aprender('a não possui z;d possui x;d possui y')
        self.assertIn('contrários: 1',self.t.consultar('d possui z?'))
        self.assertTrue(self.t.consultar('a possui z?').startswith('Não.'))
    def test_reforco(self):
        for _ in range(5):self.t.aprender('a possui b')
        self.assertEqual(self.t.db.execute('select peso from fato').fetchone()[0],3)
        self.t.esquecer()
        self.assertEqual(self.t.db.execute('select peso from fato').fetchone()[0],2)
    def test_permutacoes(self):
        for p in itertools.permutations(['a antes de b','b antes de c','a antes de d','d antes de c']):
            t=Teia()
            t.aprender(';'.join(p))
            self.assertIn('Dedução',t.consultar('a antes de c?'))
            t.close()
    def test_injecao(self):
        with self.assertRaises(ValueError):self.t.aprender('x possui y; inválido')
        self.assertIsNone(self.t.id('x'))
    def test_escala(self):
        self.t.aprender(';'.join(f'n{i} possui marcador' for i in range(10000)))
        self.assertEqual(self.t.db.execute('select count(*) from conceito').fetchone()[0],10001)
        self.assertIn('Sim.',self.t.consultar('n9999 tem marcador?'))
    def test_conflito(self):
        with self.assertRaises(ValueError):self.t.aprender('a possui b;a não possui b')
        self.assertIsNone(self.t.id('a'))
    def test_lote_textual(self):
        self.t.aprender('ave possui penas. ave possui asas.')
        self.assertTrue(self.t.consultar('ave apresenta asas?').startswith('Sim.'))

    def test_multiplas_hipoteses(self):
        self.t.aprender('a possui x;a possui y;b possui x;b possui y;b possui z;b possui w;c possui x;c possui y;c possui z;c não possui w')
        r=self.t.hipoteses('a')
        self.assertIn('z — hipótese por consenso',r)
        self.assertIn('w — incerta',r)

    def test_dinamica(self):
        self.t.aprender('a influencia b;b influencia a')
        self.assertIn('estável',self.t.simular('a'))

    def test_composicao_inedita(self):
        for j in range(20):
            a,b,c=(f'novo{j}_{k}' for k in range(3))
            self.t.aprender(f'{a} vem antes de {b}. {b} acontece antes de {c}.')
            self.assertIn('Dedução',self.t.consultar(f'Será que {a} vem antes de {c}?'))
if __name__=='__main__':unittest.main()
