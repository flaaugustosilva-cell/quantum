import unittest
from teia90 import Teia
class Composicao(unittest.TestCase):
 def setUp(self):
  self.t=Teia();self.addCleanup(self.t.close)
  self.t.aprender('pinguim possui asas;pinguim possui penas;pinguim não possui voo;pinguim é um tipo de ave')
 def test_compor(self):
  s=self.t.descrever('pinguim');self.assertIn('tem asas e penas',s);self.assertIn('não tem voo',s);self.assertIn('é um tipo de ave',s)
 def test_desconhecido(self):self.assertEqual(self.t.descrever('x'),'Conceito desconhecido.')
 def test_limite(self):self.assertIn('Há mais relações.',self.t.descrever('pinguim',1))
 def test_invalido(self):
  with self.assertRaises(ValueError):self.t.descrever('pinguim',0)
 def test_sem_mutacao(self):
  n=self.t.db.total_changes;self.t.descrever('pinguim');self.assertEqual(n,self.t.db.total_changes)
 def test_novo(self):
  self.t.aprender('robô possui sensor;robô possui bateria');self.assertIn('tem bateria e sensor',self.t.responder('descreva robô'))
 def test_revisao(self):
  self.t.corrigir('pinguim possui voo');self.assertNotIn('não tem voo',self.t.descrever('pinguim'))
 def test_sem_relacoes(self):self.assertIn('Não há relações',self.t.descrever('ave'))
