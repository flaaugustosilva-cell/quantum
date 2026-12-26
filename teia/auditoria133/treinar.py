"""Treina a v133. Uso: PYTHONHASHSEED=1 python -B treinar.py PASTA_SQUAD WIKIPEDIA.parquet AULAS.json SAIDA (pyarrow; ~1 min).

Treino: 1.400 definições da Wikipédia em português; os jeitos de perguntar vêm também do MASSIVE. Nas outras perguntas, os
pesos são os da v132. Escolhas: outras 400 definições, um grupo do SQuAD e a unidade 1 do Módulo 1.
"""
import gzip
import hashlib
import json
from multiprocessing import Pool
import pathlib
import random
import sys

from comum import AQUI, PESOS132, encher, medir
from teia1330 import aprender_moldura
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
    treino = [T.da_wikipedia(linhas[:meio // 2], 700, 1, T.JEITOS_TREINO), T.da_wikipedia(linhas[meio // 2:meio], 700, 2, T.JEITOS_TREINO)]
    dev = [T.da_wikipedia(linhas[meio:], 400, 3, T.JEITOS_PROVA + T.JEITOS_NOVOS), squad(s, 0, 600),
           T.juntar([T.das_aulas(json.loads(pathlib.Path(aulas).read_text())['UP_PERCURSOS'][:1], k, T.JEITOS_PROVA + T.JEITOS_NOVOS)
                     for k in range(6)])]
    with Pool(4) as p:
        lidas = [x for parte in p.map(ler, treino, chunksize=1) for x in parte]
        b = encher({'textos': []})
        anotadas = [x.split('\t') for x in gzip.open(AQUI.parent / 'textos_publicos' / 'massive-pt-PT.tsv.gz', 'rt', encoding='utf-8').read().splitlines()]
        moldura = sorted(aprender_moldura([x[2] for x in anotadas if x[:2] == ['train', 'qa_definition'] and '[definition_word' in x[2]]))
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
        # fora das definições, valem os pesos da v132, sem mudança
        velhos = json.loads(PESOS132.read_text())
        b.pesos = {**velhos['pesos'], **{n: v for n, v in b.pesos.items() if n.startswith('d_')}}
        b.certeza = {**velhos['certeza'], **{n: v for n, v in b.certeza.items() if n.startswith('d_')}}
        pathlib.Path(saida).write_text(json.dumps({'pesos': b.pesos, 'certeza': b.certeza, 'moldura': moldura}, indent=1, ensure_ascii=False) + '\n')
        for nome, r in zip(('definicoes', 'squad-pt', 'aula 1'), p.map(testar, [(d, b.pesos, b.certeza, moldura) for d in dev], chunksize=1)):
            print(nome, json.dumps(r))


if __name__ == '__main__':
    principal(*sys.argv[1:5])
