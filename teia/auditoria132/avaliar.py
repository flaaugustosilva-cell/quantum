"""Prova da v132. Uso: PYTHONHASHSEED=1 python -B avaliar.py prova.json saida.json. Mostra só totais."""
import hashlib
import json
import math
from multiprocessing import Pool
import pathlib
import sys
import time

from comum import AQUI, MODELO, encher, medir

PROVA = '45f7d8140a55fa152bbdc230ba86b0ad0fe9a8980c2457aba6ef46493958a73c'


def parte(caso):
    textos, questoes, p = caso
    return medir(encher(textos, p['pesos'], p['certeza']), questoes, {t: k for k, t in enumerate(textos)})


def principal(prova, saida):
    bruto = pathlib.Path(prova).read_bytes()
    assert hashlib.sha256(bruto).hexdigest() == PROVA, 'a prova mudou'
    prova, pesos, r = json.loads(bruto), json.loads((AQUI / 'pesos.json').read_text()), {}
    casos = [(o, (v['textos'], v['questoes'][i:i + 350], pesos)) for o, v in prova.items() for i in range(0, len(v['questoes']), 350)]
    with Pool(3) as p:
        for (origem, _), c in zip(casos, p.map(parte, [c for _, c in casos], chunksize=1)):
            for n, x in c.items():
                r.setdefault(origem, {}).setdefault(n, 0)
                r[origem][n] += x
    v = prova['squad-pt']
    b, tempos = encher(v['textos'], pesos['pesos'], pesos['certeza']), []
    for q in v['questoes'][:200]:
        t = time.perf_counter()
        b.responder(q['pergunta'])
        tempos.append(time.perf_counter() - t)
    p95 = sorted(tempos)[189] * 1000
    s, f = r['squad-pt'], r['faquad']
    tamanho = MODELO.stat().st_size + (AQUI / 'pesos.json').stat().st_size
    soma = lambda n: s[n] + f[n]
    r['portoes'] = {
        '1 squad: 5 pontos acima da regra simples': (s['v132'] - s['simples']) / s['perguntas'] >= .05 - 1e-9,
        '2 faquad: nao perde da regra simples': f['v132'] >= f['simples'],
        '3 quando responde com seguranca, 80% certas': soma('segura_certa') >= .8 * soma('segura'),
        '4 cala em 80% sem o texto certo': soma('sem_texto_calou') >= .8 * soma('perguntas'),
        '5 ate 2 MB e 100 ms': tamanho <= 2_000_000 and p95 <= 100,
    }
    r['margem_squad'] = round(196 * math.sqrt(s['so_v132'] + s['so_simples']) / s['perguntas'], 1)
    r['bytes'] = tamanho
    pathlib.Path(saida).write_text(json.dumps(r, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(json.dumps(r, ensure_ascii=False, indent=1), 'p95 ms', round(p95, 1))


if __name__ == '__main__':
    principal(*sys.argv[1:3])
