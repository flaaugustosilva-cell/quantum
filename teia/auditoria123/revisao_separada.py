"""Reconta as provas A e C a partir de prova-a.json e B a partir da unidade. Uso: revisao_separada.py UNIDADE.json"""
import json
import os
import sys

aqui = os.path.dirname(os.path.abspath(__file__))
abre = lambda n: json.load(open(os.path.join(aqui, n), encoding='utf-8'))  # noqa: E731
gab = {f'n{i:02d}': x['c'] for i, x in enumerate(abre('prova-a.json'))}
for p in json.load(open(sys.argv[1], encoding='utf-8'))['passos']:
    for it in p.get('itens', []) + [i for b in p.get('blocos', []) for i in b.get('itens', [])]:
        if 'certo' in it:
            gab[p['id'] + '/' + it['id']] = [o[0] for o in it.get('opcoes') or p['opcoes']].index(it['certo'])
for nome in ('bruto.json', 'bruto-sem-parecidos.json'):
    b = abre(nome)
    print(nome, {k: '%d de %d' % (sum(gab[x['codigo']] == x['disse'] for x in b[k]), len(b[k]))
                 for k in ('novas', 'diagnostico_novo', 'unidade')},
          'erros', [x['codigo'] for k in ('novas', 'diagnostico_novo', 'unidade') for x in b[k] if gab[x['codigo']] != x['disse']])
