"""Prova da v134. Mostra só totais. Uso: DADOS=... AULAS=... PYTHONHASHSEED=1 python avaliar.py"""
from collections import Counter
from multiprocessing import Pool
from pathlib import Path
import ast
import gzip
import json
import os
import re
import sys
import time

import pyarrow.parquet as pq

import fontes
from comum import AQUI, Abertas, biblioteca, medir, montar

P = json.loads((AQUI / 'pesos.json').read_text())
ABERTAS = {'causal relationship', 'outcome resolution', 'feeling', 'prediction', 'action'}


def parte(x):
    return medir(*x, P['pesos'], P['certeza'])


def buscas():
    """Quati: perguntas de brasileiros, com cerca de 100 páginas da internet para cada uma e a nota que pessoas ou juízes deram."""
    def ler(n):
        return pq.read_table(fontes.DADOS / 'quati' / f'{n}.parquet').to_pylist()
    textos = {x['_id']: x['text'] for x in ler('corpus')}
    notas = {(x['query-id'], x['corpus-id']): x['score'] for x in ler('qrels')}
    perguntas = {x['_id']: x['text'] for x in ler('queries')}
    c = Counter()
    for x in ler('top_ranked'):
        i, ids = x['query-id'], sorted(x['corpus-ids'])
        b = biblioteca([('', textos[k]) for k in ids])
        a = Abertas(b, P['pesos'], P['certeza'])
        lista = a.sinais(perguntas[i])
        c['perguntas'] += 1
        if not lista:
            continue
        def boa(k):
            return notas.get((i, ids[k]), 0) >= 2
        k, s = a.escolher(lista, perguntas[i])
        antes = b.candidatos(perguntas[i])
        c['simples'] += boa(lista[0][0])
        c['v133'] += bool(antes) and boa(b.escolher(antes)[0][0])
        c['v134'] += boa(k)
        if a.fala(s):
            c['fala'] += 1
            c['fala_certa'] += boa(k)
    return c


def trechos_das_aulas(pasta):
    """Lê a lista de textos de teia_aulas.py como dado, sem importar código do QUANTUM."""
    arvore = ast.parse((Path(pasta) / 'teia_aulas.py').read_text(encoding='utf-8'))
    return next(ast.literal_eval(n.value) for n in arvore.body
                if isinstance(n, ast.Assign) and n.targets[0].id == 'TRECHOS')


def conversa():
    a = Abertas(biblioteca([(t[2], t[3]) for t in teia_aulas.TRECHOS]), P['pesos'], P['certeza'])
    frases = []
    for l in gzip.open(AQUI.parent / 'textos_publicos' / 'massive-pt-PT.tsv.gz', 'rt'):
        p, _, x = l.rstrip('\n').split('\t')
        if p != 'train':
            frases.append(re.sub(r'\[\w+ : (.*?)\]', r'\1', x))
    tempos, falas = [], 0
    for q in frases:
        t = time.perf_counter()
        falas += a.responder(q) is not None
        tempos.append(time.perf_counter() - t)
    return falas, len(frases), sorted(tempos)[int(.95 * len(tempos))] * 1000


if __name__ == '__main__':
    for nome, casos in (('contos', [x for x in fontes.contos('test') if x[3] in ABERTAS]), ('frases', fontes.squad_curto(parte='validation'))):
        with Pool(4) as p:
            c = sum(p.map(parte, montar(casos, 200, 134, 40)), Counter())
        print(nome, dict(sorted(c.items())), flush=True)
    print('buscas', dict(sorted(buscas().items())), flush=True)
    falas, n, ms = conversa()
    print('conversa', falas, 'de', n)
    print('tempo 95%% %.0f ms' % ms, file=sys.stderr)
