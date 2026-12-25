"""Uso: python3 avaliar.py UNIDADES.json PASTA(tr.json, RESERVA.json) SAIDA.json"""
import importlib.util
import json
import os
import statistics
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..'))
import teia1230  # noqa: E402
import teia1290 as T  # noqa: E402

_e = importlib.util.spec_from_file_location('aulas', os.path.join(AQUI, '..', 'provas_aulas', 'avaliar.py'))
AULAS = importlib.util.module_from_spec(_e)
_e.loader.exec_module(AULAS)


def exercicio(d):
    if d['tipo'] == 'outra_causa':
        ops = sorted([d['outras_causas'][0], d['nao_serve']])
        return dict(tipo=d['tipo'], grupo=d['grupo'], cena=d['cena'], detalhe=d['detalhe'], opcoes=ops,
                    certa=ops.index(d['outras_causas'][0]))
    ops = ROTULOS[d['tipo']]
    return dict(tipo=d['tipo'], grupo=d['grupo'], situacao=d['situacao'], frase=d['frase'], opcoes=ops,
                certa=ops.index(d['resposta']))


ROTULOS = {}


def ms(f, *a):
    t = time.perf_counter()
    r = f(*a)
    return r, 1000 * (time.perf_counter() - t)


def main(unidades, pasta, saida):
    treino, reserva = (json.load(open(os.path.join(pasta, f), encoding='utf-8')) for f in ('tr.json', 'RESERVA.json'))
    for G in treino:
        for d in G:
            if 'resposta' in d:
                ROTULOS[d['tipo']] = sorted(set(ROTULOS.get(d['tipo'], [])) | {d['resposta']})
    velha = teia1230.Aluna.abrir(os.path.join(AQUI, '..', 'auditoria123', 'modelo.gz'))
    a = T.Aluna(velha.gramatica, T.Vetores.abrir(os.path.join(AQUI, 'vetores.gz')))
    por_unidade, tudo, rever, aprender_ms, responder_ms = {}, [], [], [], []

    def corrigir(e):
        aprender_ms.append(ms(a.aprender, e)[1])

    questoes = []
    for u in sorted(json.load(open(unidades, encoding='utf-8')), key=lambda u: u['codigo']):
        n = int(u['codigo'][-1])
        r = por_unidade[u['codigo']] = dict(aula=0, n_aula=0, pares=0, itens=0, n_itens=0, revisao=0, n_revisao=len(rever))
        r['revisao'] = sum(a.responder(e)[0] == e['certa'] for e in rever)
        rever = []
        for codigo, tipo, q, ops, certo, _ in AULAS.questoes(u):
            e = dict(tipo='aula', grupo=u['codigo'] + codigo, pergunta=q, opcoes=ops, certa=certo)
            ok = a.responder(e)[0] == certo
            r['aula'] += ok
            r['n_aula'] += 1
            rever += [] if ok else [e]
            questoes.append(e)
            corrigir(e)
        for G in [G for G in treino if G[0]['u'] == n]:
            es = [exercicio(d) for d in G]
            oks = [a.responder(e)[0] == e['certa'] for e in es]
            r['itens'] += sum(oks)
            r['n_itens'] += len(oks)
            r['pares'] += all(oks)
            rever += [e for e, ok in zip(es, oks) if not ok]
            for e in es:
                corrigir(e)
            tudo += es
    a.conferir_o_que_sabe(tudo)
    memoria = sum(a.responder(e)[0] == e['certa'] for e in questoes)
    linhas = []
    for G in reserva:
        for d in G:
            e = exercicio(d)
            (i, folga, sabe), t = ms(a.responder, e)
            responder_ms.append(t)
            longa = max((0, 1), key=lambda j: len(e['opcoes'][j])) if 'cena' in e else None
            linhas.append(dict(tipo=e['tipo'], grupo=e['grupo'], certo=int(i == e['certa']), sabe=int(sabe),
                               folga=round(folga, 4), longa=None if longa is None else int(longa == e['certa'])))
    tipos = {}
    for x in linhas:
        t = tipos.setdefault(x['tipo'], dict(n=0, certas=0, sabe=0, certas_sabendo=0, pares=0))
        t['n'] += 1
        t['certas'] += x['certo']
        t['sabe'] += x['sabe']
        t['certas_sabendo'] += x['sabe'] * x['certo']
    pares = {}
    for x in linhas:
        pares.setdefault((x['tipo'], x['grupo']), []).append(x['certo'])
    for (t, _), v in pares.items():
        tipos[t]['pares'] += all(v)
    r = dict(por_unidade=por_unidade, memoria=[memoria, len(questoes)], reserva={
        k: sum(t[k] for t in tipos.values()) for k in ('n', 'certas', 'pares', 'sabe', 'certas_sabendo')},
        tipos=tipos, causa_mais_longa=sum(x['longa'] or 0 for x in linhas), corte=a.corte)
    json.dump(dict(r, linhas=linhas), open(saida, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k, v in r.items():
        print(k, json.dumps(v, ensure_ascii=False))
    print('ms aprender', round(statistics.median(aprender_ms), 1), 'pior', round(max(aprender_ms), 1),
          'responder', round(statistics.median(responder_ms), 1), 'pior', round(max(responder_ms), 1))


if __name__ == '__main__':
    main(*sys.argv[1:])
