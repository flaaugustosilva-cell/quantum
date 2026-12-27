"""Prova da v123. Uso: python3 avaliar.py MODELO.gz UNIDADE.json NOVAS.json SAIDA.json"""
from collections import Counter
import importlib.util
import json
import os
import resource
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..'))
import teia1220  # noqa: E402
import teia1230  # noqa: E402

_e = importlib.util.spec_from_file_location('v122', os.path.join(AQUI, '..', 'auditoria122', 'avaliar.py'))
V122 = importlib.util.module_from_spec(_e)
_e.loader.exec_module(V122)


def linha(m, aula, codigo, q, ops, certo, dois):
    t = time.perf_counter()
    i, folga, sabe = m.classificar(q, ops) if dois else m.responder(q, ops, aula)
    ms = 1000 * (time.perf_counter() - t)
    v122 = aula.responder(q, ops)[0]
    longa = max(range(len(ops)), key=lambda k: len(ops[k]))
    return dict(codigo=codigo, disse=i, certo=certo, folga=round(folga, 3), sabe=int(sabe), ms=round(ms, 2),
                v122=v122, longa=longa, repete=V122.repeticao(aula, q, ops), dois=int(dois))


def resumo(ls):
    s = [x for x in ls if x['sabe']]
    ok = lambda k: sum(x[k] == x['certo'] for x in ls)  # noqa: E731
    return dict(n=len(ls), certas=ok('disse'), sabe=len(s), certas_sabendo=sum(x['disse'] == x['certo'] for x in s),
                v122=ok('v122'), longa=ok('longa'), repete=ok('repete'),
                dois=sum(x['disse'] == x['certo'] for x in ls if x['dois']), n_dois=sum(x['dois'] for x in ls),
                primeiro=ok_primeiro(ls), ms=max((x['ms'] for x in ls), default=0))


def ok_primeiro(ls):
    """Sempre a posição mais comum entre as certas: a melhor regra cega possível."""
    return sum(max(Counter(x['certo'] for x in ls if x['dois'] == d).values(), default=0) for d in (0, 1))


def main(modelo, arq_u, arq_n, saida):
    m = teia1230.Aluna.abrir(modelo)
    u = json.load(open(arq_u, encoding='utf-8'))
    novas = json.load(open(arq_n, encoding='utf-8'))
    aula = teia1220.Estudante()
    for p in u['passos']:
        aula.ler(V122.textos_de({k: p[k] for k in ('objetivo', 'instrucao') if k in p}, []), atual=True)
        for b in p.get('blocos', []) + p.get('consulta', []):
            aula.ler(V122.textos_de(b, []), atual=True)
    r = {'novas': [], 'diagnostico_novo': [], 'unidade': []}
    for n, x in enumerate(novas):
        onde = 'novas' if x['arq'] == 'percursos' else 'diagnostico_novo'
        r[onde].append(linha(m, aula, f'n{n:02d}', x['q'], x['ops'], x['c'], len(x['ops']) == 2))
    for p in u['passos']:
        for it in p.get('itens', []) + [i for b in p.get('blocos', []) for i in b.get('itens', [])]:
            if 'certo' in it:
                ops = it.get('opcoes') or p['opcoes']
                r['unidade'].append(linha(m, aula, p['id'] + '/' + it['id'], it['texto'], [o[1] for o in ops],
                                          [o[0] for o in ops].index(it['certo']), len(ops) == 2))
    r['resumo'] = {k: resumo(v) for k, v in r.items()}
    r['bytes'] = os.path.getsize(modelo)
    json.dump(r, open(saida, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k, v in r['resumo'].items():
        print(k, json.dumps(v))
    print('bytes', r['bytes'], 'memória MB', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024)


if __name__ == '__main__':
    main(*sys.argv[1:])
