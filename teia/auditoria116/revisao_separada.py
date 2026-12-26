"""Recontagem separada da v116: lê o arquivo de dados e as respostas gravadas, sem avaliar.py nem teia1160.py.

Em teia/: python -B auditoria116/revisao_separada.py
"""
import gzip
import json
from pathlib import Path

AQUI = Path(__file__).resolve().parent
d = json.loads((AQUI / 'bruto.json').read_text(encoding='utf-8'))
with gzip.open(AQUI.parent / 'textos_publicos' / 'massive-pt-PT.tsv.gz', 'rt', encoding='utf-8') as arq:
    certas = [linha.split('\t')[1] for linha in arq if linha.startswith('test\t')]
n = len(certas)
ok = [r == y for (r, _), y in zip(d['respostas'], certas)]
sabe = [s for _, s in d['respostas']]
print(f'frases {n}  acerto {100 * sum(ok) / n:.1f}%  confere: {abs(sum(ok) / n - d["acerto"][0]) < 1e-12}')
print(f'responde {100 * sum(sabe) / n:.1f}%  erro entre as respostas {100 * sum(s and not o for s, o in zip(sabe, ok)) / sum(sabe):.1f}%')
for nome, rs in d['respostas_referencias'].items():
    print(f'{nome:17s} acerto {100 * sum(r == y for r, y in zip(rs, certas)) / n:.1f}%')
