"""Medição pedida pela revisão externa (T1 e T2). Em teia/: python -B auditoria123/pista.py"""
import json
from pathlib import Path
import re
import sys

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
from teia1230 import Aluna, citado  # noqa: E402

PISTA = re.compile(r'\b(?:porque|então|logo|por isso|deve|acho|provavelmente)\b', re.I)
m = Aluna.abrir(AQUI / 'modelo.gz')
frases = [x.split('|', 1) for x in (AQUI / 'pares-da-pista.txt').read_text(encoding='utf-8').splitlines() if x and x[0] != '#']
r = {}
for t in 'cd':
    fs = [f for k, f in frases if k == t]
    r[t] = dict(total=len(fs), v123=sum((m.percebido(citado(f) if t == 'c' else f) > 0) == (t == 'd') for f in fs),
                regra_da_palavra=sum(bool(PISTA.search(f)) == (t == 'c') for f in fs))
aula = (AQUI.parent.parent / 'universidade/conteudo/percursos/M01.U01.js').read_text(encoding='utf-8')
prova = [i for i in json.loads((AQUI / 'prova-a.json').read_text(encoding='utf-8')) if i['arq'] == 'percursos']
r['prova_a'] = dict(itens=len(prova), enunciado_na_aula_do_ramo=sum(json.dumps(i['q'], ensure_ascii=False)[1:-1] in aula for i in prova))
print(json.dumps(r, ensure_ascii=False, indent=1))
