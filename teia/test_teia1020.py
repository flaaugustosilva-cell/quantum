import os
from pathlib import Path
import random
import subprocess
import sys
import unittest

from teia1010 import Aprendiz as V101
from teia1020 import Aprendiz
from test_teia1010 import A, B, C, LIVRES, MOLDE

OPCIONAL = [a + b + c for a in A for b in ('', 'XY', 'WZ') for c in ('41', '52', '63')]
ESPELHO = [f'{w}:{w[::-1]}' for w in LIVRES + ('mdeno', 'sapi', 'tuqel', 'virga', 'zebu', 'ocra', 'pyxe', 'luthi')]
ANINHADA = [p for a in A for b in B for c in C[:2] for p in (a, f'{a}({b})', f'{a}({b}({c}))')]


class RespostaTest(unittest.TestCase):
    def test_continua_seguro_onde_a_gramatica_basta(self):
        m = Aprendiz(MOLDE)
        self.assertTrue(all(m.responder(f'{a} {b}-{c}') is True for a in A for b in B for c in C))
        self.assertIs(m.responder('vê casa-pão'), False)

    def test_lista_mais_longa_que_o_treino_e_aceita(self):
        r = random.Random(4)
        treino = [','.join(r.choice(A + B) for _ in range(r.randint(1, 4))) for _ in range(120)]
        self.assertIs(Aprendiz(treino).responder(','.join(A + B)), True)

    def test_repeticao_nunca_vista_gera_duvida_em_vez_de_aceite(self):
        x = 'casaXYWZ41'
        self.assertTrue(V101(OPCIONAL).aceita(x))
        m = Aprendiz(OPCIONAL)
        self.assertEqual(m.explicar(x), (None, 'repetição não demonstrada'))
        self.assertIs(m.responder('casaXY41'), True)

    def test_dependencia_que_nao_sabe_expressar_gera_duvida(self):
        self.assertTrue(V101(ESPELHO).aceita('fita:fita'))
        m = Aprendiz(ESPELHO)
        self.assertEqual(m.explicar('fita:atif'), (None, 'dependência sem explicação'))
        self.assertEqual(m.explicar('fita:atix'), (False, 'propriedade violada'))

    def test_trechos_independentes_nao_geram_duvida(self):
        textos = [f'{a}:{b}' for a, b in zip(LIVRES, LIVRES[5:] + LIVRES[:5])]
        m = Aprendiz(textos)
        self.assertEqual(m.dependencias, [])
        self.assertIs(m.responder('fita:bolo'), True)

    def test_profundidade_maior_que_a_do_treino(self):
        m = Aprendiz(ANINHADA)
        self.assertEqual(m.explicar('casa(vê(pão(rio)))'), (None, 'contagem além do treino'))
        self.assertIs(m.responder('casa(vê(pão(rio))'), False)

    def test_reversivel_e_igual_com_outra_semente_de_hash(self):
        for textos in (MOLDE, ESPELHO, ANINHADA):
            m = Aprendiz(textos)
            for b in [x.encode() for x in textos] + [b'\xff\xc3', bytes(range(256))]:
                self.assertEqual(m.decodificar(m.codificar(b)), b)
        codigo = ('from test_teia1020 import *\nfor t in (MOLDE, OPCIONAL, ESPELHO, ANINHADA):\n    m = Aprendiz(t)\n'
                  '    print(m.relacoes(), m.dependencias, m.contagens, m.ciclo, sorted(map(sorted, m.voltas.values())))')
        saidas = {subprocess.run([sys.executable, '-B', '-c', codigo], cwd=Path(__file__).parent, check=True,
                                 capture_output=True, text=True,
                                 env={**os.environ, 'PYTHONHASHSEED': s, 'PYTHONUTF8': '1'}).stdout
                  for s in ('0', '1', '77')}
        self.assertEqual(len(saidas), 1)


if __name__ == '__main__':
    unittest.main()
