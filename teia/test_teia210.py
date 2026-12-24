import unittest
from teia210 import Teia
class Teste(unittest.TestCase):
 def test_estados(self):
  t=Teia();self.addCleanup(t.close)
  t.aprender('gato possui pelos; gato não possui asas; ave possui penas; a antes de b; b antes de c')
  i=t.id
  for a,r,b,s,v in [('gato','possui','pelos',1,1),('gato','possui','asas',1,-1),('gato','possui','penas',1,0),('gato','possui','asas',-1,1),('a','antes de','c',1,1),('c','antes de','a',1,-1),('a','antes de','a',1,-1)]:
   self.assertEqual(t.consultar_ids(i(a),r,i(b),s),v)
 def test_revisao(self):
  t=Teia();self.addCleanup(t.close);t.aprender('gato possui pelos')
  self.assertEqual(t.consultar_ids(t.id('gato'),'possui',t.id('pelos')),1)
  with t.db:t.db.execute('UPDATE fato SET sinal=-1')
  self.assertEqual(t.consultar_ids(t.id('gato'),'possui',t.id('pelos')),-1)
