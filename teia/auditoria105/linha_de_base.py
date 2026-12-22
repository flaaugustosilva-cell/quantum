"""Linha de base da v105 nos domínios de desenvolvimento. Em teia/: python -B auditoria105/linha_de_base.py"""
from collections import Counter
from multiprocessing import Pool
from pathlib import Path
from statistics import mean
import sys

AQUI = Path(__file__).resolve().parent
sys.path[0:1] = [str(AQUI), str(AQUI.parent)]
from contas import DESENVOLVIMENTO, Instancia


class Memoria:
    """Só responde se os dois textos estão no treino (qualquer linguagem); senão, não sei."""
    nome = 'memoria'

    def __init__(self, treino):
        self.notacao = {t[l]: t['notacao'] for t in treino for l in t}

    def responder(self, a, b):
        if a in self.notacao and b in self.notacao:
            return self.notacao[a] == self.notacao[b]
        return None


class Superficie:
    """Troca cada átomo conhecido (palavra, símbolo ou nome Python do treino de um elemento só)
    pelo seu símbolo e compara as listas de átomos, sem olhar a estrutura."""
    nome = 'superficie'

    def __init__(self, treino):
        atomos = [t for t in treino if '(' not in t['notacao']]
        self.mapa = sorted(((t[l], t['notacao']) for t in atomos for l in t), key=lambda p: -len(p[0]))

    def atomos(self, x):
        achados, i = Counter(), 0
        while i < len(x):
            for texto, simbolo in self.mapa:
                if x.startswith(texto, i) and (texto[0].isdigit() or not x[i - 1:i].isalnum()) and not x[i + len(texto):i + len(texto) + 1].isalnum():
                    achados[simbolo] += 1
                    i += len(texto)
                    break
            else:
                i += 1
        return achados

    def responder(self, a, b):
        return self.atomos(a) == self.atomos(b)


COMPARADORES = (Memoria, Superficie)


def contar(m, pos, neg):
    r = [(m.responder(*x), True) for x in pos] + [(m.responder(*x), False) for x in neg]
    certo = sum(a is v for a, v in r) / len(r)
    vazio = sum(a is None for a, _ in r) / len(r)
    return [certo, 1 - certo - vazio, vazio]


def medir(caso):
    dominio, operacoes, semente = caso
    inst = Instancia(dominio, operacoes, semente)
    pos, neg = inst.teste()
    return [contar(c(inst.treino), pos, neg) for c in COMPARADORES]


def texto(v):
    return '/'.join(f'{abs(100 * x):.1f}' for x in v)


if __name__ == '__main__':
    print('acerto/erro calado/não sei, em %; 24 instâncias', *(c.nome for c in COMPARADORES), sep=' | ')
    todas = []
    with Pool() as p:
        for dominio, operacoes in DESENVOLVIMENTO:
            r = p.map(medir, [(dominio, operacoes, s) for s in range(24)])
            todas += r
            print(dominio, *(texto([mean(x[k][j] for x in r) for j in range(3)]) for k in range(len(COMPARADORES))), sep=' | ')
    print('média', *(texto([mean(x[k][j] for x in todas) for j in range(3)]) for k in range(len(COMPARADORES))), sep=' | ')
