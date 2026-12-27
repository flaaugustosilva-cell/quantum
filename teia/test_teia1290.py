import os
import unittest

import teia1230
import teia1290 as T

AQUI = os.path.dirname(os.path.abspath(__file__))


def ex(grupo, situacao, certa):
    return dict(tipo='t', grupo=grupo, situacao=situacao, frase='A porta abriu.', opcoes=['não', 'sim'], certa=certa)


class V129(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = teia1230.Aluna.abrir(os.path.join(AQUI, 'auditoria123', 'modelo.gz')).gramatica
        cls.v = T.Vetores.abrir(os.path.join(AQUI, 'auditoria129', 'vetores.gz'))

    def test_sem_casos_nao_sabe(self):
        self.assertEqual(T.Aluna(self.g, self.v).responder(ex('a', 'Rui viu a porta.', 1)), (0, 0.0, False))

    def test_aprende_com_a_correcao(self):
        a = T.Aluna(self.g, self.v)
        a.aprender(ex('a', 'Rui viu a porta abrir na frente dele.', 1))
        a.aprender(ex('b', 'Rui ouviu um barulho longe dali.', 0))
        self.assertEqual(a.responder(ex('c', 'Rui viu a porta abrir na frente dele.', 1))[0], 1)
        self.assertEqual(a.responder(ex('c', 'Rui ouviu um barulho longe dali.', 0))[0], 0)

    def test_caderno_igual_a_resolver_de_uma_vez(self):
        c = T.Caderno()
        xs = [{'a': 1.0}, {'a': .5, 'b': 1.0}, {'b': -1.0, 'c': 2.0}]
        for i, (x, y) in enumerate(zip(xs, (1.0, -1.0, 1.0))):
            c.por(x, y, i)
        c.nota({})
        for i, x in enumerate(xs):  # (K + peso) a = y
            self.assertAlmostEqual(c.nota(x) + T.PESO * c.a[i], c.y[i])

    def test_so_diz_que_sabe_com_provas_bastantes(self):
        a = T.Aluna(self.g, self.v)
        es = [ex(str(i), 'Rui viu a porta.', i % 2) for i in range(12)]
        a.conferir_o_que_sabe(es)
        self.assertIsNone(a.corte['t'])


if __name__ == '__main__':
    unittest.main()
