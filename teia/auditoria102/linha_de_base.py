"""Linha de base da v102, só com as dez famílias conhecidas. Em teia/: python -B auditoria102/linha_de_base.py"""
from multiprocessing import Pool
from statistics import mean

from comum import SIMPLES, V101, contar
from gerador import DESENVOLVIMENTO, RETIDAS

METODOS = (V101,) + SIMPLES


def medir(caso):
    familia, semente = caso
    inst = familia(semente)
    pos, neg = inst.teste()
    return [contar(m(inst.treino), pos, neg) for m in METODOS]


def texto(tripla):
    return '/'.join(f'{abs(100 * v):.1f}' for v in tripla)


if __name__ == '__main__':
    print('acerto/erro silencioso/não sei, em %:', *(m.nome for m in METODOS), sep=' | ')
    todas = []
    with Pool() as p:
        for f in DESENVOLVIMENTO + RETIDAS:
            r = p.map(medir, [(f, s) for s in range(24)])
            todas.append([[mean(x[k][j] for x in r) for j in range(3)] for k in range(len(METODOS))])
            print(f.__name__, *map(texto, todas[-1]), sep=' | ')
    print('média', *(texto([mean(t[k][j] for t in todas) for j in range(3)]) for k in range(len(METODOS))), sep=' | ')
