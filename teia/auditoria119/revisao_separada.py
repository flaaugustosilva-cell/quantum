"""Recontagem separada da v119: refaz fidelidade e médias a partir das frases gravadas e do texto público.

Em teia/: python -B auditoria119/revisao_separada.py
"""
import gzip
import json
from pathlib import Path
import re

AQUI = Path(__file__).resolve().parent
with gzip.open(AQUI / 'bruto.json.gz', 'rt', encoding='utf-8') as arq:
    d = json.load(arq)
for idioma, linhas in d['linhas'].items():
    with gzip.open(AQUI.parent / 'textos_publicos' / f'massive-{idioma}.tsv.gz', 'rt', encoding='utf-8') as arq:
        frases = [x.rstrip('\n').split('\t')[2].lower() for x in arq if x.startswith('test\t')]
    fieis = 0
    for (_, _, ditas, _), original in zip(linhas, frases):
        detalhes = [' '.join(t.split()) for t in re.findall(r'\[[^:\]]+ : ([^\]]*)\]', original)]
        fieis += all(f' {t} ' in f" {ditas['v119']} " for t in detalhes)
    com = [n for _, _, _, n in linhas if 'sorteio' in n]
    print(f'{idioma}: fiéis {fieis} de {len(frases)}')
    for quem in ('pessoa', 'v119', 'sorteio', 'mais_comum'):
        m = [100 * sum(n[quem][k] for n in com) / len(com) for k in (0, 1, 3)]
        ok = all(abs(a - 100 * d['resumo'][idioma]['com_molde'][quem][k]) < .01 for a, k in zip(m, (0, 1, 3)))
        print(f'  {quem:11s} parecida {m[0]:.1f}  entendida {m[1]:.1f}  palavra particular {m[2]:.1f}  confere: {ok}')
