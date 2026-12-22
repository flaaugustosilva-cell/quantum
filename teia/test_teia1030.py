import os
from pathlib import Path
import random
import subprocess
import sys
import unittest

from teia1020 import Aprendiz as V102
from teia1030 import Aprendiz
from test_teia1010 import A, B, C, LIVRES, MOLDE

ESPELHO = [f'{w}:{w[::-1]}' for w in LIVRES]
PALAVRAS = ('kqz', 'bafo', 'trem', 'xilo', 'gude', 'pomar', 'jeca', 'nuvi')


def aninhada(r, n):
    return '('.join(r.choice(A) for _ in range(n + 1)) + ')' * n


class V103Test(unittest.TestCase):
    def test_trecho_invertido_vira_acerto(self):
        self.assertIsNone(V102(ESPELHO).responder('fita:atif'))
        m = Aprendiz(ESPELHO)
        self.assertEqual(m.hipotese.moldura.derivada, {1: (0, 'inverso')})
        self.assertIs(m.responder('fita:atif'), True)
        self.assertIs(m.responder('fita:fita'), False)

    def test_trecho_dobrado(self):
        m = Aprendiz([f'{w}/{w}{w}' for w in LIVRES])
        self.assertIs(m.responder('𐌰𐌱𐌲/𐌰𐌱𐌲𐌰𐌱𐌲'), True)
        self.assertIs(m.responder('𐌰𐌱𐌲/𐌰𐌱𐌲'), False)

    def test_texto_que_se_le_de_tras_para_frente(self):
        m = Aprendiz([w + w[::-1] for w in LIVRES + PALAVRAS])
        self.assertTrue(m.so_propriedade)
        self.assertIs(m.responder('xyzzyx'), True)
        self.assertIs(m.responder('xyzxyz'), False)
        self.assertIs(m.responder('xyzyx'), False)

    def test_proibicao_de_repetir_parte(self):
        r = random.Random(5)
        itens = list(A + B + C)
        m = Aprendiz([','.join(r.sample(itens, 3)) for _ in range(120)])
        self.assertEqual(m.distintos, [','])
        self.assertIs(m.responder('casa,rio,lua'), True)
        self.assertIs(m.responder('casa,rio,casa'), False)

    def test_encaixe_passa_da_profundidade_do_treino(self):
        r = random.Random(6)
        treino = [aninhada(r, r.randint(0, 2)) for _ in range(120)]
        self.assertIsNone(V102(treino).responder('casa(rio(lua(sol(rio))))'))
        m = Aprendiz(treino)
        self.assertIs(m.responder('casa(rio(lua(sol(rio))))'), True)
        self.assertIs(m.responder('casa(rio(lua(sol(rio)))'), False)
        self.assertIs(m.responder('casa(rio(lua(sol(rio)))))'), False)

    def test_sem_padrao_continua_sem_estrutura(self):
        r = random.Random(3)
        textos = [''.join(r.choice('abcdefghij,;') for _ in range(r.randint(6, 16))) for _ in range(120)]
        self.assertFalse(Aprendiz(textos).estrutura)

    def test_moldura_comum_igual_a_da_v101(self):
        m = Aprendiz(MOLDE)
        self.assertTrue(all(m.responder(f'{a} {b}-{c}') is True for a in A for b in B for c in C))
        self.assertIs(m.responder('vê casa-pão'), False)

    def test_reversivel_e_igual_com_outra_semente_de_hash(self):
        for textos in (MOLDE, ESPELHO):
            m = Aprendiz(textos)
            for b in [x.encode() for x in textos] + [b'\xff\xc3', bytes(range(256))]:
                self.assertEqual(m.decodificar(m.codificar(b)), b)
        codigo = ('import random\nfrom test_teia1030 import *\nr = random.Random(6)\n'
                  't = [aninhada(r, r.randint(0, 2)) for _ in range(120)]\n'
                  'for x in (t, ESPELHO, MOLDE):\n    m = Aprendiz(x)\n'
                  '    print(sorted(m.moldes), m.distintos, m.propriedades, m.relacoes(), m.dependencias)')
        saidas = {subprocess.run([sys.executable, '-B', '-c', codigo], cwd=Path(__file__).parent, check=True,
                                 capture_output=True, text=True,
                                 env={**os.environ, 'PYTHONHASHSEED': s, 'PYTHONUTF8': '1'}).stdout
                  for s in ('0', '1', '77')}
        self.assertEqual(len(saidas), 1)


if __name__ == '__main__':
    unittest.main()
