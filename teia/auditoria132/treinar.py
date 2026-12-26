"""Treina a v132. Uso: PYTHONHASHSEED=1 python -B treinar.py PASTA_SQUAD PASTA_FAQUAD SAIDA (precisa do pyarrow; ~1 min).

Treino: três grupos de assuntos do `train` do SQuAD em português, cada um com a própria biblioteca.
Escolhas: o grupo 0 (fora do treino da v131) e a metade não reservada do FaQuAD.
"""
import hashlib
import json
from multiprocessing import Pool
import pathlib
import random
import sys

from comum import encher, medir
import montar


def grupo(linhas, numero):
    textos, qs = {}, []
    for r in linhas:
        if int(hashlib.sha256(r['title'].encode()).hexdigest(), 16) % 20 == numero:
            textos.setdefault(r['context'], len(textos))
            q = r['answers']['text'] and montar.questao('squad-pt', r['question'], r['context'],
                                                        r['answers']['answer_start'][0], r['answers']['text'][0])
            if q:
                qs.append(q)
    random.Random(3).shuffle(qs)
    return textos, qs


def ler(caso):
    textos, qs = caso
    b = encher(textos)
    return [(textos[q['texto']], q['certa'], b.sinais(q['pergunta'])) for q in qs]


def testar(caso):
    textos, qs, pesos, certeza = caso
    return medir(encher(textos, pesos, certeza), qs, textos)


def principal(squad, faquad, saida):
    import pyarrow.parquet as pq
    linhas = pq.read_table(pathlib.Path(squad) / 'train.parquet').to_pylist()
    casos = [(t, q[:1500]) for t, q in (grupo(linhas, n) for n in (1, 2, 3))]
    dados, tf, qf = json.loads((pathlib.Path(faquad) / 'train.json').read_text(encoding='utf-8')), {}, []
    for p in (p for d in dados['data'] for p in d['paragraphs'] if not montar.reservado(p['context'])):
        tf.setdefault(p['context'], len(tf))
        qf += [montar.questao('faquad', q['question'], p['context'], q['answers'][0]['answer_start'],
                              q['answers'][0]['text']) for q in p['qas']]
    t0, q0 = grupo(linhas, 0)
    with Pool(3) as p:
        lidas = [x for parte in p.map(ler, casos, chunksize=1) for x in parte]
        b = encher([''])
        b.treinar([[(s, k == g) for k, _, s in lista] for g, _, lista in lidas if any(k == g for k, _, _ in lista)])
        certeza = []
        for g, certa, lista in lidas:
            for opcoes in (lista, [x for x in lista if x[0] != g]):
                if opcoes:
                    k, f, s = b.escolher(opcoes)
                    certeza.append((s, float(k == g and f == certa)))
        b.aprender_certeza(certeza)
        pathlib.Path(saida).write_text(json.dumps({'pesos': b.pesos, 'certeza': b.certeza}, indent=1) + '\n')
        partes = [(t0, q0[:600]), (t0, q0[600:1200]), (tf, [q for q in qf if q])]
        for r in p.map(testar, [(*x, b.pesos, b.certeza) for x in partes], chunksize=1):
            print(json.dumps(r))


if __name__ == '__main__':
    principal(*sys.argv[1:4])
