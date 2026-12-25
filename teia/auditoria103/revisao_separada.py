"""Refaz as contas principais da v103 só com as linhas brutas. Em teia/: python -B auditoria103/revisao_separada.py"""
import hashlib
import json
from pathlib import Path

PASTA = Path(__file__).resolve().parent
d = json.loads((PASTA / 'bruto.json').read_text(encoding='utf-8'))
assert hashlib.sha256((PASTA.parent / 'teia1030.py').read_bytes()).hexdigest() == d['candidato_sha256']


def media(v):
    v = list(v)
    return sum(v) / len(v)


for n in (120, 30):
    linhas = [l for l in d['linhas'] if l['treino'] == n]
    familias = sorted({l['familia'] for l in linhas})
    assert len(linhas) == 180 and len(familias) == 6
    m = {k: [media(media(l['metodos'][k][j] for l in linhas if l['familia'] == f) for f in familias) for j in range(3)]
         for k in ('candidato', 'v102', 'ngrama_caracteres')}
    for l in linhas:
        c = l['motivos']
        certo = sum(v for k, v in c.items() if k.startswith(('válido: True', 'inválido: False')))
        assert sum(c.values()) == 80 and abs(certo / 80 - l['metodos']['candidato'][0]) < 1e-9
    conversao = (m['candidato'][0] - m['v102'][0]) / m['v102'][2]
    assert abs(conversao - d['resumo'][str(n)]['conversao']) < 1e-9
    print(f'{n} textos: v103 ' + '/'.join(f'{100 * x:.1f}' for x in m['candidato']) + ', v102 ' +
          '/'.join(f'{100 * x:.1f}' for x in m['v102']) + f'; conversão {100 * conversao:.1f}%')
assert d['portoes']['2_erro_silencioso'] is False and d['resumo']['120']['media']['candidato'][1] > .03
print('portão 2 reprovado: erro silencioso acima de 3% com 120 textos')
