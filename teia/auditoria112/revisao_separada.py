"""Recontagem separada da v112: refaz as contas só a partir dos arquivos brutos, sem avaliar.py.

Em teia/: python -B auditoria112/revisao_separada.py
"""
import json
from pathlib import Path
import sys

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from perguntas import SEM_COMANDO, resposta  # noqa: E402

for nome in ('bruto-candidato1.json', 'bruto.json'):
    dados = json.loads((AQUI / nome).read_text(encoding='utf-8'))
    print(nome, dados['candidato_sha256'][:12], dados['conjunto'])
    for m in dados['linhas'][0]['metodos']:
        certo = errado = nao_sei = indevido = 0
        for linha in dados['linhas']:
            for (pergunta, (tipo, comando)), r in zip(linha['teste'], linha['metodos'][m]['respostas']):
                if r == resposta(tipo, comando):
                    certo += 1
                elif r is None:
                    nao_sei += 1
                else:
                    errado += 1
                    indevido += r != SEM_COMANDO
        n = certo + errado + nao_sei
        print(f'  {m:10s} acerto {100 * certo / n:5.1f}  erro {100 * errado / n:5.1f}  não sei {100 * nao_sei / n:5.1f}'
              f'  comando errado {100 * indevido / n:4.1f}  (n={n})')
        if m == 'candidato':
            ok = [round(x, 9) for x in (certo / n, errado / n, nao_sei / n)] == [round(x, 9) for x in dados['media'][m]]
            print('  confere com avaliar.py:', ok, '| portão 1:', certo / n >= 11 / 12, '| portão 2:', indevido / n <= .01)
