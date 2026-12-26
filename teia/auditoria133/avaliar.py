"""Prova da v133. Uso: PYTHONHASHSEED=1 python -B avaliar.py prova.json saida.json. Mostra só totais."""
import hashlib
import json
from multiprocessing import Pool
import pathlib
import sys
import time

from comum import AQUI, MODELO, encher, medir

PROVA = 'ac03af94dedc984d7e3a119f0d27dde9cd5e2a28124230dedab00bbc72fa2583'


def parte(x):
    return medir(*x)


def principal(prova, saida):
    bruto = pathlib.Path(prova).read_bytes()
    assert hashlib.sha256(bruto).hexdigest() == PROVA, 'a prova mudou'
    prova, p, r = json.loads(bruto), json.loads((AQUI / 'pesos.json').read_text()), {}
    casos = [(o, ({'textos': v['textos'], 'questoes': v['questoes'][i:i + 350]}, p['pesos'], p['certeza'], p['moldura']))
             for o, v in prova.items() for i in range(0, len(v['questoes']), 350)]
    with Pool(3) as grupo:
        for (origem, _), c in zip(casos, grupo.map(parte, [c for _, c in casos], chunksize=1)):
            for n, x in c.items():
                r.setdefault(origem, {}).setdefault(n, 0)
                r[origem][n] += x
    b, tempos = encher(prova['definicoes'], p['pesos'], p['certeza'], p['moldura']), []
    for q in prova['definicoes']['questoes'][:200]:
        t = time.perf_counter()
        b.responder(q['pergunta'])
        tempos.append(time.perf_counter() - t)
    p95 = sorted(tempos)[189] * 1000
    d, a, s, f = (r[n] for n in ('definicoes', 'aulas', 'squad-pt', 'faquad'))
    segura, certa = d['segura'] + a['segura'], d['segura_certa'] + a['segura_certa']
    tamanho = MODELO.stat().st_size + (AQUI / 'pesos.json').stat().st_size
    r['portoes'] = {
        '1 definicoes: 20 pontos acima da v132': d['v133'] - d['v132'] >= .2 * d['perguntas'],
        '2 aulas: 80% certas e acima da v132': a['v133'] >= .8 * a['perguntas'] and a['v133'] > a['v132'],
        '3 outras perguntas: perde no maximo 1,5 ponto': s['v133'] + f['v133'] >= s['v132'] + f['v132'] - .015 * (s['perguntas'] + f['perguntas']),
        '4 com seguranca: 90% certas e responde a 70%': certa >= .9 * segura and segura >= .7 * (d['perguntas'] + a['perguntas']),
        '5 cala em 80% sem o assunto': d['sem_texto_calou'] >= .8 * d['perguntas'],
        '6 ate 2 MB e 100 ms': tamanho <= 2_000_000 and p95 <= 100,
    }
    r['bytes'] = tamanho
    pathlib.Path(saida).write_text(json.dumps(r, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(json.dumps(r, ensure_ascii=False, indent=1), 'p95 ms', round(p95, 1))


if __name__ == '__main__':
    principal(*sys.argv[1:3])
