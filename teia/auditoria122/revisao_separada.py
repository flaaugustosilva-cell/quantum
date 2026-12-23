"""Reconta a prova da v122 direto do gabarito. Uso: revisao_separada.py UNIDADE.json"""
import json
import os
import sys

aqui = os.path.dirname(os.path.abspath(__file__))
bruto = json.load(open(os.path.join(aqui, 'bruto.json'), encoding='utf-8'))
gab = {}
for p in json.load(open(sys.argv[1], encoding='utf-8'))['passos']:
    for it in p.get('itens', []) + [i for b in p.get('blocos', []) for i in b.get('itens', [])]:
        if 'certo' in it:
            gab[p['id'] + '/' + it['id']] = [o[0] for o in it.get('opcoes') or p['opcoes']].index(it['certo'])
for nome, r in bruto.items():
    assert {l[0] for l in r['unidade']} == set(gab)
    certas = [l[0] for l in r['unidade'] if l[1] == gab[l[0]]]
    print(nome, len(certas), 'de', len(gab), certas)
