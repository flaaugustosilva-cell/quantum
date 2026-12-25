"""Recontagem separada da v107: refaz as médias das linhas dos dois bruto*.json, recalcula 3
instâncias do 2º candidato do zero (sem usar avaliar.py) e confere os portões 1 e 2.
Em teia/: python -B auditoria107/revisao_separada.py"""
import hashlib
import json
from pathlib import Path
import sys

AQUI = Path(__file__).resolve().parent
sys.path[0:1] = [str(AQUI), str(AQUI.parent)]
from respostas import RETIDAS, Instancia
import teia1070

FORMAS = ('valor', 'com', 'falta')
problemas = []
for nome in ('bruto-candidato1.json', 'bruto.json'):
    b = json.loads((AQUI / nome).read_text())
    for f in FORMAS:
        for j in range(3):
            m = sum(l['metodos']['candidato'][f][j] for l in b['linhas']) / len(b['linhas'])
            if abs(m - b['por_forma']['candidato'][f][j]) > 1e-12:
                problemas.append(f'{nome}: média diferente em {f}[{j}]')
    acerto = [b['por_forma']['candidato'][f][0] for f in FORMAS]
    erro = sum(b['por_forma']['candidato'][f][1] for f in FORMAS) / 3
    print(nome, 'acerto por forma:', [round(100 * x, 1) for x in acerto], 'erro calado:', round(100 * erro, 1),
          'portões:', b['portoes'])
    if (min(acerto) >= 11 / 12) != b['portoes']['1_acerto_11_de_12'] or (erro <= .03) != b['portoes']['2_erro_calado_3']:
        problemas.append(f'{nome}: portão 1 ou 2 não confere')

b = json.loads((AQUI / 'bruto.json').read_text())
sha = hashlib.sha256((AQUI.parent / 'teia1070.py').read_bytes()).hexdigest()
assert b['candidato_sha256'] == sha, 'o candidato mudou depois da avaliação'
for i in (0, 15, 29):
    inst = Instancia(f'{sha}:{i}', grupo=RETIDAS)
    m = teia1070.Aprendiz(inst.treino)
    teste = inst.teste()
    linha = next(l for l in b['linhas'] if l['i'] == i)
    for k, f in enumerate(FORMAS):
        bloco = teste[12 * k:12 * (k + 1)]
        certos = sum(m.escrever(x) == t for x, t in bloco) / 12
        if abs(certos - linha['metodos']['candidato'][f][0]) > 1e-12:
            problemas.append(f'{i}:{f} não confere')
print('problemas:', problemas or 'nenhum')
