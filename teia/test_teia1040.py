import os
from pathlib import Path
import random
import subprocess
import sys
import unittest

from teia1040 import Aprendiz, Gramatica
from test_teia1010 import A, B

PALAVRAS = A + B


def aninhada(r, n):
    return '('.join(r.choice(PALAVRAS) for _ in range(n + 1)) + ')' * n


def perto(r, x):
    i = r.randrange(len(x))
    return r.choice([x[:i] + x[i + 1:], x[:i] + r.choice('()') + x[i:], x + ')'])


def dados(semente=1):
    r = random.Random(semente)
    validos = list(dict.fromkeys(aninhada(r, r.randint(0, 2)) for _ in range(200)))
    pos = set(validos)
    contra = []
    while len(contra) < 60:
        z = perto(r, r.choice(validos))
        if z not in pos and z.count('(') != z.count(')') or z.endswith('('):
            contra.append(z)
    return validos, contra


class GramaticaTest(unittest.TestCase):
    def test_reducao_sempre_termina_e_encurta(self):
        g = Gramatica(*dados())
        for x in ('casa(rio(lua))', 'x' * 50, '((((', ''):
            forma, usadas = g.reduzir(x)
            self.assertLessEqual(len(forma), len(x))

    def test_aprende_recursao_alem_do_treino(self):
        m = Aprendiz(*dados())
        self.assertTrue(m.estrutura)
        self.assertTrue(m.gramatica.convergiu)
        fundo = 'casa(rio(lua(sol(vê(tem(rio))))))'
        self.assertIs(m.responder(fundo), True)
        self.assertIs(m.responder(fundo[:-1]), False)
        self.assertIs(m.responder(fundo + ')'), False)

    def test_contraexemplo_derruba_reducao(self):
        validos, contra = dados()
        sem = Gramatica(validos)
        com = Gramatica(validos, contra)
        aceitos = lambda g: sum(g.reduzir(z)[0] in g.formas for z in contra)
        self.assertEqual(aceitos(com), 0)
        self.assertGreaterEqual(aceitos(sem), aceitos(com))

    def test_sem_padrao_diz_que_nao_sabe(self):
        r = random.Random(3)
        texto = lambda: ''.join(r.choice('abcdefghij,;') for _ in range(r.randint(6, 16)))
        m = Aprendiz([texto() for _ in range(120)], [texto() for _ in range(60)])
        self.assertFalse(m.estrutura)
        self.assertIsNone(m.responder('abc'))

    def test_entradas_invalidas(self):
        with self.assertRaises(ValueError):
            Aprendiz([])
        with self.assertRaises(ValueError):
            Aprendiz(['a', ''])

    def test_igual_com_outra_semente_de_hash(self):
        codigo = ('from test_teia1040 import *\nm = Aprendiz(*dados())\n'
                  'print(sorted(m.regras().items()), m.nota, m.gramatica.convergiu, sorted(m.gramatica.formas))')
        saidas = {subprocess.run([sys.executable, '-B', '-c', codigo], cwd=Path(__file__).parent, check=True,
                                 capture_output=True, text=True,
                                 env={**os.environ, 'PYTHONHASHSEED': s, 'PYTHONUTF8': '1'}).stdout
                  for s in ('0', '1', '77')}
        self.assertEqual(len(saidas), 1)


if __name__ == '__main__':
    unittest.main()
