"""Recontagem da v120 só com bruto.json e rotulos.json, sem usar avaliar.py nem o modelo.

Em teia/: python -B auditoria120/revisao_separada.py
"""
import json
from collections import Counter
from pathlib import Path

AQUI = Path(__file__).resolve().parent
d = json.loads((AQUI / 'bruto.json').read_text(encoding='utf-8'))
rotulos = json.loads((AQUI / 'rotulos.json').read_text(encoding='utf-8'))
linhas = d['linhas']
print('rótulos conferem:', all(rotulos[x['codigo']] == x['certo'] for x in linhas), len(linhas))
for n, (media, *_) in d['acerto'].items():
    m = sum(x[n] == x['certo'] for x in linhas) / len(linhas)
    print(f'{n:12s} {100 * m:.1f}%  confere: {abs(m - media) < 1e-12}')
dadas = [x for x in linhas if x['sabe']]
print(f"responde {len(dadas)} de {len(linhas)}; erra {sum(x['v120'] != x['certo'] for x in dadas)}")
for t, n in Counter(x['certo'] for x in linhas).most_common():
    print(f"  {t:10s} {sum(x['v120'] == t == x['certo'] for x in linhas)} de {n}")
print('trocas:', Counter((x['certo'], x['v120']) for x in linhas if x['v120'] != x['certo']).most_common(6))
print('portões:', d['portoes'])
