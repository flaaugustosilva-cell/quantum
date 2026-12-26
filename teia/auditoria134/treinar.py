"""Treina os pesos da v134. DADOS=... AULAS=<pasta do quantum com teia_aulas.py>."""
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path
import ast
import gzip
import json
import math
import os
import random
import sys

import fontes
from comum import AQUI, Abertas, biblioteca, medir, montar, sem_o_certo


def juntar(a, perguntas):
    saida = []
    for q, certo in perguntas:
        l = a.sinais(q)
        ks = [k for k, _ in l]
        saida.append((q, l, certo, {(x, y): a._iguais(x, y) for x in ks for y in ks if x < y}))
    return saida


def ler(caso):
    (textos, perguntas), quantas, semente = caso
    r = random.Random(semente)
    a = Abertas(biblioteca(textos))
    r.shuffle(perguntas)
    return juntar(a, perguntas[:quantas])


def trechos_das_aulas(pasta):
    """Lê a lista de textos de teia_aulas.py como dado, sem importar código do QUANTUM."""
    arvore = ast.parse((Path(pasta) / 'teia_aulas.py').read_text(encoding='utf-8'))
    return next(ast.literal_eval(n.value) for n in arvore.body
                if isinstance(n, ast.Assign) and n.targets[0].id == 'TRECHOS')


def conversa(frases):
    a = Abertas(biblioteca([(t[2], t[3]) for t in teia_aulas.TRECHOS]))
    return juntar(a, [(q, -1) for q in frases])


def aprender(casos, voltas, passo=.1, freio=0.0):
    """Regressão com um passo por peso. `casos`: (sinais, certo, valor)."""
    r, w, g2 = random.Random(134), defaultdict(float), defaultdict(lambda: 1.0)
    for _ in range(voltas):
        r.shuffle(casos)
        for s, certo, valor in casos:
            d = valor * (certo - 1 / (1 + math.exp(-max(-30, min(30, sum(w[n] * x for n, x in s.items()))))))
            for n, x in s.items():
                g2[n] += (d * x) ** 2
                w[n] += passo * d * x / math.sqrt(g2[n])
    return {n: round(v, 4) for n, v in sorted(w.items())}


def main():
    r = random.Random(134)
    sq = fontes.squad()
    temas = sorted({x[2] for x in sq})
    r.shuffle(temas)
    sq_treino = fontes.squad_curto(set(temas[:150]))
    oceano = [x for x in fontes.oceanos() if not fontes.parte_de_ensaio(x[1])]
    bibs = [(m, 250, i) for i, m in enumerate(montar(sq_treino, 200, 1, 40)[:24] + montar(fontes.contos('train'), 200, 2)
                                              + montar(oceano, 200, 3))]
    pub = json.load(gzip.open(AQUI.parent / 'textos_publicos' / 'pt-BR.json.gz', 'rt'))
    frases = pub['massive']['treino'][4000:7000] + pub['conversa']['treino']
    with Pool(4) as p:
        lidos = [x for l in p.map(ler, bibs, chunksize=1) for x in l]
        soltas = [x for l in p.map(conversa, [frases[i::4] for i in range(4)]) for x in l]
    print('perguntas', len(lidos), 'frases de conversa', len(soltas), flush=True)
    b = biblioteca([('', 'x')])
    listas = [[(s, k == certo) for k, s in l] for _, l, certo, _ in lidos if any(k == certo for k, _ in l)]
    b.treinar(listas, voltas=4)
    a, casos = Abertas(b, b.pesos), []
    for q, l, certo, d in lidos:
        def iguais(x, y):
            return d[min(x, y), max(x, y)]
        if l:
            k, s = a.escolher(l, q, iguais)
            casos.append((s, k == certo, 1.0))
        resto = sem_o_certo(l, certo)
        if resto:
            casos.append((a.escolher(resto, q, iguais)[1], 0, 1.0))
    for q, l, _, d in soltas:
        if l:
            casos.append((a.escolher(l, q, lambda x, y: d[min(x, y), max(x, y)])[1], 0, 1.0))
    certeza = aprender(casos, 6)
    (AQUI / 'pesos.json').write_text(json.dumps({'pesos': b.pesos, 'certeza': certeza}, indent=1, ensure_ascii=False) + '\n')
    print(b.pesos, certeza, sep='\n')


def ensaio(x):
    p = json.loads((AQUI / 'pesos.json').read_text())
    return medir(*x, p['pesos'], p['certeza'])


if __name__ == '__main__':
    if 'ensaio' not in sys.argv:
        main()
    oceano = [x for x in fontes.oceanos() if fontes.parte_de_ensaio(x[1])]
    sq = fontes.squad()
    temas = sorted({x[2] for x in sq})
    random.Random(134).shuffle(temas)
    curto = fontes.squad_curto(set(temas[200:260]))
    sq = [x for x in sq if x[2] in set(temas[200:240])]
    for nome, casos in (('contos', fontes.contos('validation')), ('oceanos', oceano), ('squad', sq), ('frases', curto)):
        ms = [(t, q[:250]) for t, q in montar(casos, 200, 9, 40)[:4]]
        with Pool(4) as p:
            c = sum(p.map(ensaio, ms), Counter())
        n = c['perguntas']
        print(nome, n, {k: round(100 * c[k] / n, 1) for k in ('simples', 'v133', 'v134', 'fala', 'sem_o_texto_cala')},
              'certas quando fala %.1f' % (100 * c['fala_certa'] / max(1, c['fala'])), flush=True)
