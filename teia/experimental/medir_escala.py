"""Experimento Linux com as mesmas consultas e base para cada processo medido."""
import argparse
import json
import platform
import resource
import sqlite3
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from teia500 import Teia as V50
from teia600 import Teia as V60


def preparar(caminho, n):
    t = V50(caminho)
    try:
        with t.db:
            t.db.execute("""
                WITH RECURSIVE seq(i) AS (
                    SELECT 1 UNION ALL SELECT i+1 FROM seq WHERE i<?
                )
                INSERT INTO conceito SELECT i,'no'||i FROM seq
                """, (n,))
            for salto, r in ((1, 'influencia'), (13, 'influencia'),
                             (97, 'inibe'), (211, 'influencia')):
                t.db.execute("""
                    INSERT INTO fato SELECT 1+((id-1+?)%?),?,id,1,1 FROM conceito
                    """, (salto, n, r))
            t.db.execute("INSERT INTO fato VALUES (1,'possui',2,1,1)")
    finally:
        t.close()


def rss_mib():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024


def medir(caminho, modo, biblioteca, repeticoes):
    classe = V60 if modo == 'v60' else V50
    rss_inicial = rss_mib()
    t = classe(caminho)
    pergunta = ('no1 possui no2 e no2 influencia no1 e no14 influencia no1 '
               'e no98 inibe no1?')
    if modo == 'v60':
        def consulta():
            return t.pesquisar(pergunta)
    else:
        trabalhadores = int(modo[-1])
        def consulta():
            return t.ciclo(pergunta, biblioteca=biblioteca, trabalhadores=trabalhadores)
    try:
        amostras = []
        for _ in range(repeticoes + 1):
            inicio = time.perf_counter_ns()
            r = consulta()
            amostras.append((time.perf_counter_ns() - inicio) / 1e6)
        assert r['semantica']['valor'] == 1, r
        saida = {'fria_ms': amostras[0], 'quentes_ms': amostras[1:],
                 'mediana_quente_ms': statistics.median(amostras[1:]),
                 'rss_inicial_mib': rss_inicial, 'pico_rss_mib': rss_mib(),
                 'valores_logicos': [[x['mensagem']['valor'] for x in g]
                                     for g in r['semantica']['grupos']]}
        if modo == 'v60':
            saida['selecao'] = r['selecao']
        else:
            saida['snapshot_bytes'] = t._snapshot.bytes_dados
            saida['contexto'] = r['contexto']
        return saida
    finally:
        t.close()


def cpu():
    with open('/proc/cpuinfo', encoding='utf-8') as arquivo:
        return next((l.partition(':')[2].strip() for l in arquivo
                     if l.startswith('model name')), platform.machine())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('biblioteca', type=Path)
    p.add_argument('--nos', type=int, nargs='+', default=(1000, 100_000, 1_000_000))
    p.add_argument('--repeticoes', type=int, default=11)
    p.add_argument('--medir', nargs=2, metavar=('BANCO', 'MODO'))
    args = p.parse_args()
    biblioteca = str(args.biblioteca.resolve())
    if args.medir:
        print(json.dumps(medir(*args.medir, biblioteca, args.repeticoes), ensure_ascii=False))
        return
    resultados = []
    for n in args.nos:
        if not 212 <= n <= 1_000_000:
            p.error('Use entre 212 e 1.000.000 nós')
        with tempfile.TemporaryDirectory(dir=RAIZ) as pasta:
            caminho = str(Path(pasta) / 'escala.db')
            preparar(caminho, n)
            for modo in ('v60', 'v50-C1', 'v50-C4'):
                saida = subprocess.check_output(
                    [sys.executable, '-B', '-S', __file__, biblioteca, '--medir',
                     caminho, modo, '--repeticoes', str(args.repeticoes)],
                    encoding='utf-8')
                r = json.loads(saida)
                resultados.append({'modo': modo, 'nos': n, 'arestas_ativacao': n * 4,
                                   'banco_bytes': Path(caminho).stat().st_size, **r})
    print(json.dumps({'ambiente': {'plataforma': platform.platform(), 'cpu': cpu(),
                                   'python': platform.python_version(),
                                   'sqlite': sqlite3.sqlite_version},
                      'resultados': resultados}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
