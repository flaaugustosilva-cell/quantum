"""Recontagem separada da v117: lê o texto público e as respostas gravadas, sem avaliar.py nem teia1170.py.

Em teia/: python -B auditoria117/revisao_separada.py
"""
import gzip
import json
from pathlib import Path

AQUI = Path(__file__).resolve().parent


def da_anotacao(frase):
    """Detalhes de '[date : hoje]' contando palavras, com um leitor escrito à parte."""
    achados, n, nome, inicio = set(), 0, None, 0
    pecas = frase.replace('[', ' [ ').replace(']', ' ] ').split()
    i = 0
    while i < len(pecas):
        if pecas[i] == '[':
            nome, inicio, i = pecas[i + 1], n, i + 3
        elif pecas[i] == ']':
            achados.add((inicio, n, nome))
            i += 1
        else:
            n, i = n + 1, i + 1
    return achados


def das_marcas(ms):
    achados, aberto = set(), None
    for i, m in enumerate(ms + ['O']):
        if aberto and m != 'I-' + aberto[1]:
            achados.add((aberto[0], i, aberto[1]))
            aberto = None
        if m.startswith('B-') or (m.startswith('I-') and not aberto):
            aberto = (i, m[2:])
    return achados


d = json.loads((AQUI / 'bruto.json').read_text(encoding='utf-8'))
with gzip.open(AQUI.parent / 'textos_publicos' / 'massive-pt-PT.tsv.gz', 'rt', encoding='utf-8') as arq:
    teste = [linha.rstrip('\n').split('\t')[1:] for linha in arq if linha.startswith('test\t')]
for nome, marcas in (('v117', [r[1] for r in d['respostas']]), ('dicionário', d['respostas_dicionario'])):
    pares = [(das_marcas(m), da_anotacao(f)) for m, (_, f) in zip(marcas, teste)]
    certos = sum(len(a & b) for a, b in pares)
    print(f'{nome:11s} F1 {200 * certos / sum(len(a) + len(b) for a, b in pares):.1f}')
ok = [r[0] == it and das_marcas(r[1]) == da_anotacao(f) for r, (it, f) in zip(d['respostas'], teste)]
sabe = [r[2] for r in d['respostas']]
print(f'pedido inteiro {100 * sum(ok) / len(ok):.1f}%  confere: {abs(sum(ok) / len(ok) - d["pedido_inteiro"][0]) < 1e-12}')
print(f'responde {100 * sum(sabe) / len(ok):.1f}%  erro {100 * sum(s and not o for s, o in zip(sabe, ok)) / sum(sabe):.1f}%')
