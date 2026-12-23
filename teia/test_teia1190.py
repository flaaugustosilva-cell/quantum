"""Testes da v119: moldes, preenchimento, fluência, escolha e frases montadas."""
import unittest

from teia1190 import Escritor, Fluencia, molde, preencher

TREINO = [(['que', 'tempo', 'faz', x], ['O', 'O', 'O', 'B-date'], 'tempo') for x in ('hoje', 'amanhã', 'sábado')] + \
    [(['vai', 'chover', x], ['O', 'O', 'B-date'], 'tempo') for x in ('hoje', 'amanhã')] + \
    [(['que', 'tempo', 'faz', 'em', x], ['O', 'O', 'O', 'O', 'B-place'], 'tempo') for x in ('lisboa', 'braga')] + \
    [(['toca', 'jazz', 'em', x], ['O', 'B-genre', 'O', 'B-place'], 'musica') for x in ('casa', 'lisboa')] + \
    [(['toca', 'música'], ['O', 'O'], 'musica')] * 3


class TestEscritor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.e = Escritor(TREINO)

    def test_molde_e_preencher(self):
        m, d = molde(['Toca', 'Bossa', 'Nova', 'já'], ['O', 'B-genre', 'I-genre', 'O'])
        self.assertEqual((m, d), (('toca', ('genre',), 'já'), [('genre', 'Bossa Nova')]))
        self.assertEqual(preencher(m, d), 'toca Bossa Nova já')

    def test_dois_detalhes_iguais_em_ordem(self):
        self.assertEqual(preencher((('a',), 'e', ('a',)), [('a', '1'), ('a', '2')]), '1 e 2')

    def test_escreve_com_detalhe_novo(self):
        frase, jeito = self.e.escrever('tempo', [('date', 'domingo')])
        self.assertEqual(jeito, 'molde')
        self.assertIn('domingo', frase.split())

    def test_monta_combinacao_nova(self):
        frase, jeito = self.e.escrever('tempo', [('date', 'domingo'), ('place', 'faro')])
        self.assertEqual(jeito, 'montada')
        self.assertIn('em faro', frase)
        self.assertIn('domingo', frase)

    def test_dois_detalhes_do_mesmo_tipo_nao_se_perdem(self):
        frase, jeito = self.e.escrever('tempo', [('date', 'domingo'), ('date', 'sábado')])
        self.assertEqual(jeito, 'montada')
        self.assertTrue({'domingo', 'sábado'} <= set(frase.split()))

    def test_evita_palavra_particular(self):
        comum = [(['toca', 'música', x], ['O', 'O', 'B-date'], 'musica') for x in 'abcdefghijkl']
        rara = [(['toca', 'música', 'num', 'raio', 'já', 'a'], ['O'] * 5 + ['B-date'], 'musica')] * 5
        e = Escritor(comum + rara)
        self.assertEqual(e.escrever('musica', [('date', 'hoje')])[0], 'toca música hoje')

    def test_nao_sabe_dizer(self):
        self.assertIsNone(self.e.escrever('tempo', [('pessoa', 'ana')]))
        self.assertIsNone(self.e.escrever('nada', []))

    def test_palavra_com_chaves_nao_vira_lacuna(self):
        m, d = molde(['toca', '{genre}'], ['O', 'O'])
        self.assertEqual(preencher(m, d), 'toca {genre}')

    def test_fluencia(self):
        f = Fluencia(['toca a música', 'toca a rádio'])
        self.assertGreater(f('toca a música'), f('música a toca'))
        self.assertLess(f(''), 0)


if __name__ == '__main__':
    unittest.main()
