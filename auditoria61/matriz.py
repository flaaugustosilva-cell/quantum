"""Matriz indexada de topologias e comparação sob contrato comum."""
import argparse
import json
import os
import platform
import random
import resource
import sqlite3
import subprocess
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
from teia500 import Teia as V50
from teia600 import Teia as V60
from teia610 import Teia as V61
from teia620 import Teia as V62

N = 32768
TOPOLOGIAS = ('cadeia', 'anel2', 'anel24', 'aleatorio', 'estrela')
MODOS = ('v50-c1', 'v50-c4', 'v60', 'v61')
PERGUNTA_ESCALA = ('no1 possui no2 e no2 influencia no1 e no14 influencia no1 '
                  'e no98 inibe no1?')
PERGUNTAS = ('no0 possui alvo?', 'no1 possui alvo?', 'no2 possui alvo?',
             'no16384 possui alvo?', 'no0 possui alvo?', 'no32767 possui alvo?')


def arcos(tipo):
    rng = random.Random(61027)
    for i in range(N):
        if tipo == 'cadeia':
            destinos = (i + 1,) if i + 1 < N else ()
        elif tipo == 'estrela':
            destinos = range(1, N) if i == 0 else (0,)
        elif tipo == 'aleatorio':
            grau = rng.choices((1, 2, 6, 32), (40, 30, 25, 5))[0]
            destinos = rng.sample(range(N - 1), grau)
            destinos = (j + (j >= i) for j in destinos)
        else:
            destinos = ((i + d) % N for d in range(1, int(tipo[4:]) + 1))
        for j in destinos:
            relacao = 'inibe' if tipo == 'aleatorio' and rng.random() < .2 else 'influencia'
            yield i + 1, relacao, j + 1


def preparar(path, tipo):
    t = V50(path)
    saidas, entradas, relacoes = Counter(), Counter(), Counter()

    def contar():
        for a, r, b in arcos(tipo):
            saidas[a] += 1
            entradas[b] += 1
            relacoes[r] += 1
            yield a, r, b

    try:
        with t.db:
            t.db.executemany('INSERT INTO conceito VALUES (?,?)',
                             ((i + 1, f'no{i}') for i in range(N)))
            t.db.execute("INSERT INTO conceito VALUES (?,'alvo')", (N + 1,))
            t.db.executemany('INSERT INTO fato VALUES (?,?,?,1,1)', contar())
            t.db.executemany("INSERT INTO fato VALUES (?,'possui',?,?,1)",
                             ((1, N + 1, 1), (2, N + 1, -1), (N, N + 1, 1)))
    finally:
        t.close()
    return {'nos': N + 1, 'arestas_ativacao': sum(relacoes.values()),
            'relacoes': relacoes, 'hist_saida': Counter(saidas.get(i, 0) for i in range(1, N + 2)),
            'hist_entrada': Counter(entradas.get(i, 0) for i in range(1, N + 2)),
            'banco_bytes': Path(path).stat().st_size}


def pico_vm_bytes():
    for linha in Path('/proc/self/status').read_text().splitlines():
        if linha.startswith('VmHWM:'):
            return int(linha.split()[1]) * 1024
    raise RuntimeError('VmHWM ausente')


def executar(banco, modo, biblioteca, sessao, perguntas=PERGUNTAS):
    cls = V62 if modo.startswith('v62-') else {'v60': V60, 'v61': V61}.get(modo, V50)
    vm_inicial = pico_vm_bytes()
    t = cls(banco)
    amostras = []
    try:
        for q in perguntas * 3:
            if modo.startswith('v50'):
                if not sessao:
                    t._estado = None  # reset context, keep the built graph
                chamada = lambda: t.ciclo(q, biblioteca=biblioteca, trabalhadores=int(modo[-1]))
            elif modo == 'v60':
                chamada = lambda: t.pesquisar(q)
            elif modo == 'v61':
                chamada = lambda: t.pesquisar_contexto(q, persistir=sessao)
            elif modo == 'v62-esparso64':
                chamada = lambda: t.pesquisar_contexto(
                    q, persistir=sessao, compactar=False, max_arestas=65536)
            else:
                chamada = lambda: t.pesquisar_contexto(
                    q, persistir=sessao, biblioteca=biblioteca, trabalhadores=int(modo[-1]))
            w, c = time.perf_counter_ns(), time.process_time_ns()
            r = chamada()
            parede, cpu = time.perf_counter_ns() - w, time.process_time_ns() - c
            s = r['semantica']
            if modo == 'v60':
                selecao = r['selecao']
                nos = list({x['destino']: x['ativacao'] for x in selecao['evidencias']}.items())
                truncado = selecao['truncado']
            else:
                nos = [(x['conceito'], x['ativacao']) for x in r['contexto']]
                truncado = r.get('truncado', False)
            amostras.append({'pergunta': q, 'parede_ns': parede, 'cpu_ns': cpu,
                             'semantica': s, 'contexto': nos, 'truncado': truncado,
                             'sessao_interrompida': r.get('sessao_interrompida', False),
                             'arestas_examinadas': r.get('selecao', r).get('arestas', r.get('arestas_esparsas')),
                             'qualidade_contexto': r.get('qualidade_contexto'),
                             'motor': r.get('motor'), 'motivo': r.get('motivo')})
        return {'amostras': amostras,
                'pico_rss_bytes': pico_vm_bytes(), 'vm_inicial_bytes': vm_inicial,
                'ru_maxrss_bytes': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024,
                'carga_snapshot_bytes': (t._grafo62.bytes_dados if isinstance(t, V62) and t._grafo62
                                         else t._snapshot.bytes_dados if t._snapshot else None)}
    finally:
        t.close()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('biblioteca', type=Path)
    p.add_argument('--filho', nargs=3)
    p.add_argument('--escala-equivalente', action='store_true')
    p.add_argument('--v62', action='store_true')
    args = p.parse_args()
    modos_base = (('v50-c1', 'v50-c4', 'v61', 'v62-c1', 'v62-c4', 'v62-esparso64')
                  if args.v62 else MODOS)
    biblioteca = str(args.biblioteca.resolve())
    if args.filho:
        banco, modo, sessao = args.filho
        perguntas = (PERGUNTA_ESCALA,) * 4 if args.escala_equivalente else PERGUNTAS
        print(json.dumps(executar(banco, modo, biblioteca, sessao == '1', perguntas),
                         ensure_ascii=False))
        return
    if args.escala_equivalente:
        modos = ('v50-c1', 'v50-c4', 'v61', 'v62-c1') if args.v62 else ('v50-c1', 'v50-c4', 'v61')
        medir_escala_equivalente(biblioteca, modos)
        return
    resultados = []
    with tempfile.TemporaryDirectory(dir=BASE) as pasta:
        for tipo in TOPOLOGIAS:
            caminho = str(Path(pasta) / (tipo + '.db'))
            grafo = preparar(caminho, tipo)
            for repeticao in range(3):
                # Rotation avoids a fixed first mode while leaving the filesystem cache warm.
                modos = modos_base[repeticao:] + modos_base[:repeticao]
                for sessao in (0, 1):
                    for modo in modos:
                        bruto = subprocess.check_output(
                            [sys.executable, '-B', '-S', __file__, biblioteca,
                             '--filho', caminho, modo, str(sessao)], text=True)
                        resultados.append({'topologia': tipo, 'modo': modo, 'sessao': bool(sessao),
                                           'rep': repeticao, **json.loads(bruto)})
            resultados[-1]['grafo'] = grafo
            Path(caminho).unlink()
    quota = Path('/sys/fs/cgroup/cpu.max')
    print(json.dumps({'ambiente': {'plataforma': platform.platform(),
                                   'python': platform.python_version(),
                                   'sqlite': sqlite3.sqlite_version,
                                   'cpus_afins': len(os.sched_getaffinity(0)),
                                   'cgroup_cpu_max': quota.read_text().strip() if quota.exists() else None},
                      'resultados': resultados}, ensure_ascii=False))


def medir_escala_equivalente(biblioteca, modos):
    from experimental.medir_escala import preparar as preparar_v60

    with tempfile.TemporaryDirectory(dir=BASE) as pasta:
        caminho = str(Path(pasta) / 'escala.db')
        preparar_v60(caminho, 1_000_000)
        r = {'nos': 1_000_000, 'arestas_ativacao': 4_000_000,
             'banco_bytes': Path(caminho).stat().st_size, 'modos': {}}
        for modo in modos:
            bruto = subprocess.check_output(
                [sys.executable, '-B', '-S', __file__, biblioteca,
                 '--filho', caminho, modo, '0', '--escala-equivalente'], text=True)
            r['modos'][modo] = json.loads(bruto)
    print(json.dumps(r, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
