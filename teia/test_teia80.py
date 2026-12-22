import unittest,tempfile,os,itertools
from teia80 import Teia
class Aprender(unittest.TestCase):
    def setUp(self):
        self.t=Teia();self.addCleanup(self.t.close)
        self.t.aprender('a possui x;a não possui y;b possui z')
    def ensinar(self,e='além disso',fn=min):
        for a,b in [(1,1),(1,-1)]:self.t.observar_logico(e,a,b,fn(a,b))
    def test_insuficiente(self):self.assertIsNone(self.t.observar_logico('mais',1,1,1))
    def test_conj(self):
        self.ensinar();self.assertEqual(self.t.compor_aprendido('a possui x [além disso] b possui z')[0],1)
    def test_disj(self):
        self.ensinar('alternativamente',max);self.assertEqual(self.t.compor_aprendido('a possui y [alternativamente] b possui z')[0],1)
    def test_conflito(self):
        self.ensinar();self.assertIsNone(self.t.observar_logico('além disso',1,-1,1))
    def test_ambiguo(self):
        for a in (-1,1):self.t.observar_logico('mais',a,a,a)
        self.assertIsNone(self.t.significado_logico('mais'))
    def test_desconhecido(self):
        with self.assertRaises(ValueError):self.t.compor_aprendido('a possui x [novo] b possui z')
    def test_tabela(self):
        for e,fn in [('junto',min),('alternativa',max)]:
            self.ensinar(e,fn)
            for a,b in itertools.product((-1,0,1),repeat=2):
                q={-1:'a possui y',0:'a possui z',1:'a possui x'}
                self.assertEqual(self.t.compor_aprendido(f'{q[a]} [{e}] {q[b]}')[0],fn(a,b))
    def test_persistencia(self):
        with tempfile.TemporaryDirectory() as d:
            p=os.path.join(d,'t.db');t=Teia(p);t.observar_logico('mais',1,1,1);t.observar_logico('mais',1,-1,-1);t.close();t=Teia(p)
            try:self.assertEqual(t.significado_logico('mais'),'e também')
            finally:t.close()
    def test_invalido(self):
        for e in ('e também','x[',''):
            with self.assertRaises(ValueError):self.t.observar_logico(e,1,1,1)
    def test_sem_mutacao(self):
        self.ensinar();n=self.t.db.total_changes;self.t.compor_aprendido('a possui x [além disso] b possui z');self.assertEqual(n,self.t.db.total_changes)
    def test_aninhada(self):
        self.ensinar();self.assertEqual(self.t.compor_aprendido('negação de (a possui y [além disso] b possui z)')[0],1)
    def test_resposta(self):
        self.ensinar();self.assertTrue(self.t.responder('avaliar a possui x [além disso] b possui z?').startswith('Confirmado'))
