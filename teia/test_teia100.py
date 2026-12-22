import unittest
from teia100 import Teia
class Flexao(unittest.TestCase):
 def setUp(self):
  self.t=Teia();self.addCleanup(self.t.close)
  self.t.observar_flexao('gatos','gato');self.t.observar_flexao('patos','pato')
 def test_novo(self):self.assertEqual(self.t.sugerir_base('lobos'),'lobo')
 def test_novo2(self):self.assertEqual(self.t.sugerir_base('ursos'),'urso')
 def test_direto(self):self.assertEqual(self.t.sugerir_base('gatos'),'gato')
 def test_abstencao(self):self.assertIsNone(self.t.sugerir_base('cão'))
 def test_contradicao(self):
  with self.assertRaises(ValueError):self.t.observar_flexao('gatos','gata')
 def test_sem_mutacao(self):
  n=self.t.db.total_changes;self.t.sugerir_base('lobos');self.assertEqual(n,self.t.db.total_changes)
 def test_resposta(self):self.assertIn('lobo',self.t.responder('sugira base de lobos'))
 def test_ambiguidade(self):
  self.t.observar_flexao('meninos','menina');self.t.observar_flexao('garotos','garota');self.assertIsNone(self.t.sugerir_base('lobos'))
