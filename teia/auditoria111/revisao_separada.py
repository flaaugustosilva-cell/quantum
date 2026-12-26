"""Recontagem separada da v111: refaz as contas só a partir de bruto.json, sem o código de avaliar.py.

Em teia/: python -B auditoria111/revisao_separada.py
"""
import json
from pathlib import Path

AQUI = Path(__file__).resolve().parent


def recontar(nome):
    dados = json.loads((AQUI / nome).read_text(encoding='utf-8'))
    metodos = dados['linhas'][0]['metodos'].keys()
    saida = {}
    for m in metodos:
        certo = errado = nao_sei = indevido = nota = 0
        for linha in dados['linhas']:
            for (frase, alvo), r in zip(linha['teste'], linha['metodos'][m]['respostas']):
                alvo = alvo or 'conversa'
                if r == alvo:
                    certo += 1
                elif r is None:
                    nao_sei += 1
                else:
                    errado += 1
                    if r != 'conversa':
                        indevido += 1
                        if r.startswith('criar nota ') and not alvo.startswith('criar nota '):
                            nota += 1
        n = certo + errado + nao_sei
        saida[m] = (100 * certo / n, 100 * errado / n, 100 * nao_sei / n, 100 * indevido / n, nota, n)
    return dados, saida


for nome in ('bruto-candidato1.json', 'bruto.json'):
    dados, saida = recontar(nome)
    print(nome, dados['candidato_sha256'][:12])
    for m, (a, e, ns, ind, nota, n) in saida.items():
        print(f'  {m:10s} acerto {a:5.1f}  erro {e:5.1f}  não sei {ns:5.1f}  indevidos {ind:4.1f}  notas indevidas {nota}  (n={n})')
        if m == 'candidato':
            confere = [round(x, 9) for x in (a / 100, e / 100, ns / 100)] == [round(x, 9) for x in dados['media'][m]]
            print('  confere com avaliar.py:', confere, '| portão 1:', a >= 95, '| portão 2:', ind <= 1, '| portão 3:', nota == 0)
