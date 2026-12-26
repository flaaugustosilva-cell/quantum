import os
import tempfile
import unittest

import teia1230 as T

CONLLU = '\n'.join(['1\t%s\t_\tVERB\t_\t%s\t0\troot\t_\t_' % (p, t) for p, t in (
    [(b + 'ei', 'Mood=Ind|Number=Sing|Person=1|Tense=Past|VerbForm=Fin') for b in ('cant', 'fal', 'and', 'olh', 'par')]
    + [(b + 'ará', 'Mood=Ind|Number=Sing|Person=3|Tense=Fut|VerbForm=Fin') for b in ('cant', 'fal', 'and', 'olh', 'par')])])
FRASES = [('Vi uma luz na rua.', True), ('Ouvi um som na sala.', True), ('Vi um gato na rua.', True),
          ('O gato quer comida.', False), ('Deve ser o gato.', False), ('Deve ser a chuva.', False)]


def aluna():
    m = T.Aluna(T.Gramatica.treinar(CONLLU.split('\n')))
    m.estudar_ideia(FRASES + [('percebi', True), ('concluí', False)])
    m.estudar_pedidos([('O que foi visto?', 'p'), ('Qual é a conclusão?', 'c'), ('Como testar?', 'n')])
    m.estudar_questoes([('Como testar a ideia?', ['Medir duas vezes', 'Mentir'], 0)])
    return m


class TestTeia1230(unittest.TestCase):
    def test_gramatica_acerta_palavra_nova_pelo_final(self):
        g = T.Gramatica.treinar(CONLLU.split('\n'))
        self.assertEqual(g.de('nadei'), 'VIndPast1')
        self.assertEqual(g.de('nadara'), 'VIndFut')
        self.assertEqual(g.de('42'), 'NUM')

    def test_separa_percebido_de_concluido(self):
        m = aluna()
        self.assertGreater(m.percebido('Vi um som na rua.'), 0)
        self.assertLess(m.percebido('Deve ser comida.'), 0)

    def test_pedido_escolhe_o_lado(self):
        m, ops = aluna(), ['Deve ser o gato', 'Vi um gato']
        self.assertEqual(m.responder('O que foi visto?', ops)[0], 1)
        self.assertEqual(m.responder('Qual é a conclusão?', ops)[0], 0)

    def test_classifica_com_rotulos_em_qualquer_ordem(self):
        m = aluna()
        self.assertEqual(m.classificar('Vi uma luz.', ['Percebi', 'Concluí'])[0], 0)
        self.assertEqual(m.classificar('Vi uma luz.', ['Concluí', 'Percebi'])[0], 1)

    def test_trecho_citado(self):
        self.assertEqual(T.citado('A parte "foi o vento"'), 'foi o vento')

    def test_salva_e_abre_igual(self):
        m = aluna()
        with tempfile.TemporaryDirectory() as pasta:
            c = os.path.join(pasta, 'm.gz')
            m.salvar(c)
            n = T.Aluna.abrir(c)
        for f, _ in FRASES:
            self.assertEqual(m.percebido(f), n.percebido(f))

    def test_entrada_vazia_nao_derruba(self):
        self.assertEqual(aluna().responder('', ['', ''])[0], 0)


if __name__ == '__main__':
    unittest.main()
