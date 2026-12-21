import unittest

from teia540 import Teia


class Causal(unittest.TestCase):
    def test_intervencao_em_mediador(self):
        t = Teia()
        self.addCleanup(t.close)
        regras = {'piso': [{'chuva': True}], 'queda': [{'piso': True, 'calçado': False}]}
        obs = {'chuva': True, 'calçado': False, 'queda': True}
        r = t.contrafactual(regras, obs, {'piso': False})
        self.assertTrue(r['alternativo']['chuva'])
        self.assertEqual(r['mudancas'], {'piso': False, 'queda': False})
        with self.assertRaisesRegex(ValueError, 'contradizem'):
            t.contrafactual(regras, {**obs, 'queda': False}, {})
        with self.assertRaisesRegex(ValueError, 'ciclo'):
            t.contrafactual({'a': [{'b': True}], 'b': [{'a': True}]}, {}, {})
