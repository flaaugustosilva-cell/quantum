import unittest, os
from teia290 import Teia
class Teste29(unittest.TestCase):
    def setUp(self):
        self.t=Teia();self.addCleanup(self.t.close)
        for f in ('chuva influencia rio','rio influencia lago','chuva possui água'):
            self.t.conversar(':ensinar '+f)
    def test_contexto(self):
        m=self.t.contexto_relacional('chuva possui água?',rodadas=1)
        self.assertEqual(m['valor'],1)
        self.assertIn('rio',[c['conceito'] for c in m['contexto_associativo']])
    def test_nao_inferir_fato(self):
        m=self.t.contexto_relacional('chuva possui lago?',rodadas=1)
        self.assertEqual(m['valor'],0)
        self.assertEqual(self.t.db.execute('select count(*) from fato').fetchone()[0],3)
    def test_nativo(self):
        lib=os.environ.get('TEIA29_LIB')
        if not lib:self.skipTest('biblioteca não configurada')
        q='chuva possui água?'
        self.assertEqual(self.t.contexto_relacional(q),self.t.contexto_relacional(q,biblioteca=lib,trabalhadores=4))
    def test_limites(self):
        with self.assertRaises(ValueError):self.t.contexto_relacional('chuva possui água?',rodadas=0)
