"""Recontagem separada da v105: refaz as médias a partir das linhas do bruto.json, recalcula
6 instâncias do zero (sem usar avaliar.py) e confere os portões. Em teia/:
python -B auditoria105/revisao_separada.py"""
import hashlib
import json
from pathlib import Path
import sys

AQUI = Path(__file__).resolve().parent
sys.path[0:1] = [str(AQUI), str(AQUI.parent)]
from contas import RETIDAS, Instancia
import teia1050

bruto = json.loads((AQUI / 'bruto.json').read_text())
sha = hashlib.sha256((AQUI.parent / 'teia1050.py').read_bytes()).hexdigest()
assert bruto['candidato_sha256'] == sha, 'o candidato mudou depois da avaliação'
problemas = []
dominios = dict(RETIDAS)
for d in dominios:
    linhas = [l for l in bruto['linhas'] if l['dominio'] == d]
    assert len(linhas) == bruto['instancias']
    for j in range(3):
        m = sum(l['metodos']['candidato'][j] for l in linhas) / len(linhas)
        if abs(m - bruto['por_dominio'][d]['candidato'][j]) > 1e-12:
            problemas.append(f'média diferente em {d}[{j}]')
# Seis instâncias refeitas do zero, contando resposta por resposta.
for d in dominios:
    for i in (0, 13, 29):
        inst = Instancia(d, dominios[d], f'{sha}:{i}')
        pos, neg = inst.teste()
        m = teia1050.Aprendiz(inst.treino)
        certos = sum(m.responder(*x) is True for x in pos) + sum(m.responder(*x) is False for x in neg)
        calados = sum(m.responder(*x) is False for x in pos) + sum(m.responder(*x) is True for x in neg)
        linha = next(l for l in bruto['linhas'] if l['dominio'] == d and l['i'] == i)['metodos']['candidato']
        if abs(certos / 80 - linha[0]) > 1e-12 or abs(calados / 80 - linha[1]) > 1e-12:
            problemas.append(f'{d}:{i} não confere')
media = [sum(bruto['por_dominio'][d]['candidato'][j] for d in dominios) / 2 for j in range(3)]
portoes = bruto['portoes']
assert (media[0] >= .95) == portoes['1_acerto_95'] and (media[1] <= .03) == portoes['2_erro_calado_3']
print('média recontada (acerto, erro calado, não sei):', [round(100 * x, 2) for x in media])
print('portões:', portoes)
print('problemas:', problemas or 'nenhum')
