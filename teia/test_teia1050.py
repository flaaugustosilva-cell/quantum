import random
import unittest
from fractions import Fraction

from teia1050 import Aprendiz, Calculadora, Tradutor

ATOMOS = {'xis': ('x', 'x'), 'ipsilon': ('y', 'y'), 'zeta': ('z', 'zz'), 'dois': ('2', '2'), 'cinco': ('5', '5'),
          'sete': ('7', '7')}
OPS = {'soma': ('a soma de {} e {}', '({}+{})', '({} + {})'),
       'razao': ('a razão entre {} e {}', '({}/{})', '({} / {})'),
       'metade': ('a metade de {}', '({}/2)', '({} / 2)')}


def escrever(e):
    if isinstance(e, str):
        p = e
        n, py = ATOMOS[e]
        return {'palavras': p, 'notacao': n, 'python': py}
    op, *filhos = e
    f = [escrever(x) for x in filhos]
    return {l: OPS[op][k].format(*(x[l] for x in f)) for k, l in enumerate(('palavras', 'notacao', 'python'))}


def arvore(r, d):
    if d == 0:
        return r.choice(sorted(ATOMOS))
    op = r.choice(sorted(OPS))
    n = 1 if op == 'metade' else 2
    return (op, *[arvore(r, r.randint(0, d - 1)) for _ in range(n)])


def treino(semente=3, n=80):
    r = random.Random(semente)
    vistos = {escrever(a)['palavras']: escrever(a) for a in ATOMOS}
    while len(vistos) < n:
        t = escrever(arvore(r, r.randint(1, 2)))
        vistos.setdefault(t['palavras'], t)
    return list(vistos.values())


class TesteCalculadora(unittest.TestCase):
    def test_conta(self):
        c = Calculadora(['x', 'λ₁'])
        self.assertEqual(c.valor('((x+2)·λ₁²)', {'x': Fraction(1), 'λ₁': Fraction(3)}), 27)
        self.assertIsNone(c.valor('(x+', {'x': Fraction(1), 'λ₁': Fraction(1)}))
        self.assertEqual(c.valor('(7²)', {'x': 1, 'λ₁': 1}), 49)
        self.assertIsNone(c.valor('(w+2)', {'x': Fraction(1), 'λ₁': Fraction(1)}))


class TesteTradutor(unittest.TestCase):
    def test_moldes_vem_do_treino(self):
        t = Tradutor([(x['palavras'], x['notacao']) for x in treino()])
        self.assertIn(('a metade de #1', '(#1/2)'), t.moldes)
        self.assertIn(('a soma de #1 e #2', '(#1+#2)'), t.moldes)

    def test_sem_treino_alinhado_nao_ha_molde_geral(self):
        pares = [(x['palavras'], x['notacao']) for x in treino()]
        alvos = [a for _, a in pares]
        random.Random(1).shuffle(alvos)
        t = Tradutor([(p, a) if p in ATOMOS else (p, b) for (p, a), b in zip(pares, alvos)])
        self.assertNotIn(('a soma de #1 e #2', '(#1+#2)'), t.moldes)


class TesteAprendiz(unittest.TestCase):
    def setUp(self):
        self.m = Aprendiz(treino())

    def test_par_do_plano_mestre(self):
        self.assertTrue(self.m.responder('a metade de xis', '(x / 2)'))
        self.assertFalse(self.m.responder('a metade de xis', '(2/x)'))

    def test_conta_mais_funda_que_o_treino(self):
        r = random.Random(9)
        for _ in range(20):
            e = arvore(r, 4)
            t = escrever(e)
            self.assertTrue(self.m.responder(t['palavras'], t['python']))
            self.assertTrue(self.m.responder(t['python'], t['notacao']))

    def test_contas_diferentes(self):
        self.assertFalse(self.m.responder('a razão entre xis e zeta', '(z / x)'))
        self.assertTrue(self.m.responder('a soma de xis e zeta', '(zz + x)'))

    def test_nao_sei(self):
        self.assertIsNone(self.m.responder('o produto de xis e zeta', '(x·z)'))
        self.assertIsNone(self.m.responder('a soma de xis e ômega', '(x+z)'))

    def test_deterministico_e_leve(self):
        self.assertEqual(Aprendiz(treino()).tradutores['palavras'].moldes, self.m.tradutores['palavras'].moldes)
        self.assertLess(self.m.bytes_modelo(), 65536)


if __name__ == '__main__':
    unittest.main()
