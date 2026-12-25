import unittest,tempfile, pathlib
from teia200 import *
class Evolucao(unittest.TestCase):
 def setUp(self):
  self.t=Teia();self.addCleanup(self.t.close)
  self.t.aprender('gato possui pelos;gato possui patas;lobo possui pelos;lobo possui patas;gato é um tipo de mamífero;mamífero é um tipo de animal',origem='ensaio')
 def test11(self):self.assertEqual(self.t.carregar((f'x{i} possui y' for i in range(201))),201)
 def test12(self):
  self.t.observar_flexao('gatos','gato');self.t.observar_flexao('patos','pato');self.assertIn('hipotética',self.t.consultar_flexao('lobos possui pelos'))
 def test12_unknown(self):self.assertIn('Indeterminado',self.t.consultar_flexao('dragão possui pelos'))
 def test13(self):self.assertEqual(self.t.similaridade('gato','lobo'),1)
 def test13_empty(self):self.assertIsNone(self.t.similaridade('x','y'))
 def test14(self):self.assertEqual(dict(self.t.descobrir_grupos()),{'pelos':2,'patas':2})
 def test15(self):self.assertEqual(self.t.comparar_interpretacoes(['gato possui pelos','gato não possui pelos','gato possui asas']),[('gato possui pelos',1),('gato não possui pelos',-1),('gato possui asas',0)])
 def test16(self):self.assertEqual(self.t.explicar('gato possui pelos')['fontes'],['ensaio'])
 def test16_ded(self):self.assertEqual(self.t.explicar('gato é um tipo de animal')['trilha'],['gato','mamífero','animal'])
 def test17(self):self.assertIn('patas, pelos',self.t.comparar_conceitos('gato','lobo'))
 def test18(self):
  with tempfile.TemporaryDirectory() as d:
   p=self.t.backup(pathlib.Path(d)/'b.db');t=Teia(str(p));self.assertEqual(t.atomica('gato possui pelos'),1);t.close()
   with self.assertRaises(FileExistsError):self.t.backup(p)
 def test19(self):
  f=['gato possui pelos','gato não possui pelos','gato possui asas']*4
  self.assertEqual(self.t.lote_paralelo(f),[self.t.atomica(x) for x in f])
 def test20(self):self.assertIn('compartilham',self.t.responder('comparar gato com lobo'))
 def test20_explicar(self):self.assertIn('ensaio',self.t.responder('explicar gato possui pelos'))
