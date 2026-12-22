"""Refaz as contas da v104 só com as linhas brutas. Em teia/: python -B auditoria104/revisao_separada.py"""
import hashlib
import json
from pathlib import Path
import random

PASTA = Path(__file__).resolve().parent
d = json.loads((PASTA / 'bruto.json').read_text(encoding='utf-8'))
assert hashlib.sha256((PASTA.parent / 'teia1040.py').read_bytes()).hexdigest() == d['candidato_sha256']
familias = sorted({l['familia'] for l in d['linhas']})
assert len(familias) == 6 and len(d['linhas']) == 180


def media(v):
    v = list(v)
    return sum(v) / len(v)


def por(m, j):
    return media(media(l['metodos'][m][j] for l in d['linhas'] if l['familia'] == f) for f in familias)


acerto, erro = por('candidato', 0), por('candidato', 1)
r = random.Random(9)
util = lambda v: v[0] - v[1]
difs = [[util(l['metodos']['candidato']) - util(l['metodos']['v103']) for l in d['linhas'] if l['familia'] == f]
        for f in familias]
boot = sorted(media(media(r.choice(v) for _ in v) for v in difs) for _ in range(4000))
assert acerto >= .85 and erro <= .05 and boot[100] > 0 and all(d['portoes'].values())
print(f'acerto {100 * acerto:.1f}%, erro calado {100 * erro:.1f}%, utilidade sobre a v103 '
      f'{100 * media(map(media, difs)):.1f} ({100 * boot[100]:.1f} a {100 * boot[3899]:.1f})')
