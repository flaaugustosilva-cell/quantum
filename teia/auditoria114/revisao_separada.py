"""Recontagem separada da v114: refaz as contas só a partir de bruto.json, sem avaliar.py.

Em teia/: python -B auditoria114/revisao_separada.py
"""
import json
from pathlib import Path

dados = json.loads((Path(__file__).resolve().parent / 'bruto.json').read_text(encoding='utf-8'))
print('candidato', dados['candidato_sha256'][:12])
for cond, chave in (('cortesia', 'teste'), ('sem_cortesia', 'puros')):
    for m in dados['linhas'][0][cond]:
        certo = errado = nao_sei = indevido = nota = 0
        for linha in dados['linhas']:
            for (frase, alvo), r in zip(linha[chave], linha[cond][m]['respostas']):
                alvo = alvo or 'conversa'
                if r == alvo:
                    certo += 1
                elif r is None:
                    nao_sei += 1
                else:
                    errado += 1
                    if r != 'conversa':
                        indevido += 1
                        nota += r.startswith('criar nota ') and not alvo.startswith('criar nota ')
        n = certo + errado + nao_sei
        print(f'{cond:13s} {m:10s} acerto {100 * certo / n:5.1f}  erro {100 * errado / n:5.1f}  não sei {100 * nao_sei / n:5.1f}'
              f'  indevidos {100 * indevido / n:4.1f}  notas indevidas {nota}  (n={n})')
        if m == 'candidato':
            esperado = dados['resumo'][cond][m]['media']
            print('  confere com avaliar.py:', [round(x, 9) for x in (certo / n, errado / n, nao_sei / n)]
                  == [round(x, 9) for x in esperado])
