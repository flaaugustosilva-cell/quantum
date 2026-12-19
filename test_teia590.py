import unittest

from teia590 import Teia


class Ajuste(unittest.TestCase):
    def test_adocao_rejeicao_e_reversao(self):
        t = Teia()
        self.addCleanup(t.close)
        for p in ('a', 'b'):
            t.aprender('; '.join(
                f'{p}{i} influencia {p}{i+1}' for i in range(3)))
        treino = [(['a0'], ['a1', 'a2', 'a3'])]
        r = t.ajustar_selecao(treino, [(['b0'], ['b1', 'b2'])])
        self.assertFalse(r['aceito'])
        r = t.ajustar_selecao(treino, [(['b0'], ['b1', 'b2', 'b3'])])
        self.assertTrue(r['aceito'])
        self.assertEqual(r['ativa'], 3)
        self.assertIn('b3', {e['destino'] for e in t.selecionar_evidencias(['b0'])['evidencias']})
        self.assertTrue(t.reverter_ajuste())
        self.assertFalse(t.reverter_ajuste())
        self.assertNotIn('b3', {e['destino'] for e in t.selecionar_evidencias(['b0'])['evidencias']})
        with self.assertRaisesRegex(ValueError, 'sobrepõem'):
            t.ajustar_selecao(treino, treino)
