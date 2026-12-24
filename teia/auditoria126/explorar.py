"""Exploração da v126 nas 500 perguntas de DESENVOLVIMENTO do COPA (a prova não é lida aqui).

python explorar.py HISTORIAS.parquet PASTA_COPA [quantas histórias]     (precisa de pyarrow, numpy e scipy)
Conta quais palavras aparecem na mesma frase, em frases seguidas e na mesma história, e escolhe a alternativa
mais ligada à premissa. Ferramenta de estudo: não faz parte da TEIA.
"""
import json
from pathlib import Path
import re
import sys
import unicodedata

import numpy as np
import pyarrow.parquet as pq
import scipy.sparse as sp


def raizes(texto):
    plano = ''.join(c for c in unicodedata.normalize('NFD', texto.lower()) if not unicodedata.combining(c))
    return [p[:6] for p in re.findall('[a-z]+', plano)]


def contar(historias):
    indice, linhas, dona = {}, [], []
    for h, texto in enumerate(historias):
        for frase in re.split(r'(?<=[.!?])["”]?\s+|\n+', texto):
            ps = {indice.setdefault(p, len(indice)) for p in raizes(frase)}
            if ps:
                linhas.append(ps)
                dona.append(h)
    fim = np.cumsum([0] + [len(x) for x in linhas])
    x = sp.csr_matrix((np.ones(fim[-1], np.float32), np.fromiter((i for ps in linhas for i in ps), np.int32, fim[-1]), fim),
                      shape=(len(linhas), len(indice)))
    boas = np.flatnonzero(np.asarray(x.sum(0)).ravel() >= 20)
    x, nomes = x[:, boas], list(indice)
    dona = np.array(dona)
    segue = np.flatnonzero(dona[:-1] == dona[1:])
    y = sp.csr_matrix((np.ones(len(dona), np.float32), (dona, np.arange(len(dona))))) @ x
    y.data[:] = 1
    tabelas = {'mesma frase': (x.T @ x, x), 'frase seguinte': (x[segue].T @ x[segue + 1], x), 'mesma história': (y.T @ y, y)}
    return {nomes[b]: k for k, b in enumerate(boas)}, {n: (m.tocsr(), np.asarray(z.sum(0)).ravel(), z.shape[0]) for n, (m, z) in tabelas.items()}


def nota(tabela, raro, a, b, alfa, soma):
    m, vezes, total = tabela
    if not a or not b:
        return 0
    junto = m[a][:, b].toarray()
    acaso = np.outer(vezes[a] ** alfa, vezes[b] ** alfa) / total ** (2 * alfa - 1)
    peso = np.outer(raro[a], raro[b])
    return float((np.log((junto + soma) / (acaso + soma)) * peso).sum() / peso.sum())


def principal(historias, copa, quantas=300000):
    textos = pq.read_table(historias, columns=['text'])['text'].slice(0, int(quantas)).to_pylist()
    indice, tabelas = contar(textos)
    _, vezes, total = tabelas['mesma frase']
    raro = np.log(total / vezes)
    dev = [json.loads(x) for n in ('train', 'validation') for x in (Path(copa) / f'copa-{n}.jsonl').read_text().splitlines()]
    ids = lambda t: sorted({indice[p] for p in raizes(t) if p in indice})  # noqa: E731
    for nome, tabela in tabelas.items():
        for alfa, soma in ((1, .5), (.9, 5)):
            certas = 0
            for q in dev:
                p = ids(q['premise'])
                n = [nota(tabela, raro, *((o, p) if q['question'] == 'cause' else (p, o)), alfa, soma)
                     for o in ([i for i in ids(q[c]) if i not in p] for c in ('choice1', 'choice2'))]
                certas += .5 if n[0] == n[1] else (n[1] > n[0]) == q['label']
            print(f'{nome}: {certas / len(dev):.1%} (alfa {alfa}, soma {soma})')


if __name__ == '__main__':
    principal(*sys.argv[1:])
