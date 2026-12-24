import unittest

from teia530 import Teia


class Conceitos(unittest.TestCase):
    def test_assinatura_e_conflito(self):
        t = Teia()
        self.addCleanup(t.close)
        t.aprender_documento('gato tem pelo e patas. cão tem pelo e patas.', 'a')
        t.aprender_documento('ave tem pelo e patas. ave não tem pelo.', 'b')
        r = t.formar_conceitos()
        self.assertEqual(r['conceitos'], [
            {'atributos': ('patas', 'pelo'), 'suporte': 2, 'exemplos': ['cão', 'gato']}])
        self.assertTrue(t.formar_conceitos(max_alegacoes=2)['truncado'])
