"""Treina a v133. Uso: PYTHONHASHSEED=1 python -B treinar.py PASTA_SQUAD WIKIPEDIA.parquet AULAS.json SAIDA (pyarrow; ~1 min).

Treino: 1.400 definições da Wikipédia em português e 2.000 perguntas do `train` do SQuAD. Escolhas: outras 400
definições, outro grupo do SQuAD e a unidade 1 do Módulo 1.
"""
import hashlib
import json
from multiprocessing import Pool
import pathlib
import random
import sys

from comum import AQUI, encher, medir
sys.path.insert(0, str(AQUI.parent / 'provas_publicas'))
import montar
import textos as T


def squad(linhas, numero, quantas):
    textos, qs = {}, []
    for r in linhas:
        if int(hashlib.sha256(r['title'].encode()).hexdigest(), 16) % 20 == numero:
            k = textos.setdefault(r['context'], len(textos))
            q = r['answers']['text'] and montar.questao('squad-pt', r['question'], r['context'],
                                                        r['answers']['answer_start'][0], r['answers']['text'][0])
            if q:
                qs.append({'pergunta': q['pergunta'], 'certas': [[k, q['certa']]]})
    random.Random(3).shuffle(qs)
    return {'textos': [['', t] for t in textos], 'questoes': qs[:quantas]}


def ler(caso):
    b = encher(caso)
    return [(q, b.candidatos(q['pergunta'])) for q in caso['questoes']]


def testar(x):
    return medir(*x)


def principal(pasta, wikipedia, aulas, saida):
    import pyarrow.parquet as pq
    arquivo, linhas = pq.ParquetFile(wikipedia), []
    for g in range(0, arquivo.num_row_groups, 6):
        linhas += arquivo.read_row_group(g, columns=['title', 'text']).to_pylist()
    random.Random(5).shuffle(linhas)
    meio = len(linhas) // 2
    s = pq.read_table(pathlib.Path(pasta) / 'train.parquet').to_pylist()
    treino = [T.da_wikipedia(linhas[:meio // 2], 700, 1, T.JEITOS_TREINO), T.da_wikipedia(linhas[meio // 2:meio], 700, 2, T.JEITOS_TREINO),
              squad(s, 1, 1000), squad(s, 2, 1000)]
    dev = [T.da_wikipedia(linhas[meio:], 400, 3, T.JEITOS_PROVA), squad(s, 0, 600),
           T.das_aulas(json.loads(pathlib.Path(aulas).read_text())['UP_PERCURSOS'][:1], 1, T.JEITOS_PROVA)]
    with Pool(4) as p:
        lidas = [x for parte in p.map(ler, treino, chunksize=1) for x in parte]
        b = encher({'textos': []})
        b.treinar([[(s, list(o) in q['certas']) for o, s in lista] for q, lista in lidas
                   if any(list(o) in q['certas'] for o, _ in lista)])
        casos = []
        for q, lista in lidas:
            fora = set(q.get('assunto') or [t for t, _ in q['certas']])
            for opcoes in (lista, [x for x in lista if x[0][0] not in fora]):
                if opcoes:
                    o, c = b.escolher(opcoes)
                    casos.append((c, float(list(o) in q['certas'])))
        b.aprender_certeza(casos)
        pathlib.Path(saida).write_text(json.dumps({'pesos': b.pesos, 'certeza': b.certeza}, indent=1) + '\n')
        for nome, r in zip(('definicoes', 'squad-pt', 'aula 1'), p.map(testar, [(d, b.pesos, b.certeza) for d in dev], chunksize=1)):
            print(nome, json.dumps(r))


if __name__ == '__main__':
    principal(*sys.argv[1:5])
