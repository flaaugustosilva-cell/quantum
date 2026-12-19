import unittest

from teia570 import Teia


class Comunicacao(unittest.TestCase):
    def test_formatos_preservam_incerteza(self):
        t = Teia()
        self.addCleanup(t.close)
        t.aprender('gato possui pelo; cão possui cauda')
        for frase in ('gato carrega pelo', 'cão carrega cauda'):
            t.aprender_conector(frase)
        r = t.ciclo('gato carrega pelo ou gato tem asas?')
        self.assertIn('condicional', t.comunicar(r))
        self.assertIn('\nOU\n', t.comunicar(r, formato='detalhado'))
        estruturado = t.comunicar(r, formato='estruturado')
        self.assertTrue(estruturado['condicional'])
        self.assertEqual(estruturado['grupos'][1][0]['valor'], 0)
