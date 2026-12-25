"""Autoavaliação em etapa posterior ao congelamento do candidato v67."""
import hashlib
import json
import os
import platform
import random
import resource
import sqlite3
import statistics
import subprocess
import sys
import tempfile
import time
import zlib
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from teia670 import Arquivo, compactar, expandir

CANDIDATO = '5fd5ba078d3fda9aa6aa55427f20eaacc9bcc676ef1d2eb54408cfdb27739673'
TESTES = '734ab9b646c72eba330eea1a9886b14a3c9adf06a4f97d4b7e32aa9c60bbbda2'
FAMILIAS = ('aninhada', 'parcial', 'entropia', 'homonimos', 'conflitos', 'vies')
SEMENTES = (67003, 67019, 67031)
MODOS = ('plano', 'trie', 'adaptativo')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canon(rows):
    return json.dumps(sorted(rows), ensure_ascii=False, separators=(',', ':')).encode()


def gerar(familia, seed, n):
    """Gerador/oráculo de conteúdo não chama o compressor."""
    rng = random.Random(seed)
    indices = list(range(n))
    rng.shuffle(indices)
    rows, consultas_extra = [], set()

    def adicionar(a, b, s=1, f='fonte-comum', r='possui'):
        rows.append((a, r, b, s, f))

    for i in indices:
        a = f'entidade:{i:05d}'
        if familia == 'aninhada':
            for j in range(24):
                adicionar(a, f'base:{j:02d}')
            for j in range(12):
                adicionar(a, f'grupo:{i % 4}:{j:02d}', f='fonte-grupo')
            for j in range(6):
                adicionar(a, f'sub:{i % 16}:{j:02d}', f='fonte-sub')
            for j in range(2):
                adicionar(a, f'exc:{i}:{j}', rng.choice((-1, 1)), 'fonte-local')
        elif familia == 'parcial':
            for j in range(32):
                adicionar(a, f'base:{j:02d}')
            for j in range(8):
                adicionar(a, f'grupo:{i % 8}:{j:02d}', f='fonte-grupo')
            for j in rng.sample(range(32), 4):
                adicionar(a, f'variacao:{j:02d}', f='fonte-var')
            for j in range(2):
                adicionar(a, f'exc:{i}:{j}', rng.choice((-1, 1)), 'fonte-local')
        elif familia == 'entropia':
            for j in range(16):
                adicionar(a, f'unico:{i}:{j}:{rng.getrandbits(32):08x}',
                          rng.choice((-1, 1)), f'fonte:{i}:{j}')
        elif familia == 'homonimos':
            a = f'ns:{i % 2}:nome:{i // 2}'
            for j in range(8):
                adicionar(a, f'atributo:{i % 2}:{j}', f=f'ns:{i % 2}:fonte')
            adicionar(a, 'polissêmico', 1 if i % 2 == 0 else -1)
            consultas_extra.add((f'nome:{i // 2}', 'possui', 'polissêmico'))
            consultas_extra.add((a, 'possui', f'atributo:{1 - i % 2}:0'))
        elif familia == 'conflitos':
            for j in range(8):
                adicionar(a, f'base:{j}')
            if i % 4 != 3:
                adicionar(a, 'estado', 1 if i % 4 in (0, 2) else -1, 'A')
            if i % 4 == 2:
                adicionar(a, 'estado', -1, 'B')
                adicionar(a, 'estado', 1, 'C')
            consultas_extra.add((a, 'possui', 'estado'))
        elif familia == 'vies':
            for j in range(8):
                adicionar(a, f'grupo:{i % 2}:{j}')
            # A associação existe na amostra, mas não há herança para lacunas ou novos alvos.
            if i % 11 != 0:
                adicionar(a, 'correlato', -1 if (i % 2 == 1) ^ (i % 13 == 0) else 1)
            consultas_extra.add((a, 'possui', 'correlato'))
            consultas_extra.add((f'novo-grupo:{i % 2}:{i}', 'possui', 'correlato'))
        else:
            raise ValueError(familia)
        consultas_extra.add((a, 'possui', 'atributo-inexistente'))
        consultas_extra.add((f'nao-observado:{i}', 'possui', 'base:00'))
    assert len(set(rows)) == len(rows)
    return rows, consultas_extra


def oraculo(rows, extras):
    indice = defaultdict(list)
    for a, r, b, s, fonte in rows:
        indice[a, r, b].append((s, fonte))
    saida = {}
    for q in sorted(set(indice) | extras):
        evid = tuple(sorted(indice.get(q, ())))
        sinais = {s for s, _ in evid}
        if sinais == {1, -1}:
            estado = 'conflito'
        elif sinais == {1}:
            estado = 'positivo'
        elif sinais == {-1}:
            estado = 'negativo'
        else:
            estado = 'desconhecido'
        saida[q] = estado, evid
    return saida


def qualidade():
    casos = []
    for fam in FAMILIAS:
        for seed in SEMENTES:
            rows, extra = gerar(fam, seed, 128)
            verdade = set(rows)
            oracle = oraculo(rows, extra)
            raw = canon(rows)
            itens = []
            for m in MODOS:
                blob = compactar(rows, m)
                arq = Arquivo(blob)
                recuperadas = arq.expandir()
                rec = set(recuperadas)
                erros = []
                matriz = Counter()
                ok_prov = 0
                for q, esperado in oracle.items():
                    visto = arq.consultar(*q)
                    matriz[esperado[0], visto[0]] += 1
                    ok_prov += visto[1] == esperado[1]
                    if visto != esperado and len(erros) < 5:
                        erros.append([q, esperado, visto])
                tp, fp, fn = len(verdade & rec), len(rec - verdade), len(verdade - rec)
                prec = tp / (tp + fp) if tp + fp else None
                rev = tp / (tp + fn) if tp + fn else None
                f1 = 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else None
                itens.append(dict(modo=m, selecionado=arq.modo, bytes=len(blob),
                    zlib_bytes=len(zlib.compress(blob, 6)), sha256=sha(blob),
                    sha256_expandido=sha(canon(recuperadas)), tuplas=len(recuperadas),
                    tp=tp, fp=fp, fn=fn, precisao=prec, revocacao=rev, f1=f1,
                    igualdade_ordenada=recuperadas == tuple(sorted(rows)),
                    consultas=len(oracle), acerto_estado=sum(n for (x, y), n in matriz.items() if x == y),
                    acerto_proveniencia=ok_prov, matriz=[[*k, n] for k, n in sorted(matriz.items())],
                    erros=erros, nos=len(json.loads(blob).get('n', []))))
            casos.append(dict(familia=fam, semente=seed, sujeitos=128, tuplas=len(rows),
                raw_bytes=len(raw), zlib_raw_bytes=len(zlib.compress(raw, 6)),
                sha_input=sha(raw), modos=itens))
    return casos


def medir(fn):
    t, c = time.perf_counter_ns(), time.process_time_ns()
    out = fn()
    return out, {'parede_ms': (time.perf_counter_ns()-t)/1e6,
                 'cpu_ms': (time.process_time_ns()-c)/1e6}


def benchmark(familia, modo, rep):
    rows, _ = gerar(familia, SEMENTES[0], 512)
    raw = canon(rows)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / 'alegacoes.db'
        db = sqlite3.connect(path)
        db.execute('CREATE TABLE alegacao(a TEXT,r TEXT,b TEXT,s INTEGER,fonte TEXT,'
                   'PRIMARY KEY(a,r,b,s,fonte)) WITHOUT ROWID')
        db.execute('CREATE INDEX alegacao_perfil ON alegacao(r,b,a,s)')
        with db:
            db.executemany('INSERT INTO alegacao VALUES(?,?,?,?,?)', rows)
        db.close()
        banco_bytes = path.stat().st_size
    pico_antes = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    blob, construcao = medir(lambda: compactar(rows, modo))
    out, fria = medir(lambda: expandir(blob))
    assert out == tuple(sorted(rows))
    del out
    aquecidas = []
    for _ in range(5):
        outra, med = medir(lambda: expandir(blob))
        assert outra == tuple(sorted(rows))
        aquecidas.append(med)
        del outra
    z, zc = medir(lambda: zlib.compress(blob, 6))
    dec, zd = medir(lambda: zlib.decompress(z))
    assert dec == blob
    zr, zrc = medir(lambda: zlib.compress(raw, 6))
    dec, zrd = medir(lambda: zlib.decompress(zr))
    assert dec == raw
    return dict(familia=familia, modo=modo, rep=rep, selecionado=json.loads(blob)['m'],
        sujeitos=512, tuplas=len(rows), nos=len(json.loads(blob).get('n', [])),
        bytes=len(blob), raw_bytes=len(raw), sqlite_bytes=banco_bytes,
        zlib_bytes=len(z), zlib_raw_bytes=len(zr), construcao=construcao, expansao_fria=fria,
        expansao_aquecidas=aquecidas, zlib_comprimir=zc, zlib_expandir=zd,
        zlib_raw_comprimir=zrc, zlib_raw_expandir=zrd,
        pico_antes_kib=pico_antes, pico_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def main():
    assert sha((ROOT/'teia670.py').read_bytes()) == CANDIDATO
    assert sha((ROOT/'test_teia670.py').read_bytes()) == TESTES
    if len(sys.argv) > 1:
        assert sys.argv[1] == 'bench'
        print(json.dumps(benchmark(sys.argv[2], sys.argv[3], int(sys.argv[4]))))
        return
    casos = qualidade()
    benches = []
    for fam in ('aninhada', 'entropia'):
        for modo in MODOS:
            for rep in range(3):
                cmd = [sys.executable, '-B', '-S', __file__, 'bench', fam, modo, str(rep)]
                benches.append(json.loads(subprocess.check_output(cmd, text=True)))
    agg = {}
    for fam in FAMILIAS:
        sels = [c for c in casos if c['familia'] == fam]
        totals = {m: sum(c['modos'][i]['bytes'] for c in sels) for i, m in enumerate(MODOS)}
        zs = {m: sum(c['modos'][i]['zlib_bytes'] for c in sels) for i, m in enumerate(MODOS)}
        agg[fam] = dict(bytes=totals, zlib_bytes=zs,
            raw_bytes=sum(c['raw_bytes'] for c in sels), zlib_raw_bytes=sum(c['zlib_raw_bytes'] for c in sels),
            economia_adaptativo=1-totals['adaptativo']/totals['plano'],
            selecoes=[c['modos'][2]['selecionado'] for c in sels])
    itens = [x for c in casos for x in c['modos']]
    qualidade_ok = all(x['igualdade_ordenada'] and not x['fp'] and not x['fn']
                         and x['acerto_estado'] == x['consultas'] == x['acerto_proveniencia'] for x in itens)
    tamanho_ok = all(c['modos'][2]['bytes'] <= c['modos'][0]['bytes'] for c in casos)
    economia_ok = all(agg[f]['economia_adaptativo'] >= .20 for f in ('aninhada', 'parcial'))
    saida = dict(candidato_sha256=CANDIDATO, testes_sha256=TESTES,
        ambiente=dict(platform=platform.platform(), python=platform.python_version(),
                      sqlite=sqlite3.sqlite_version, gcc=subprocess.check_output(['gcc','--version'],text=True).splitlines()[0],
                      cpu_logicas=os.cpu_count(), zlib=zlib.ZLIB_RUNTIME_VERSION,
                      processador=next((l.split(':',1)[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines()
                                        if l.startswith('model name')), 'não identificado')),
        casos=casos, agregados=agg, benchmarks=benches,
        portoes=dict(fidelidade=qualidade_ok, sem_aumento=tamanho_ok, economia_estruturada=economia_ok))
    (ROOT/'auditoria67'/'resultados.json').write_text(json.dumps(saida, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps(dict(agregados=agg, portoes=saida['portoes'],
        consultas=sum(x['consultas'] for x in itens), tuplas=sum(x['tuplas'] for x in itens)), ensure_ascii=False, indent=2))
    if not qualidade_ok:
        raise SystemExit('Falha de fidelidade')


if __name__ == '__main__':
    main()
