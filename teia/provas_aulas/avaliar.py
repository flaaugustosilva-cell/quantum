"""A v123 congelada responde às atividades do Módulo 1. Uso: python3 avaliar.py UNIDADES.json SAIDA.json"""
import importlib.util
import json
import os
import random
import sys
from math import comb

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..'))
import teia1220  # noqa: E402
import teia1230  # noqa: E402
from teia1200 import palavras  # noqa: E402

_e = importlib.util.spec_from_file_location('v122', os.path.join(AQUI, '..', 'auditoria122', 'avaliar.py'))
V122 = importlib.util.module_from_spec(_e)
_e.loader.exec_module(V122)

ABSOLUTAS = set(palavras('só sempre nunca todo toda todos todas nenhum nenhuma qualquer apenas jamais tudo nada '
                         'impossível certeza'))
REGRAS = ('longa', 'curta', 'repete', 'sem_absoluta')


def questoes(u):
    """[(código, tipo, pergunta, opções, índice da certa, é sondagem)]"""
    saida = []

    def por(codigo, it, ops, tipo, sondagem=False):
        saida.append((codigo, tipo, it['texto'], [o[1] for o in ops],
                      [o[0] for o in ops].index(it['certo']), sondagem))
    for k in ('um', 'dois'):
        por('sondagem/' + k, u['sondagem'][k], u['sondagem'][k]['opcoes'], 'tres', True)
    extra = u.get('aprofundamento') or []
    for p in u['passos'] + (extra if isinstance(extra, list) else [extra]):
        for it in p.get('itens', []) + [i for b in p.get('blocos', []) for i in b.get('itens', [])]:
            if 'certo' in it:
                ops = it.get('opcoes') or p['opcoes']
                por(p['id'] + '/' + it['id'], it, ops,
                    'rotulo' if not it.get('opcoes') else 'dois' if len(ops) == 2 else 'tres')
    return saida


def estudar(u):
    e = teia1220.Estudante()
    for p in u['passos']:
        e.ler(V122.textos_de({k: p[k] for k in ('objetivo', 'instrucao') if k in p}, []), atual=True)
        for b in p.get('blocos', []) + p.get('consulta', []):
            e.ler(V122.textos_de(b, []), atual=True)
    return e


def responder(m, tipo, unidade, q, ops, aula):
    if unidade == 'M01.U01' and (tipo == 'rotulo' or len(ops) == 2):
        return m.classificar(q, ops)
    return m.responder(q, ops, aula)


def fazer(m, u):
    aula, vazia, linhas = estudar(u), teia1220.Estudante(), []
    for codigo, tipo, q, ops, certo, sondagem in questoes(u):
        e = vazia if sondagem else aula
        i, folga, sabe = responder(m, tipo, u['codigo'], q, ops, None if sondagem else aula)
        n = [len(o) for o in ops]
        a = [sum(p in ABSOLUTAS for p in palavras(o)) for o in ops]
        linhas.append(dict(unidade=u['codigo'], codigo=codigo, tipo=tipo, n=len(ops), certo=certo, teia=i,
                           sabe=int(sabe), folga=round(folga, 3), sem_ler=responder(m, tipo, u['codigo'], q, ops, None)[0],
                           v122=e.responder(q, ops)[0] if e.memoria else 0, longa=n.index(max(n)), curta=n.index(min(n)),
                           repete=V122.repeticao(e, q, ops), sem_absoluta=a.index(min(a))))
    return linhas


def certas(ls, k):
    return sum(x[k] == x['certo'] for x in ls)


def p_acaso(ls, k, vezes=20000):
    s, c = random.Random(1), certas(ls, k)
    return sum(sum(s.random() < 1 / x['n'] for x in ls) >= c for _ in range(vezes)) / vezes


def p_par(ls, a, b):
    mais = sum(x[a] == x['certo'] != x[b] for x in ls)
    menos = sum(x[b] == x['certo'] != x[a] for x in ls)
    t = mais + menos
    return mais, menos, sum(comb(t, k) for k in range(mais, t + 1)) / 2 ** t


def resumo(ls):
    s = [x for x in ls if x['sabe']]
    r = dict(n=len(ls), acaso=round(sum(1 / x['n'] for x in ls), 1))
    r.update({k: certas(ls, k) for k in ('teia', 'sem_ler', 'v122') + REGRAS})
    r.update(diz_saber=len(s), certas_sabendo=certas(s, 'teia'))
    return r


def main(arq, saida):
    m = teia1230.Aluna.abrir(os.path.join(AQUI, '..', 'auditoria123', 'modelo.gz'))
    ls = [x for u in json.load(open(arq, encoding='utf-8')) for x in fazer(m, u)]
    novas = [x for x in ls if x['unidade'] != 'M01.U01']
    r = {'U02-U08': resumo(novas), 'U04-U08': resumo([x for x in novas if x['unidade'] > 'M01.U03'])}
    for t in ('tres', 'rotulo', 'dois'):
        r['U02-U08 ' + t] = resumo([x for x in novas if x['tipo'] == t])
    for u in sorted({x['unidade'] for x in ls}):
        r[u] = resumo([x for x in ls if x['unidade'] == u])
        r[u + ' tres'] = resumo([x for x in ls if x['unidade'] == u and x['tipo'] == 'tres'])
    melhor = max(REGRAS, key=lambda k: certas(novas, k))
    r['criterio'] = dict(p_acaso=p_acaso(novas, 'teia'), melhor_regra=melhor, contra_melhor=p_par(novas, 'teia', melhor))
    json.dump(dict(resumo=r, linhas=ls), open(saida, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k, v in r.items():
        print(k, json.dumps(v))


if __name__ == '__main__':
    main(*sys.argv[1:])
