import unittest, tempfile
from teia220 import Teia
class Teste(unittest.TestCase):
 def test_observacao(self):
  t=Teia();self.addCleanup(t.close)
  self.assertEqual(t.observar('gato possui pelos; talvez gato possui asas; gato possui patas?', 'A')[0],1)
  t.observar('gato possui pelos','A');self.assertEqual(t.avaliar_alegacao('gato','possui','pelos')['favoraveis'],1)
  t.observar('gato não possui pelos','B');self.assertEqual(t.avaliar_alegacao('gato','possui','pelos')['estado'],'conflito');self.assertIsNone(t.id('gato'))
 def test_escala(self):
  t=Teia();self.addCleanup(t.close);t.carregar_sintetico(100)
  self.assertEqual(t.db.execute('select count(*) from fato').fetchone()[0],200)
  self.assertEqual(t.consultar_ids(t.id('obj99'),'possui',t.id('atributo99')),1)
  with self.assertRaises(ValueError):t.carregar_sintetico(100)
 def test_persistencia(self):
  with tempfile.TemporaryDirectory() as d:
   t=Teia(d+'/base');t.observar('ave possui penas','A');t.close();t=Teia(d+'/base');self.assertEqual(t.avaliar_alegacao('ave','possui','penas')['estado'],'hipótese');t.close()
