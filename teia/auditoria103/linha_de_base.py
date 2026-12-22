"""Linha de base da v103 nas 24 famílias de desenvolvimento (v101, v102 e seis novas), com 30 e 120 textos.

Em teia/: python -B auditoria103/linha_de_base.py > auditoria103/linha-de-base.txt
"""
from multiprocessing import Pool
from pathlib import Path
from statistics import mean
import sys

AQUI = Path(__file__).resolve().parent
sys.path[0:1] = [str(AQUI), str(AQUI.parent), str(AQUI.parent / 'auditoria101'), str(AQUI.parent / 'auditoria102')]
from comparadores import Caracteres
from gerador import DESENVOLVIMENTO, RETIDAS as R101
from retidas import RETIDAS as R102
from teia1020 import Aprendiz
from desenvolvimento import NOVAS

FAMILIAS = DESENVOLVIMENTO + R101 + R102 + NOVAS


class NGrama:
    def __init__(self, treino):
        self.m = Caracteres(treino)

    def responder(self, x):
        return self.m.aceita(x) if self.m.estrutura else None


def contar(m, pos, neg):
    r = [(m.responder(x), True) for x in pos] + [(m.responder(x), False) for x in neg]
    certo = sum(a is v for a, v in r) / len(r)
    vazio = sum(a is None for a, _ in r) / len(r)
    return [certo, 1 - certo - vazio, vazio]


def medir(caso):
    familia, semente, n = caso
    inst = familia(semente, n)
    pos, neg = inst.teste()
    return [contar(c(inst.treino), pos, neg) for c in (Aprendiz, NGrama)]


def texto(v):
    return '/'.join(f'{abs(100 * x):.1f}' for x in v)


if __name__ == '__main__':
    print('acerto/erro silencioso/não sei, em %; 24 instâncias por família')
    with Pool() as p:
        for n in (30, 120):
            print(f'\n{n} textos de treino | v102 | ngrama_caracteres')
            todas = []
            for f in FAMILIAS:
                r = p.map(medir, [(f, s, n) for s in range(24)])
                todas.append([[mean(x[k][j] for x in r) for j in range(3)] for k in range(2)])
                print(f.__name__, *map(texto, todas[-1]), sep=' | ')
            print('média', *(texto([mean(t[k][j] for t in todas) for j in range(3)]) for k in range(2)), sep=' | ')
