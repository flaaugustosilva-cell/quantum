"""Prova da v130. Uso: python3 avaliar.py PROVA.jsonl ANTIGOS.json SAIDA.json
ANTIGOS.json: os 11 pares de treino da U05 usados na v129. Mostra só totais."""
import json
import os
import re
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..'))
import teia1230  # noqa: E402
import teia1290  # noqa: E402
import teia1300 as T  # noqa: E402

ROTULOS = ['comparacao_justa', 'duas_coisas_mudam']


def ler(caminho):
    grupos = {}
    for linha in open(caminho, encoding='utf-8'):
        if linha.strip():
            d = json.loads(linha)
            grupos.setdefault(d['grupo'], []).append(d)
    return list(grupos.values())


def itens(p):
    return [(d['situacao'], d['frase'], d['resposta'] == ROTULOS[0]) for d in p]


def caso(d):
    return dict(tipo='u5', grupo=d['grupo'], situacao=d['situacao'], frase=d['frase'], opcoes=ROTULOS,
                certa=ROTULOS.index(d['resposta']))


def main(prova, antigos, saida):
    gramatica = teia1230.Aluna.abrir(os.path.join(AQUI, '..', 'auditoria123', 'modelo.gz')).gramatica
    vetores = teia1290.Vetores.abrir(os.path.join(AQUI, '..', 'auditoria129', 'vetores.gz'))
    treino = ler(os.path.join(AQUI, 'treino.jsonl')) + ler(os.path.join(AQUI, 'prova-a.jsonl')) + [
        G for G in json.load(open(antigos, encoding='utf-8')) if G[0]['tipo'] == 'justa_ou_confusa']
    a = T.Aluna(T.Leitor(gramatica, vetores))
    a.aprender([i for p in treino for i in itens(p)])
    a.conferir_o_que_sabe([itens(p) for p in treino])
    velha = teia1290.Aluna(gramatica, vetores)
    for p in treino:
        for d in p:
            velha.aprender(caso(d))
    linhas, tempo = [], 0
    for p in ler(prova):
        for d in p:
            s, q, y = itens([d])[0]
            t = time.perf_counter()
            r, folga, sabe = a.responder(s, q)
            tempo = max(tempo, 1000 * (time.perf_counter() - t))
            igual = bool(re.search(r'\b(mesm[oa]s?|igua(l|is))\b', s.lower()))
            linhas.append(dict(grupo=d['grupo'], certo=int(r == y), sabe=int(sabe), folga=round(folga, 3), justa=int(y),
                               v129=int(velha.responder(caso(d))[0] == ROTULOS.index(d['resposta'])),
                               regra_igual=int(igual == y)))
    pares = {}
    for x in linhas:
        pares.setdefault(x['grupo'], []).append(x)
    soma = lambda k: sum(x[k] for x in linhas)  # noqa: E731
    r = dict(treino=len(treino), n=len(linhas), certas=soma('certo'), v129=soma('v129'), regra_igual=soma('regra_igual'),
             pares=len(pares), pares_certos=sum(all(x['certo'] for x in v) for v in pares.values()),
             pares_v129=sum(all(x['v129'] for x in v) for v in pares.values()), sabe=soma('sabe'),
             certas_sabendo=sum(x['certo'] for x in linhas if x['sabe']),
             justas_certas=sum(x['certo'] for x in linhas if x['justa']), corte=a.corte)
    json.dump(dict(r, linhas=linhas, pesos=a.pesos), open(saida, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(r), 'pior ms', round(tempo, 2))


if __name__ == '__main__':
    main(*sys.argv[1:])
