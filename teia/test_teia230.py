import unittest,tempfile
from teia230 import Teia
class Teste23(unittest.TestCase):
 def setUp(self):
  self.t=Teia();self.addCleanup(self.t.close)
  for a in ('alfa','beta','gama'):
   self.t.observar(f'{a} possui penas; {a} possui asas','fonte')
  self.t.observar('delta possui penas','fonte')
 def test_generaliza(self):
  self.assertEqual(self.t.induzir('delta'),[{'atributo':'asas','sinal':1,'regras':[('penas',3)]}]);self.assertIsNone(self.t.id('delta'))
 def test_excecao(self):
  self.t.observar('epsilon possui penas; epsilon não possui asas','fonte');self.assertEqual(self.t.induzir('delta'),[])
 def test_conflito(self):
  self.t.observar('alfa não possui asas','outra');self.assertEqual(self.t.induzir('delta'),[])
 def test_duplicata(self):
  self.t.observar('alfa possui asas','outra');self.assertEqual(self.t.induzir('delta')[0]['regras'],[('penas',3)])
 def test_alvo_conflitante(self):
  self.t.observar('delta possui asas','a');self.t.observar('delta não possui asas','b');self.assertEqual(self.t.induzir('delta'),[])
 def test_natural(self):
  n,r=self.t.observar_natural('O sabiá é uma ave. O sabiá tem penas. Toda ave voa. O sabiá tem asas ou patas.','texto');self.assertEqual(n,2);self.assertEqual(len(r),2)
 def test_negativa(self):
  for a in ('x','y','z'):self.t.observar(f'{a} possui pelo; {a} não possui escama','f')
  self.t.observar('w possui pelo','f');self.assertEqual(self.t.induzir('w')[0]['sinal'],-1)
 def test_sem_evidencia(self):self.assertEqual(self.t.induzir('desconhecido'),[])
