import unittest

from teia520 import Teia


class Inducao(unittest.TestCase):
    def test_fontes_e_conflitos(self):
        t = Teia()
        self.addCleanup(t.close)
        t.aprender_documento('gato tem pelo. cão tem cauda.', 'referência')
        texto = 'gato carrega pelo. cão carrega cauda. gato carrega pelo.'
        r = t.induzir_conectores(texto, 'observação')
        self.assertEqual(r['propostas']['carrega']['relacao'], 'possui')
        self.assertEqual(t.induzir_conectores(texto, 'referência')['propostas'], {})
        t.aprender_documento('gato não tem pelo.', 'correção')
        self.assertEqual(t.induzir_conectores(texto, 'observação')['propostas'], {})
        self.assertEqual(t.db.execute('SELECT count(*) FROM fato').fetchone()[0], 0)
