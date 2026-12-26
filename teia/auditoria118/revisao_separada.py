"""Recontagem separada da v118: refaz as médias a partir das simulações gravadas, sem avaliar.py.

Em teia/: python -B auditoria118/revisao_separada.py
"""
import json
from pathlib import Path

d = json.loads((Path(__file__).resolve().parent / 'bruto.json').read_text(encoding='utf-8'))
for idioma in d['resumo']:
    print(idioma)
    for modo in d['resumo'][idioma]['prova']:
        ls = [x for x in d['linhas'] if x['idioma'] == idioma and x['modo'] == modo]
        m = [sum(x['prova'][k] for x in ls) / len(ls) for k in range(3)]
        ok = all(abs(a - b) < 1e-12 for a, b in zip(m, d['resumo'][idioma]['prova'][modo]))
        print(f'  {modo:15s} todas {100 * m[0]:.1f}  antigas {100 * m[1]:.1f}  novas {100 * m[2]:.1f}  n={len(ls)}  confere: {ok}')
