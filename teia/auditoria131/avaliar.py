"""Prova da v131. Uso: PYTHONHASHSEED=1 python -B avaliar.py prova.json saida.json. Mostra só totais."""
from collections import Counter
import hashlib
import json
import math
import pathlib
import sys
import time

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
from teia1310 import Leitor, LISOS, Trecho, frases

PROVA = 'd82e29f2620fd2e83b942f490b215cd77bddd9d6df3e0b85c9cd1eeee826f20c'


def regra_simples(m, pergunta, texto):
    """BM25 com a mesma raridade das palavras: a frase com mais palavras raras da pergunta."""
    q = [r for r in Trecho(pergunta).conta if r not in LISOS] or list(Trecho(pergunta).conta)
    fs = [Trecho(texto[i:j]).conta for i, j in frases(texto)]
    media = sum(sum(f.values()) for f in fs) / len(fs)
    notas = [sum(m.peso(r) * f[r] * 2.2 / (f[r] + 1.2 * (.25 + .75 * sum(f.values()) / media)) for r in q if f[r]) for f in fs]
    return notas.index(max(notas))


def principal(prova, saida):
    bruto = pathlib.Path(prova).read_bytes()
    assert hashlib.sha256(bruto).hexdigest() == PROVA, 'a prova mudou'
    prova, m, r, tempos = json.loads(bruto), Leitor.abrir(AQUI / 'modelo.json.gz'), {}, []
    for origem in ('faquad', 'squad-pt'):
        c = Counter()
        for q in prova['com_resposta']:
            if q['origem'] == origem:
                t = time.perf_counter()
                dito = m.responder(q['pergunta'], q['texto'])
                tempos.append(time.perf_counter() - t)
                simples = regra_simples(m, q['pergunta'], q['texto']) == q['certa']
                c['perguntas'] += 1
                c['v131'] += dito == q['certa']
                c['nao_sei'] += dito is None
                c['simples'] += simples
                c['so_v131'] += dito == q['certa'] and not simples
                c['so_simples'] += simples and dito != q['certa']
        for q in prova['sem_resposta']:
            if q['origem'] == origem:
                c['sem_resposta'] += 1
                c['calou_certo'] += m.responder(q['pergunta'], q['texto']) is None
        r[origem] = dict(c)
    s, f = r['squad-pt'], r['faquad']
    p95 = sorted(tempos)[int(.95 * len(tempos))] * 1000
    tamanho = (AQUI / 'modelo.json.gz').stat().st_size
    portoes = {
        '1 squad: 5 pontos acima da regra simples': (s['v131'] - s['simples']) / s['perguntas'] >= .05 - 1e-9,
        '2 faquad: nao perde da regra simples': f['v131'] >= f['simples'],
        '3 nao sei em 80% sem resposta': (s['calou_certo'] + f['calou_certo']) / (s['sem_resposta'] + f['sem_resposta']) >= .8,
        '4 ate 2 MB e 20 ms': tamanho <= 2_000_000 and p95 <= 20,
    }
    n = s['so_v131'] + s['so_simples']
    r['squad-pt']['margem_erro_pontos'] = round(196 * math.sqrt(n) / s['perguntas'], 1)
    r.update(portoes=portoes, bytes=tamanho)
    pathlib.Path(saida).write_text(json.dumps(r, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(json.dumps(r, ensure_ascii=False, indent=1), 'p95 ms', round(p95, 1))


if __name__ == '__main__':
    principal(*sys.argv[1:3])
