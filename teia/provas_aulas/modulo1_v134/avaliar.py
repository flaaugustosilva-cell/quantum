"""A v134 faz as atividades do Módulo 1. Uso: python3 avaliar.py UNIDADES.json SAIDA.json (UNIDADES vem do ../extrair.js)"""
import importlib.util
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
TEIA = os.path.join(AQUI, '..', '..')
sys.path.insert(0, TEIA)
_e = importlib.util.spec_from_file_location('v123aulas', os.path.join(AQUI, '..', 'avaliar.py'))
V123 = importlib.util.module_from_spec(_e)
_e.loader.exec_module(V123)

# A TEIA como está no ramo do QUANTUM (`teia_resposta.py`): recebe outra estante de textos e nada mais.
sys.path.insert(0, os.environ['QUANTUM_TEIA'])
import teia_aulas  # noqa: E402
import teia_resposta  # noqa: E402


def lidos(u):
    """[(unidade, tipo, título, texto)] que a TEIA lê: sem dica, explicação, exemplo ou gabarito."""
    saida = [(u['codigo'], 'glossario', t[:1].upper() + t[1:], x) for t, x in u['termos'].items()]
    for p in u['passos']:
        for b in p.get('blocos', []) + p.get('consulta', []):
            texto = b.get('texto') or []
            texto = ' '.join([texto] if isinstance(texto, str) else [t for t in texto if isinstance(t, str)]).replace('**', '')
            if texto:
                saida.append((u['codigo'], 'ponto', '', texto))
    return saida


def abrir(trechos):
    teia_aulas.TRECHOS = tuple(trechos)
    aulas = teia_resposta.Aulas()
    aulas._abrir()
    return aulas


def marcar(aulas, pergunta, opcoes):
    a, notas = aulas._abertas, []
    for o in opcoes:
        lista = a.sinais(pergunta + ' ' + o)
        notas.append(max((a.nota(s) for _, s in lista), default=float('-inf')))
    return notas.index(max(notas))


def campos(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ('campos', 'camposDepois'):
                yield from (c['rotulo'] for c in v)
            else:
                yield from campos(v)
    elif isinstance(o, list):
        for v in o:
            yield from campos(v)


def main(arq, saida):
    unidades = json.load(open(arq, encoding='utf-8'))
    antes = {(x['unidade'], x['codigo']): x for x in json.load(open(os.path.join(AQUI, '..', 'bruto.json'), encoding='utf-8'))['linhas']}
    linhas, tudo = [], []
    for u in unidades:
        trechos = lidos(u)
        tudo += trechos
        aulas, estudo = abrir(trechos), V123.estudar(u)
        for codigo, tipo, q, ops, certo, _ in V123.questoes(u):
            n = [len(o) for o in ops]
            a = [sum(p in V123.ABSOLUTAS for p in V123.palavras(o)) for o in ops]
            velha = antes.get((u['codigo'], codigo))
            linhas.append(dict(unidade=u['codigo'], codigo=codigo, tipo=tipo, n=len(ops), certo=certo, teia=marcar(aulas, q, ops),
                               v123=velha['teia'] if velha and velha['certo'] == certo else None, longa=n.index(max(n)),
                               curta=n.index(min(n)), repete=V123.V122.repeticao(estudo, q, ops), sem_absoluta=a.index(min(a))))

    def resumo(ls):
        r = dict(n=len(ls), acaso=round(sum(1 / x['n'] for x in ls), 1))
        r.update({k: V123.certas(ls, k) for k in ('teia', 'v123') + V123.REGRAS})
        return r
    novas = [x for x in linhas if x['unidade'] != 'M01.U01']
    r = {'U01-U08': resumo(linhas), 'U02-U08': resumo(novas)}
    r.update({'U02-U08 ' + t: resumo([x for x in novas if x['tipo'] == t]) for t in ('tres', 'rotulo', 'dois')})
    r.update({u['codigo']: resumo([x for x in linhas if x['unidade'] == u['codigo']]) for u in unidades})
    melhor = max(V123.REGRAS, key=lambda k: V123.certas(novas, k))
    r['criterio'] = dict(p_acaso=V123.p_acaso(novas, 'teia'), melhor_regra=melhor, contra_melhor=V123.p_par(novas, 'teia', melhor))

    aulas, termos, escritas = abrir(tudo), [], []
    for u in unidades:
        for t in u['termos']:
            for molde in ('O que é {}?', 'Me explica o que quer dizer {}'):
                x = aulas.responder(molde.format(t))
                termos.append(dict(unidade=u['codigo'], pergunta=molde.format(t), certa=bool(x) and x['titulo'].lower() == t.lower(),
                                   mostrou=x and x['titulo']))
        for q in campos(u):
            x = aulas.responder(q)
            escritas.append(dict(unidade=u['codigo'], pergunta=q, mostrou=x and (x['titulo'] + ': ' + x['texto'])))
        r[u['codigo']]['termos'] = '%d de %d' % (sum(x['certa'] for x in termos if x['unidade'] == u['codigo']),
                                                 sum(x['unidade'] == u['codigo'] for x in termos))
    r['termos'] = dict(n=len(termos), certas=sum(x['certa'] for x in termos), erradas=sum(bool(x['mostrou']) and not x['certa'] for x in termos))
    r['escritas'] = dict(n=len(escritas), falou=sum(bool(x['mostrou']) for x in escritas))
    json.dump(dict(resumo=r, linhas=linhas, termos=termos, escritas=escritas), open(saida, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k, v in r.items():
        print(k, json.dumps(v))


if __name__ == '__main__':
    main(*sys.argv[1:])
