"""Prova do segundo candidato da v120. Precisa das frases preparadas, que não ficam no repositório.

Em teia/: python -B auditoria120/avaliar2.py FRASES2.json > auditoria120/bruto2.json
A saída só tem códigos, tipos e números.
"""
import json
from multiprocessing import Pool
from pathlib import Path
import platform
import random
import re
from statistics import median, quantiles
import sys
import tempfile
from time import perf_counter
import tracemalloc

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI.parent), str(AQUI.parent / 'auditoria116')]
import estruturas as E  # noqa: E402
import teia1160 as V116  # noqa: E402
import teia1200 as T  # noqa: E402

ERRO_PEDIDO = .10
ROTULOS = {c: y for n in ('rotulos.json', 'rotulos2.json')
           for c, y in json.loads((AQUI / n).read_text(encoding='utf-8')).items()}
RECEITA116 = json.loads((AQUI.parent / 'auditoria116/ciclo.json').read_text(encoding='utf-8'))['receita']


def ler(caminho):
    dados = json.loads(Path(caminho).read_text(encoding='utf-8'))
    return [[(d['codigo'], d['texto'], ROTULOS[d['codigo']]) for d in dados if d['parte'] == p]
            for p in ('treino', 'prova')]


def regra_a_mao(frase):
    ps = T.palavras(frase)
    if '?' in frase or (ps and re.match(r'(o que|qual|quais|quant|como|por que|porque|quem|quando|onde)', ' '.join(ps))):
        return 'trabalho' if {'voce', 'app', 'projeto', 'quantum', 'ia', 'pc'} & set(ps) else 'perguntar'
    if {'pode', 'vamos', 'siga', 'seguir', 'registra'} & set(ps[:2]):
        return 'seguir'
    if {'corrija', 'melhore', 'retire', 'transforme', 'deixe', 'organize', 'adicione', 'mude'} & set(ps):
        return 'mudar'
    if {'crie', 'faca', 'monte', 'quero', 'gere', 'responda', 'me'} & set(ps[:3]):
        return 'criar'
    return 'contar'


def rodar(tarefa):
    nome, treino, prova = tarefa
    pares = [(f, y) for _, f, y in treino]
    if nome == 'v120':
        t = perf_counter()
        m = T.treinar(pares, ERRO_PEDIDO, T.RECEITA2)
        segundos = perf_counter() - t
        saida, tempos = [], []
        for _, f, _y in prova:
            t = perf_counter()
            y, c = m.decidir(f)
            tempos.append((perf_counter() - t) * 1e3)
            saida.append([y, c > m.limite])
        with tempfile.TemporaryDirectory() as pasta:
            arq = Path(pasta) / 'm.gz'
            m.salvar(arq)
            disco = arq.stat().st_size
            tracemalloc.start()
            salvo = T.Modelo.abrir(arq)
            memoria = tracemalloc.get_traced_memory()[1]
            tracemalloc.stop()
            igual = all(salvo.interpretar(f) == m.interpretar(f) for _, f, _y in prova)
        return nome, dict(respostas=saida, treino_s=segundos, resposta_ms_p50=median(tempos),
                          resposta_ms_p95=quantiles(tempos, n=20)[-1], pesos=m.tamanho(),
                          disco_bytes=disco, memoria_bytes=memoria, salvo_igual=igual)
    if nome == 'v116':
        m = V116.Modelo(pares, RECEITA116)
        return nome, [m.decidir(f)[0] for _, f, _y in prova]
    if nome == 'bayes':
        d = E.bayes(pares)
        r = [d(f) for _, f, _y in prova]
        return nome, [x[0] if isinstance(x, tuple) else x for x in r]
    if nome == 'embaralhado':
        ys = [y for _, y in pares]
        random.Random(120).shuffle(ys)
        pares = [(f, y) for (f, _), y in zip(pares, ys)]
    else:
        pares = random.Random(120).sample(pares, int(nome))
    m = T.Modelo(pares, T.RECEITA2)
    return nome, [m.decidir(f)[0] for _, f, _y in prova]


def intervalo(valores, semente=120, vezes=2000):
    r, n = random.Random(semente), len(valores)
    b = sorted(sum(r.choices(valores, k=n)) / n for _ in range(vezes))
    return [sum(valores) / n, b[int(.025 * vezes)], b[int(.975 * vezes) - 1]]


def main():
    treino, prova = ler(sys.argv[1])
    nomes = ['v120', 'v116', 'bayes', 'embaralhado', '300', '600', '900']
    with Pool(4) as p:
        r = dict(p.map(rodar, [(n, treino, prova) for n in nomes], chunksize=1))
    r['regra'] = [regra_a_mao(f) for _, f, _y in prova]
    certos = [y for *_, y in prova]
    r['sempre_perguntar'] = ['perguntar'] * len(prova)
    v = r.pop('v120')
    r['v120'] = [y for y, _ in v['respostas']]
    ok = {n: [int(a == b) for a, b in zip(r[n], certos)] for n in r}
    dadas = [o for o, (_, sabe) in zip(ok['v120'], v['respostas']) if sabe]
    acerto = {n: intervalo(ok[n]) for n in ok}
    dif = {n: intervalo([a - b for a, b in zip(ok['v120'], ok[n])]) for n in ('v116', 'bayes', 'regra')}
    equilibrado = {n: sum(sum(o for o, y in zip(ok[n], certos) if y == t) / certos.count(t) for t in T.TIPOS)
                   / len(T.TIPOS) for n in ok}
    erro, cobertura = 1 - sum(dadas) / max(1, len(dadas)), len(dadas) / len(prova)
    portoes = {
        '1_acerto': acerto['v120'][1] >= .65,
        '2_diferencas': all(d[1] > 0 for d in dif.values()),
        '3_nao_sei': erro <= .15 and cobertura >= .40,
        '4_controle': acerto['embaralhado'][0] <= .35,
        '5_custo': v['resposta_ms_p95'] <= 5 and v['treino_s'] <= 30 and v['disco_bytes'] <= 1e6
        and v['memoria_bytes'] <= 64e6,
        '6_salvo_igual': v['salvo_igual']}
    print(json.dumps(dict(
        treino=len(treino), prova=len(prova), acerto=acerto, equilibrado=equilibrado, diferencas=dif, erro_nas_dadas=erro, cobertura=cobertura,
        portoes=portoes, custo={k: x for k, x in v.items() if k != 'respostas'}, python=platform.python_version(),
        linhas=[dict(codigo=c, certo=y, sabe=v['respostas'][i][1], **{n: r[n][i] for n in r})
                for i, (c, _, y) in enumerate(prova)]), ensure_ascii=False, indent=0))


if __name__ == '__main__':
    main()
