"""Da raiz: python -B -S auditoria72/avaliar.py."""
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
from auditoria71.avaliar import reinjetar
from teia710 import LoteTriado
from teia720 import LoteSensivelAoGrau

LIB = ROOT / 'build/paralelo260.so'
SEEDS = {'bipartido': 72203, 'realimentado': 72211, 'local': 72229, 'disperso': 72241}
POLICIES = ('v71', 'csr', 'v72')
OUT = ROOT / 'auditoria72/bruto.json'


def carga(estrato, pequeno=False):
    rng = random.Random(SEEDS[estrato])
    n = 97 if pequeno else 12289 if estrato in ('realimentado', 'disperso') else 8193
    if estrato in ('bipartido', 'realimentado'):
        if estrato == 'bipartido':
            hubs = (0, 1, 2, 3)
            graus = (.93, .85, .69, .48)
        else:
            hubs = (1, n//4, n//2, 3*n//4)
            graus = (.76, .69, .64, .57)
        folhas = sorted(set(range(n - 1)) - set(hubs))
        arestas = [(h, b, -1 if rng.randrange(8) == 0 else 1)
                   for h, proporcao in zip(hubs, graus, strict=True)
                   for b in rng.sample(folhas, int(len(folhas)*proporcao))]
        if estrato == 'realimentado':
            arestas.extend((b, hubs[i % 4], -1 if i % 4 == 0 else 1)
                           for i, b in enumerate(folhas) if i % 3 == 0)
        sementes = [{hubs[i % 4]: 3} for i in range(16)]
    elif estrato == 'local':
        arestas = [(a, a//32*32+(a+d)%32, rng.choice((-1, 1))) for a in range(n - 1)
                   for d in (1, 3, 11, 17)]
        sementes = [{32*(i % ((n-1)//32)) + rng.randrange(32): 3} for i in range(16)]
    else:
        arestas = [(a, (a + salto) % (n - 1), rng.choice((-1, 1)))
                   for a in range(n - 1) for salto in rng.sample(range(9, n - 9), 10)]
        sementes = [{a: rng.randint(1, 3) for a in rng.sample(range(n - 1), (n - 1)//8)}
                    for _ in range(16)]
    rng.shuffle(arestas)
    return n, arestas, sementes


def controles():
    checks = 0
    for estrato in SEEDS:
        n, arestas, sementes = carga(estrato, True)
        for biblioteca in (None, LIB):
            grafo = LoteSensivelAoGrau(n, arestas, biblioteca=biblioteca)
            estados = tuple(map(grafo.estado, sementes))
            for rodadas in (1, 2, 4, 8):
                esperado = tuple(oracle(n, arestas, s, rodadas) for s in sementes)
                for modo in ('esparsa', 'csr', 'adaptativa'):
                    assert grafo.propagar(estados, rodadas, estrategia=modo) == esperado
                    assert grafo.propagar(estados[::-1], rodadas, estrategia=modo) == esperado[::-1]
                    checks += 2 * len(estados)
    return checks


def ensaio(estrato, politica):
    n, arestas, sementes = carga(estrato)
    classe = LoteSensivelAoGrau if politica == 'v72' else LoteTriado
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
                mascaras=len(getattr(grafo, '_mascaras_grau', ())),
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
            series = [r['tempos_s'][1:] for r in grupo]
            tempos = [1000*p for serie in series for p, _ in serie]
            razao = [sum(c for _, c in serie)/sum(p for p, _ in serie) for serie in series]
            p50 = median(tempos)
            print(f'| {estrato} | {politica} | {1000*median(r["criacao_s"] for r in grupo):.3f} | '
                  f'{1000*median(r["tempos_s"][0][0] for r in grupo):.3f} | '
                  f'{p50:.3f} | {quantiles(tempos, n=100, method="inclusive")[94]:.3f} | '
                  f'{median(razao):.3f} | {median(r["rss_kib"] for r in grupo)/1024:.2f} |')


def main():
    if sys.argv[1:] == ['--resumir']:
        resumir(json.loads(OUT.read_text()))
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
    OUT.write_text(json.dumps(dict(controles=checks, ensaios=linhas,
                                   plataforma=platform.platform(), python=sys.version,
                                   cpu_max=Path('/sys/fs/cgroup/cpu.max').read_text().strip()),
                              ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()
