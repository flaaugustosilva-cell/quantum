"""Refaz as contas da v101 só com as linhas brutas, sem importar avaliador, candidato nem gerador.

Em teia/: python -B auditoria101/revisao_separada.py [outra_execucao.json]
Com um segundo arquivo, confere também que a repetição deu as mesmas respostas.
"""
import hashlib
import json
from pathlib import Path
import random
import sys

PASTA = Path(__file__).resolve().parent
d = json.loads((PASTA / 'bruto.json').read_text(encoding='utf-8'))
assert hashlib.sha256((PASTA.parent / 'teia1010.py').read_bytes()).hexdigest() == d['candidato_sha256']
familias = sorted(d['acerto_por_familia']['candidato'])
simples = [m for m in d['media'] if m != 'candidato' and not m.startswith('sem_')]


def valores(metodo, familia, condicao='principal'):
    saida = []
    for l in d['linhas']:
        if (l['familia'], l['condicao']) == (familia, condicao):
            m = l['metodos'][metodo]
            v = (m['validos'] + m['invalidos']) / 2
            saida.append(0 if metodo == 'candidato' and not m['estrutura'] else v)
    assert len(saida) == 30
    return saida


def media(v):
    v = list(v)
    return sum(v) / len(v)


acerto = {m: {f: media(valores(m, f)) for f in familias} for m in ['candidato'] + simples}
geral = {m: media(v.values()) for m, v in acerto.items()}
melhor = max(simples, key=geral.get)
ganho = geral['candidato'] - geral[melhor]
difs = [[a - b for a, b in zip(valores('candidato', f), valores(melhor, f))] for f in familias]
r = random.Random(2)
boot = sorted(media(media(r.choice(x) for _ in x) for x in difs) for _ in range(4000))
perto = sum(acerto['candidato'][f] >= max(acerto[m][f] for m in simples) - .02 for f in familias)
assert melhor == d['melhor_comparador'] and abs(ganho - d['ganho']) < 1e-9
assert abs(boot[100] - d['ic95'][0]) < .005 and abs(boot[3899] - d['ic95'][1]) < .005
assert ganho >= .10 and boot[100] > 0 and perto >= 4 and all(d['portoes'].values())
print(f'ganho {100 * ganho:.2f} pontos sobre {melhor}; ic95 {100 * boot[100]:.2f} a {100 * boot[3899]:.2f}; '
      f'{perto}/6 famílias dentro do limite')
sem = [f for f in familias if f != 'Retomada']
g = {m: media(acerto[m][f] for f in sem) for m in acerto}
print(f'sem Retomada: ganho {100 * (g["candidato"] - max(g[m] for m in simples)):.2f} pontos')
print(f'contra o melhor comparador de cada família: '
      f'{100 * media(acerto["candidato"][f] - max(acerto[m][f] for m in simples) for f in familias):.2f} pontos')
for f in familias:
    ls = [l['metodos']['candidato'] for l in d['linhas'] if (l['familia'], l['condicao']) == (f, 'principal')]
    print(f'{f}: aceita válidos {100 * media(m["validos"] for m in ls):.1f}%, rejeita inválidos '
          f'{100 * media(m["invalidos"] for m in ls):.1f}%, afirma estrutura {sum(m["estrutura"] for m in ls)}/30')
if len(sys.argv) > 1:
    assert json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))['linhas'] == d['linhas']
    print('repetição: todas as linhas iguais')
