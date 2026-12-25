"""Linha de base da v104 nas seis gramáticas de desenvolvimento. Em teia/: python -B auditoria104/linha_de_base.py"""
from multiprocessing import Pool
from pathlib import Path
from statistics import mean
import sys

AQUI = Path(__file__).resolve().parent
sys.path[0:1] = [str(AQUI), str(AQUI.parent), str(AQUI.parent / 'auditoria101')]
from comparadores import Caracteres
from gramaticas import DESENVOLVIMENTO, Instancia
from teia1030 import Aprendiz as V103


class NGrama:
    nome = 'ngrama_caracteres'

    def __init__(self, treino, contra):
        self.m = Caracteres(treino)

    def responder(self, x):
        return self.m.aceita(x) if self.m.estrutura else None


class SoPositivos:
    nome = 'v103'

    def __init__(self, treino, contra):
        self.m = V103(treino)

    def responder(self, x):
        return self.m.responder(x)


COMPARADORES = (SoPositivos, NGrama)


def contar(m, pos, neg):
    r = [(m.responder(x), True) for x in pos] + [(m.responder(x), False) for x in neg]
    certo = sum(a is v for a, v in r) / len(r)
    vazio = sum(a is None for a, _ in r) / len(r)
    return [certo, 1 - certo - vazio, vazio]


def medir(caso):
    nome, semente = caso
    inst = Instancia(nome, semente)
    pos, neg = inst.teste()
    return [contar(c(inst.treino, inst.contra), pos, neg) for c in COMPARADORES]


def texto(v):
    return '/'.join(f'{abs(100 * x):.1f}' for x in v)


if __name__ == '__main__':
    print('acerto/erro calado/não sei, em %; 24 instâncias', *(c.nome for c in COMPARADORES), sep=' | ')
    todas = []
    with Pool() as p:
        for nome in DESENVOLVIMENTO:
            r = p.map(medir, [(nome, s) for s in range(24)])
            todas.append([[mean(x[k][j] for x in r) for j in range(3)] for k in range(len(COMPARADORES))])
            print(nome, *map(texto, todas[-1]), sep=' | ')
    print('média', *(texto([mean(t[k][j] for t in todas) for j in range(3)]) for k in range(len(COMPARADORES))),
          sep=' | ')
