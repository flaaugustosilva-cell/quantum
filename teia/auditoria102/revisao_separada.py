"""Refaz as contas da v102 só com as linhas brutas, sem importar avaliador, candidato nem dados.

Em teia/: python -B auditoria102/revisao_separada.py [outra_execucao.json]
"""
import hashlib
import json
from pathlib import Path
import random
import sys

PASTA = Path(__file__).resolve().parent
d = json.loads((PASTA / 'bruto.json').read_text(encoding='utf-8'))
assert hashlib.sha256((PASTA.parent / 'teia1020.py').read_bytes()).hexdigest() == d['candidato_sha256']
familias = sorted({l['familia'] for l in d['linhas']})
assert len(familias) == 8 and len(d['linhas']) == 240


def media(v):
    v = list(v)
    return sum(v) / len(v)


def valores(m, f, j):
    return [l['metodos'][m][j] if j < 3 else l['metodos'][m][0] - l['metodos'][m][1]
            for l in d['linhas'] if l['familia'] == f]


def geral(m, j, fs=familias):
    return media(media(valores(m, f, j)) for f in fs)


def comparar(a, b, j, fs=familias):
    r = random.Random(7)
    difs = [[x - y for x, y in zip(valores(a, f, j), valores(b, f, j))] for f in fs]
    boot = sorted(media(media(r.choice(v) for _ in v) for v in difs) for _ in range(4000))
    return media(map(media, difs)), boot[100], boot[3899]


# Contagem dos motivos, gravada à parte, tem de bater com os acertos e erros.
for l in d['linhas']:
    c = l['motivos']
    certo = sum(n for k, n in c.items() if k.startswith(('válido: True', 'inválido: False')))
    errado = sum(n for k, n in c.items() if k.startswith(('válido: False', 'inválido: True')))
    assert sum(c.values()) == 80
    assert abs(certo / 80 - l['metodos']['candidato'][0]) + abs(errado / 80 - l['metodos']['candidato'][1]) < 1e-9

simples = [m for m in d['media'] if m not in ('candidato', 'v101')]
melhor = max(simples, key=lambda m: geral(m, 3))
vigias = ['Etiqueta', 'Independentes', 'Registros']
erro, util, util2 = comparar('candidato', 'v101', 1), comparar('candidato', 'v101', 3), comparar('candidato', melhor, 3)
queda = comparar('candidato', 'v101', 0, vigias)
assert geral('candidato', 1) <= geral('v101', 1) / 2 and erro[2] < 0 and util[1] > 0 and util2[1] > 0
assert queda[0] >= -.05 and all(d['portoes'].values()) and melhor == d['melhor_simples']
pontos = lambda t: '{:.1f} ({:.1f} a {:.1f})'.format(*(100 * v for v in t))
print(f'erro silencioso: {100 * geral("v101", 1):.1f}% -> {100 * geral("candidato", 1):.1f}%; diferença {pontos(erro)}')
print(f'utilidade contra v101 {pontos(util)}; contra {melhor} {pontos(util2)}; acerto nas vigias {pontos(queda)}')
resto = [f for f in familias if f not in ('Rotacao', 'MesmoTamanho')]
print(f'sem Rotacao e MesmoTamanho: erro {100 * geral("v101", 1, resto):.2f}% -> {100 * geral("candidato", 1, resto):.2f}%; '
      f'utilidade {pontos(comparar("candidato", "v101", 3, resto))}')
if len(sys.argv) > 1:
    assert json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))['linhas'] == d['linhas']
    print('repetição: todas as linhas iguais')
