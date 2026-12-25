"""Executar na raiz: python -B -S auditoria68/avaliar.py."""
import itertools
import json
import platform
import random
import resource
import subprocess
import sys
from pathlib import Path
from time import perf_counter, process_time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from teia680 import LoteRelacional

LIB = 'build/paralelo260.so'
SEEDS = {'local': 68021, 'estrela': 68033, 'malha': 68047}
POLICIES = [('esparsa', 1), ('csr', 1), ('adaptativa', 1), ('adaptativa', 4)]


def carga(kind, small=False):
    rng = random.Random(SEEDS[kind])
    if kind == 'local':
        n = 65 if small else 8193
        edges = [(a, a // 32 * 32 + (a + step) % 32, rng.choice([-1, 1]))
                 for a in range(n - 1) for step in (1, 4, 15)]
        seeds = [{((i % ((n - 1) // 32)) * 32 + rng.randrange(32)): 3}
                 for i in range(16)]
    elif kind == 'estrela':
        n = 65 if small else 32769
        edges = [(0, i, 1) for i in range(1, n)]
        edges += [(i, 0, -1) for i in range(1, n, 16)]
        edges += [(0, i, -1) for i in range(5, n, 31)]
        seeds = [{0: 3, rng.randrange(1, n): rng.randint(1, 3)} for _ in range(16)]
    else:
        w, h = (8, 8) if small else (256, 128)
        n = w * h + 1
        edges = [(y * w + x, ((y + dy) % h) * w + (x + dx) % w, rng.choice([-1, 1]))
                 for y in range(h) for x in range(w)
                 for dy, dx in itertools.product((-1, 0, 1), repeat=2) if dx or dy]
        seeds = [{i: rng.randint(1, 3) for i in rng.sample(range(n - 1), (n - 1) // 8)}
                 for _ in range(16)]
    if small:
        edges.append((0, 0, -1))
    rng.shuffle(edges)
    return n, edges, seeds


def oracle(n, edges, seeds, rounds):
    state = [seeds.get(i, 0) for i in range(n)]
    for _ in range(rounds):
        scores = [value - 1 for value in state]
        for a, b, sign in edges:
            scores[b] += state[a] * sign
        state = [max(0, min(3, value)) for value in scores]
    packed = bytearray((n + 3) // 4)
    for i, value in enumerate(state):
        packed[i // 4] |= value << (2 * (i % 4))
    return bytes(packed)


def controls():
    checks = 0
    for kind in SEEDS:
        n, edges, seeds = carga(kind, True)
        for library in (None, LIB):
            graph = LoteRelacional(n, edges, biblioteca=library)
            states = tuple(map(graph.estado, seeds))
            for rounds in range(1, 9):
                expected = tuple(oracle(n, edges, seed, rounds) for seed in seeds)
                for policy, workers in POLICIES[:3] if library is None else POLICIES:
                    actual = graph.propagar(states, rounds, estrategia=policy,
                                            trabalhadores=workers)
                    assert actual == expected
                    assert graph.propagar(reversed(states), rounds, estrategia=policy,
                                          trabalhadores=workers) == expected[::-1]
                    checks += 2 * len(states)
    return checks


def child(kind, policy, workers):
    n, edges, seeds = carga(kind)
    start = perf_counter()
    graph = LoteRelacional(n, edges, biblioteca=LIB)
    construction = perf_counter() - start
    initial = tuple(map(graph.estado, seeds))
    def reset(states):
        out = []
        for state, seed in zip(states, seeds):
            buf = bytearray(state)
            for i, value in seed.items():
                shift = 2 * (i % 4)
                buf[i // 4] = (buf[i // 4] & ~(3 << shift)) | (value << shift)
            out.append(bytes(buf))
        return tuple(out)

    stages = []
    states = initial
    for _ in range(13):
        wall, cpu = perf_counter(), process_time()
        states = graph.propagar(reset(states), 8, estrategia=policy, trabalhadores=workers)
        stages.append([perf_counter() - wall, process_time() - cpu])
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    states = initial
    expected = initial
    for i in range(13):
        states = graph.propagar(reset(states), 8, estrategia=policy, trabalhadores=workers)
        expected = graph.propagar(reset(expected), 8, estrategia='csr')
        assert states == expected
        if i == 0:
            assert states == tuple(oracle(n, edges, seed, 8) for seed in seeds)
    return dict(estrato=kind, politica=policy, trabalhadores=workers, nos=n,
                arestas=len(edges), construcao_s=construction, medidas_s=stages,
                csr_bytes=graph._csr.bytes_dados, saidas=len(edges), rss_kib=rss,
                verificacoes=13 * len(seeds))


def limit_memory():
    limit = 768 * 1024 * 1024
    resource.setrlimit(resource.RLIMIT_AS, (limit, limit))


def main():
    if len(sys.argv) > 1:
        print(json.dumps(child(sys.argv[1], sys.argv[2], int(sys.argv[3]))))
        return
    checks = controls()
    rows = []
    for repetition in range(3):
        for kind in SEEDS:
            policies = POLICIES[repetition:] + POLICIES[:repetition]
            for policy, workers in policies:
                cmd = [sys.executable, '-B', '-S', __file__, kind, policy, str(workers)]
                try:
                    result = subprocess.run(cmd, check=True, capture_output=True, text=True,
                                            timeout=120, preexec_fn=limit_memory)
                    row = json.loads(result.stdout)
                except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
                    row = dict(estrato=kind, politica=policy, trabalhadores=workers,
                               falha=str(exc), stderr=str(exc.stderr))
                rows.append(dict(row, repeticao=repetition + 1))
                print(kind, policy, workers, repetition + 1, flush=True)
    Path('auditoria68/bruto.json').write_text(json.dumps({
        'plataforma': platform.platform(), 'python': sys.version,
        'cpu_max': Path('/sys/fs/cgroup/cpu.max').read_text().strip(),
        'controles': checks, 'ensaios': rows,
    }, indent=2) + '\n')


if __name__ == '__main__':
    main()
