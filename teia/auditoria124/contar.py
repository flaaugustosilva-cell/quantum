"""Junta as notas às cegas com a chave. python -B auditoria124/contar.py CHAVE.json"""
import json
from pathlib import Path
import random
import sys

AQUI = Path(__file__).resolve().parent
chave = {k[:4]: v for k, v in json.loads(Path(sys.argv[1]).read_text(encoding='utf-8')).items()}
notas = {'teia': [], 'simples': []}
for linha in (AQUI / 'notas.txt').read_text(encoding='utf-8').splitlines():
    c, a, b = linha.split()
    for quem, n in zip(chave[c], (a, b)):
        notas[quem].append([int(x) for x in n])
r = {}
for quem, ns in notas.items():
    r[quem] = dict(pontos_pct=round(100 * sum(map(sum, ns)) / (8 * len(ns)), 1),
                   por_parte_pct=[round(100 * sum(n[k] for n in ns) / (2 * len(ns)), 1) for k in range(4)],
                   zeros_pct=[round(100 * sum(n[k] == 0 for n in ns) / len(ns), 1) for k in range(4)],
                   outra_nota2_pct=round(100 * sum(n[2] == 2 for n in ns) / len(ns), 1))
d = [(sum(a) - sum(b)) * 12.5 for a, b in zip(notas['teia'], notas['simples'])]
s = random.Random(124)
boot = sorted(sum(s.choices(d, k=len(d))) / len(d) for _ in range(10000))
r['diferenca'] = [round(x, 1) for x in (sum(d) / len(d), boot[250], boot[9749])]
t = r['teia']
r['portoes'] = {'1_pontos_70': t['pontos_pct'] >= 70, '2_dez_acima': r['diferenca'][0] >= 10 and r['diferenca'][1] > 0,
                '3_outra': t['outra_nota2_pct'] >= 50 and t['zeros_pct'][2] <= 20,
                '4_zeros': max(t['zeros_pct'][:2]) <= 15}
print(json.dumps(r, ensure_ascii=False, indent=1))
