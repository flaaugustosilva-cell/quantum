"""Da raiz: python -B -S auditoria71/avaliar.py."""
import json
from pathlib import Path
import platform
import random
import resource
from statistics import median, quantiles
import subprocess
import sys
from time import perf_counter, process_time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from auditoria68.avaliar import oracle
from teia680 import LoteRelacional
from teia710 import LoteTriado

LIB = ROOT / 'build/paralelo260.so'
SEEDS = {'local': 71103, 'disperso': 71117, 'hub': 71129}
POLICIES = ('v68', 'csr', 'v71')


def carga(estrato, pequeno=False):
    rng = random.Random(SEEDS[estrato])
    n = 65 if pequeno else 12289 if estrato == 'disperso' else 8193
    if estrato == 'local':
        arestas = [(a, 16 * (a // 16) + (a + salto) % 16, rng.choice((-1, 1)))
                   for a in range(n - 1) for salto in (1, 5, 9)]
        sementes = [{16 * (i % ((n - 1) // 16)) + rng.randrange(16): 3}
                    for i in range(16)]
    elif estrato == 'disperso':
        arestas = [(a, (a + salto) % (n - 1), rng.choice((-1, 1)))
                   for a in range(n - 1)
                   for salto in rng.sample(range(8, n - 8), 8)]
        sementes = [{a: rng.randint(1, 3) for a in rng.sample(range(n - 1), (n - 1)//8)}
                    for _ in range(16)]
    else:
        arestas = [(h, b, -1 if b % 9 == 0 else 1)
                   for h, passo in enumerate((1, 3, 7, 11)) for b in range(4, n - 1, passo)]
        arestas += [(b, b % 4, -1) for b in range(4, n - 1, 5)]
        sementes = [{i % 4: 3} for i in range(16)]
    rng.shuffle(arestas)
    return n, arestas, sementes


def controles():
    nchecks = 0
    for estrato in SEEDS:
        n, arestas, sementes = carga(estrato, True)
        for lib in (None, LIB):
            grafo = LoteTriado(n, arestas, biblioteca=lib)
            estados = tuple(map(grafo.estado, sementes))
            for rodadas in (1, 2, 4, 8):
                esperado = tuple(oracle(n, arestas, s, rodadas) for s in sementes)
                for modo in ('esparsa', 'csr', 'adaptativa'):
                    assert grafo.propagar(estados, rodadas, estrategia=modo) == esperado
                    assert grafo.propagar(estados[::-1], rodadas, estrategia=modo) == esperado[::-1]
                    nchecks += 2 * len(estados)
    return nchecks


def reinjetar(estados, sementes):
    saida = []
    for estado, seed in zip(estados, sementes, strict=True):
        buf = bytearray(estado)
        for i, valor in seed.items():
            pos = 2 * (i % 4)
            buf[i // 4] = (buf[i // 4] & ~(3 << pos)) | (valor << pos)
        saida.append(bytes(buf))
    return tuple(saida)


def ensaio(estrato, politica):
    n, arestas, sementes = carga(estrato)
    classe = LoteTriado if politica == 'v71' else LoteRelacional
    t = perf_counter()
    grafo = classe(n, arestas, biblioteca=LIB)
    criacao = perf_counter() - t
    estados = tuple(map(grafo.estado, sementes))
    modo = 'csr' if politica == 'csr' else 'adaptativa'
    medidas, trajetoria = [], []
    for _ in range(9):
        entrada = reinjetar(estados, sementes)
        t, c = perf_counter(), process_time()
        estados = grafo.propagar(entrada, 8, estrategia=modo)
        medidas.append((perf_counter() - t, process_time() - c))
        trajetoria.append((entrada, estados))
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    for entrada, estados in trajetoria:
        assert estados == grafo.propagar(entrada, 8, estrategia='csr')
    assert trajetoria[0][1] == tuple(oracle(n, arestas, s, 8) for s in sementes)
    return dict(estrato=estrato, politica=politica, nos=n, arestas=len(arestas),
                csr_bytes=grafo._csr.bytes_dados, criacao_s=criacao, rss_kib=rss,
                tempos_s=medidas, comparacoes=9*len(sementes))


def limitar():
    limite = 256 * 1024 * 1024
    resource.setrlimit(resource.RLIMIT_AS, (limite, limite))


def resumir(dados):
    print('| Estrato | Política | Construção ms | Frio ms | p50 ms | p95 ms | CPU/parede | RSS MiB |')
    print('|---|---|---:|---:|---:|---:|---:|---:|')
    for estrato in SEEDS:
        for politica in POLICIES:
            grupo = [r for r in dados['ensaios'] if (r['estrato'], r['politica']) == (estrato, politica)]
            aquecidos = [r['tempos_s'][1:] for r in grupo]
            tempos = [1000*p for serie in aquecidos for p, _ in serie]
            razao = [sum(c for _, c in serie)/sum(p for p, _ in serie) for serie in aquecidos]
            print(f'| {estrato} | {politica} | {1000*median(r["criacao_s"] for r in grupo):.3f} | '
                  f'{1000*median(r["tempos_s"][0][0] for r in grupo):.3f} | '
                  f'{median(tempos):.3f} | {quantiles(tempos, n=100, method="inclusive")[94]:.3f} | '
                  f'{median(razao):.3f} | {median(r["rss_kib"] for r in grupo)/1024:.2f} |')


def main():
    caminho = ROOT / 'auditoria71/bruto.json'
    if sys.argv[1:] == ['--resumir']:
        resumir(json.loads(caminho.read_text()))
        return
    if len(sys.argv) == 3:
        print(json.dumps(ensaio(*sys.argv[1:])))
        return
    checks = controles()
    linhas = []
    for i in range(3):
        for estrato in SEEDS:
            for politica in POLICIES[i:] + POLICIES[:i]:
                cmd = [sys.executable, '-B', '-S', __file__, estrato, politica]
                result = subprocess.run(cmd, check=True, timeout=60, capture_output=True,
                                        text=True, preexec_fn=limitar)
                row = json.loads(result.stdout)
                assert row['rss_kib'] <= 256 * 1024
                linhas.append(dict(row, repeticao=i + 1))
                print(i + 1, estrato, politica, flush=True)
    caminho.write_text(json.dumps(dict(controles=checks, ensaios=linhas,
                                       plataforma=platform.platform(), python=sys.version,
                                       cpu_max=Path('/sys/fs/cgroup/cpu.max').read_text().strip()),
                                  ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()
