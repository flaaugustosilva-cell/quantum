import unittest

from teia610 import Teia


class ContextoExato(unittest.TestCase):
    def setUp(self):
        self.t = Teia()
        self.addCleanup(self.t.close)
        self.t.aprender('alfa influencia beta; beta influencia gama; gama influencia delta; '
                       'outro inibe gama; outro possui chave')

    def test_paridade_e_reinicio(self):
        for texto in ('alfa possui chave?', 'outro possui chave?', 'alfa possui chave?'):
            d = self.t.ciclo(texto)
            e = self.t.pesquisar_contexto(texto)
            self.assertEqual(e['semantica'], d['semantica'])
            self.assertEqual(e['contexto'], d['contexto'])
        self.t.limpar_contexto()
        self.assertIsNone(self.t._marca61)

    def test_abstencao_e_invalidacao(self):
        self.t.pesquisar_contexto('alfa possui chave?')
        anteriores = self.t._estado61.copy()
        r = self.t.pesquisar_contexto('alfa possui chave?', max_arestas=1)
        self.assertTrue(r['truncado'])
        self.assertEqual(r['contexto'], [])
        self.assertEqual(self.t._estado61, anteriores)
        self.assertTrue(self.t.pesquisar_contexto('alfa possui chave?')['sessao_interrompida'])
        self.assertFalse(self.t.pesquisar_contexto('alfa possui chave?', persistir=False)['truncado'])
        self.t.aprender('chave possui aro')
        pergunta = 'outro possui chave?'
        self.assertEqual(self.t.ciclo(pergunta)['contexto'],
                         self.t.pesquisar_contexto(pergunta)['contexto'])
