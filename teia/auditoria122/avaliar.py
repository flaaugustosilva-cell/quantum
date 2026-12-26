"""Prova da v122. Uso: python3 avaliar.py PASTA_DOS_TEXTOS UNIDADE.json DIAGNOSTICOS.js SAIDA.json [ABERTAS.txt]"""
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import teia1220 as T  # noqa: E402

NAO_FAZ = {'ml-resultado', 'acrescentou', 'seco', 'agua', 'lado', 'regua', 'conclusao'}


def textos_de(o, saida):
    """Texto que o aluno vê, sem perguntas, explicações nem modelos de resposta."""
    if isinstance(o, str):
        saida += T.frases(o)
    elif isinstance(o, list):
        if o and all(isinstance(x, str) for x in o) and len(o) == 3 and len(o[0].split()) < 4:
            saida.append(o[0] + ': ' + '. '.join(o[1:]))      # linha de tabela
        else:
            for x in o:
                textos_de(x, saida)
    elif isinstance(o, dict):
        for k in ('objetivo', 'instrucao', 'texto', 'textoDepois', 'tabela', 'linhas'):
            if k in o:
                textos_de(o[k], saida)
    return saida


def repeticao(e, q, ops):
    aula = {x for r, d, _ in e.memoria if d == -1 for x in r} | set(T.raizes(q))
    n = [len(set(T.raizes(o)) & aula) / max(1, len(set(T.raizes(o)))) for o in ops]
    return n.index(max(n))


def fazer(e, codigo, q, ops, certo, ctx, linhas):
    textos = [o[1] for o in ops]
    i, p, sabe = e.responder(q, textos, ctx)
    c = [o[0] for o in ops].index(certo)
    longa = max(range(len(ops)), key=lambda k: len(textos[k]))
    linhas.append([codigo, i, c, round(p, 3), int(sabe), longa, repeticao(e, q, textos)])


def diagnostico(e, d):
    linhas = []
    for q in d['perguntas']:
        fazer(e, q['id'], q['texto'], q['opcoes'], q['certo'], '', linhas)
    return linhas


def unidade(e, u, abertas):
    linhas, lido = [], []

    def ler(fs):
        e.ler(fs, atual=True)
        lido.extend(fs)

    def itens(lista, ops, ctx):
        for it in lista:
            if it.get('palpite'):
                continue
            fazer(e, passo['id'] + '/' + it['id'], it['texto'], it.get('opcoes') or ops, it['certo'], ctx, linhas)
            ler(T.frases(it['exp']))

    def campos(lista):
        for c in lista:
            pedido = c['rotulo'] + ' ' + c.get('inicio', '')
            r = '(não fez)' if c['id'] in NAO_FAZ else e.escrever(pedido, lido)
            abertas.append(f"{passo['id']}/{c['id']}\n  pedido: {pedido}\n  TEIA: {r}\n")

    for passo in u['passos']:
        ler(textos_de({k: passo[k] for k in ('objetivo', 'instrucao') if k in passo}, []))
        for b in passo.get('blocos', []):
            fs = textos_de(b, [])
            ler(fs)
            itens(b.get('itens', []), None, ' '.join(textos_de({'texto': b.get('texto', [])}, [])))
            campos(b.get('campos', []))
        for c in passo.get('consulta', []):
            ler(textos_de(c, []))
        itens(passo.get('itens', []), passo.get('opcoes'), '')
        campos(passo.get('campos', []) + passo.get('camposDepois', []))
    return linhas


def resumo(linhas):
    n = len(linhas)
    dadas = [l for l in linhas if l[4]]
    return {'n': n, 'certas': sum(l[1] == l[2] for l in linhas), 'disse_saber': len(dadas),
            'certas_sabendo': sum(l[1] == l[2] for l in dadas),
            'mais_longa': sum(l[5] == l[2] for l in linhas), 'repeticao': sum(l[6] == l[2] for l in linhas)}


def main(pasta, arq_u, arq_d, saida, arq_abertas=None):
    u = json.load(open(arq_u, encoding='utf-8'))
    s = open(arq_d, encoding='utf-8').read()
    d = json.loads(re.search(r'DIAGNOSTICO-INICIO \*/(.*?)/\* DIAGNOSTICO-FIM', s, re.S)[1])
    docs = [T.frases(open(f, encoding='utf-8', errors='ignore').read())
            for f in sorted(glob.glob(os.path.join(pasta, '*.txt')))]
    r = {}
    for nome, lista in (('com_artigos', docs), ('sem_artigos', [])):
        e, abertas = T.Estudante(), []
        for x in lista:
            e.ler(x)
        auto = e.treinar() if lista else None
        antes = diagnostico(e, d)
        prova = unidade(e, u, abertas)
        depois = diagnostico(e, d)
        r[nome] = {'frases': sum(map(len, lista)), 'autotreino': auto, 'limite': e.limite,
                   'pesos': e.pesos, 'unidade': prova, 'antes': antes, 'depois': depois,
                   'resumo': {'unidade': resumo(prova), 'antes': resumo(antes), 'depois': resumo(depois)}}
        if lista and arq_abertas:
            open(arq_abertas, 'w', encoding='utf-8').write('\n'.join(abertas))
    json.dump(r, open(saida, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k in r:
        print(k, json.dumps(r[k]['resumo']))


if __name__ == '__main__':
    main(*sys.argv[1:])
