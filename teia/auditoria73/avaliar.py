"""Da raiz: python -B -S auditoria73/avaliar.py."""
import json
from pathlib import Path
import platform
import random
import resource
import sqlite3
from statistics import median, quantiles
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter, process_time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from teia690 import RegistroContinuo
from teia730 import RegistroEmLotes

OUT = ROOT / 'auditoria73/bruto.json'
SEEDS = {'instalacoes': 73103, 'roteamento': 73109}
POLITICAS = ('v69', 'v73')


def fluxo(estrato):
    rng = random.Random(SEEDS[estrato])
    qtd = 256 if estrato == 'instalacoes' else 128
    eventos = []
    for lote in range(128):
        for i in range(32):
            if estrato == 'roteamento' and lote and i >= 24:
                eventos.append(rng.choice(eventos[:lote * 32]))
                continue
            j = rng.randrange(qtd)
            if estrato == 'instalacoes':
                chave = (f'ala-{j//16}', f'sensor-{j%16}', 'sinaliza', 'alarme')
            else:
                chave = ('rede', f'no-{j}', 'encaminha', f'no-{(j+1)%128}')
            eventos.append((f'a{lote}-{i}', chave, rng.choice((-1, 1)), f'f{i%8}'))
    return eventos, qtd


def esperado(eventos, inativos, chaves):
    totais = {chave: [0, 0] for chave in chaves}
    for identificador, (_, chave, sinal, _) in eventos.items():
        if identificador not in inativos and chave in totais:
            totais[chave][sinal == -1] += 1
    return [tuple(totais[chave]) for chave in chaves]


def consultar(registro, chaves):
    apoios = [registro.consultar(c) for c in chaves]
    return [(a.favoraveis, a.contrarias) for a in apoios]


def ensaio(estrato, politica, tamanho):
    eventos, n_chaves = fluxo(estrato)
    if tamanho == 1:
        eventos = eventos[:128]
    classe = RegistroEmLotes if politica == 'v73' else RegistroContinuo
    medidas, registrados, inativos = [], {}, set()
    checagens = novas = reaberturas = 0
    with TemporaryDirectory(dir=OUT.parent) as pasta:
        caminho = Path(pasta) / 'registro.db'
        ini = perf_counter()
        db = classe(caminho)
        criacao = perf_counter() - ini
        synchronous = db._db.execute('PRAGMA synchronous').fetchone()[0]
        journal = db._db.execute('PRAGMA journal_mode').fetchone()[0]
        for i in range(0, len(eventos), tamanho):
            lote = eventos[i:i+tamanho]
            chaves = tuple(dict.fromkeys(item[1] for item in lote))
            ini, cpu = perf_counter(), process_time()
            if politica == 'v73':
                aplicado = db.observar_lote(lote)
            else:
                aplicado = tuple(db.observar(id_, k, s, fonte=f) for id_, k, s, f in lote)
            contagens = consultar(db, chaves)
            medidas.append((perf_counter() - ini, process_time() - cpu))
            for item, mudou in zip(lote, aplicado, strict=True):
                nova = item[0] not in registrados
                assert mudou == nova
                assert registrados.setdefault(item[0], item) == item
                novas += nova
            assert contagens == esperado(registrados, inativos, chaves)
            checagens += len(chaves)
            if i + tamanho == len(eventos)//2:
                alvo = lote[0][0]
                assert db.revisar('r1', alvo, ativa=False, autor='operador', motivo='controle')
                inativos.add(alvo)
                db.close()
                legado = RegistroContinuo(caminho)
                assert consultar(legado, chaves) == esperado(registrados, inativos, chaves)
                assert legado.revisar('r2', alvo, ativa=True, autor='operador', motivo='retorno')
                assert not legado.revisar('r1', alvo, ativa=False, autor='operador', motivo='controle')
                inativos.remove(alvo)
                legado.close()
                db = classe(caminho)
                reaberturas += 1
        db.close()
        db = RegistroContinuo(caminho)
        chaves = tuple(dict.fromkeys(item[1] for item in eventos))
        assert consultar(db, chaves) == esperado(registrados, inativos, chaves)
        checagens += len(chaves)
        db.close()
        reaberturas += 1
        tamanho_db = caminho.stat().st_size
    return dict(estrato=estrato, politica=politica, tamanho=tamanho,
                n_chaves=n_chaves, eventos=len(eventos), novas=novas,
                checagens=checagens, reaberturas=reaberturas, db_bytes=tamanho_db,
                criacao_s=criacao, tempos_s=medidas, synchronous=synchronous, journal=journal,
                rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def limitar():
    limite = 256 * 1024 * 1024
    resource.setrlimit(resource.RLIMIT_AS, (limite, limite))


def resumir(dados):
    print('| Estrato | Lote | Política | Criação ms | Frio ms | p50 ms | p95 ms | CPU/parede | RSS MiB | Banco B |')
    print('|---|---:|---|---:|---:|---:|---:|---:|---:|---:|')
    for estrato in SEEDS:
        for tamanho in (32, 1):
            for politica in POLITICAS:
                g = [r for r in dados['ensaios']
                     if (r['estrato'], r['tamanho'], r['politica']) == (estrato, tamanho, politica)]
                series = [r['tempos_s'][1:] for r in g]
                tempos = [1000*p for serie in series for p, _ in serie]
                razao = [sum(c for _, c in serie)/sum(p for p, _ in serie) for serie in series]
                print(f'| {estrato} | {tamanho} | {politica} | '
                      f'{1000*median(r["criacao_s"] for r in g):.3f} | '
                      f'{1000*median(r["tempos_s"][0][0] for r in g):.3f} | {median(tempos):.3f} | '
                      f'{quantiles(tempos, n=100, method="inclusive")[94]:.3f} | '
                      f'{median(razao):.3f} | {median(r["rss_kib"] for r in g)/1024:.2f} | '
                      f'{median(r["db_bytes"] for r in g):.0f} |')


def main():
    if sys.argv[1:] == ['--resumir']:
        resumir(json.loads(OUT.read_text()))
        return
    if len(sys.argv) == 4:
        print(json.dumps(ensaio(sys.argv[1], sys.argv[2], int(sys.argv[3]))))
        return
    rows = []
    for i in range(3):
        for estrato in SEEDS:
            for tamanho in (32, 1):
                for politica in POLITICAS[::1 if i % 2 == 0 else -1]:
                    cmd = [sys.executable, '-B', '-S', __file__, estrato, politica, str(tamanho)]
                    retorno = subprocess.run(cmd, check=True, timeout=60, capture_output=True,
                                             text=True, preexec_fn=limitar)
                    r = json.loads(retorno.stdout)
                    assert r['rss_kib'] <= 256 * 1024
                    rows.append(dict(r, repeticao=i + 1))
                    print(i + 1, estrato, tamanho, politica, flush=True)
    assert len({(r['synchronous'], r['journal']) for r in rows}) == 1
    OUT.write_text(json.dumps(dict(ensaios=rows, plataforma=platform.platform(),
                                   python=sys.version, sqlite=sqlite3.sqlite_version),
                              ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()
