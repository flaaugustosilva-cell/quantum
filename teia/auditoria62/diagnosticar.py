"""Reconta causas históricas e exercita os três estados da API v62."""
import json
import sys
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from teia620 import Teia


def causas():
    r = json.loads((RAIZ / 'auditoria61/bruto-matriz.json').read_text())
    grupos = {}
    for g in r['resultados']:
        if g['modo'] != 'v61':
            continue
        chave = g['topologia'] + ('/sessão' if g['sessao'] else '/reinício')
        c = grupos.setdefault(chave, Counter())
        for a in g['amostras']:
            if a['truncado']:
                causa = 'sessão interrompida' if a['sessao_interrompida'] else 'orçamento'
                c[causa] += 1
                if causa == 'orçamento':
                    assert a['arestas_examinadas'] == 16385
                else:
                    assert a['arestas_examinadas'] == 0
    return grupos


def qualidade():
    t = Teia()
    try:
        t.aprender('porto influencia cais; cais influencia dique; dique influencia canal; '
                   'canal influencia estuário; estuário influencia ilha; ilha possui farol')
        q = 'porto possui farol?'
        saida = []
        for limite, permitir in ((1, False), (1, True), (2, True), (32, False)):
            t.limpar_contexto()
            esperado = t.ciclo(q, rodadas=4)['contexto']
            r = t.pesquisar_contexto(q, rodadas=4, max_arestas=limite, aproximar=permitir,
                                     compactar=False)
            ref = {x['conceito'] for x in esperado}
            atual = {x['conceito'] for x in r['contexto']}
            comum = len(ref & atual)
            saida.append({'orçamento': limite, 'aproximação_permitida': permitir,
                          'referencia': esperado, 'resultado': r,
                          'precisao': comum / len(atual) if atual else None,
                          'revocacao': comum / len(ref),
                          'f1': 2 * comum / (len(ref) + len(atual))})
        return saida
    finally:
        t.close()


if __name__ == '__main__':
    print(json.dumps({'causas_v61': causas(), 'controle_v62': qualidade()},
                     ensure_ascii=False, indent=2))
