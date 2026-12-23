"""Recontagem separada da v109: refaz as médias das linhas dos dois bruto*.json, recalcula 3
instâncias do 2º candidato do zero (sem usar avaliar.py) e confere os portões 1 a 3.
Em teia/: python -B auditoria106/revisao_separada.py"""
import hashlib
import json
from pathlib import Path
import sys

AQUI = Path(__file__).resolve().parent
sys.path[0:0] = [str(AQUI), str(AQUI.parent)]
from frases import CONDICOES, RETIDAS4, Instancia
import teia1090

problemas = []
for nome in ('bruto-candidato1.json', 'bruto.json'):
    b = json.loads((AQUI / nome).read_text())
    for c in CONDICOES:
        for j in range(3):
            m = sum(l['metodos']['candidato'][c][j] for l in b['linhas']) / len(b['linhas'])
            if abs(m - b['por_condicao']['candidato'][c][j]) > 1e-12:
                problemas.append(f'{nome}: média diferente em {c}[{j}]')
    acerto = [b['por_condicao']['candidato'][c][0] for c in CONDICOES]
    erro = sum(b['por_condicao']['candidato'][c][1] for c in CONDICOES) / 3
    print(nome, 'acerto por condição:', [round(100 * x, 1) for x in acerto], 'erro calado:', round(100 * erro, 1),
          'obsoletas:', b['conclusoes_obsoletas'], 'portões:', b['portoes'])
    if (min(acerto) >= 11 / 12) != b['portoes']['1_acerto_11_de_12'] or (erro <= .03) != b['portoes']['2_erro_calado_3']:
        problemas.append(f'{nome}: portão 1 ou 2 não confere')

b = json.loads((AQUI / 'bruto.json').read_text())
sha = hashlib.sha256((AQUI.parent / 'teia1090.py').read_bytes()).hexdigest()
assert b['candidato_sha256'] == sha, 'o candidato mudou depois da avaliação'
for i in (0, 14, 29):
    inst = Instancia(f'{sha}:{i}', modelos=RETIDAS4)
    m = teia1090.Aprendiz(inst.treino)
    linha = next(l for l in b['linhas'] if l['i'] == i)
    teste = inst.teste()  # uma vez só: cada chamada sorteia problemas novos
    for c in CONDICOES:
        ps = [p for p in teste if p['condicao'] == c]
        certos = sum(m.responder(p['frases']) == p['resposta'] for p in ps) / len(ps)
        if abs(certos - linha['metodos']['candidato'][c][0]) > 1e-12:
            problemas.append(f'{i}:{c} não confere')
print('problemas:', problemas or 'nenhum')
