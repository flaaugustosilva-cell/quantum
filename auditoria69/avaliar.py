"""Da raiz: python -B -S auditoria69/avaliar.py."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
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

OUT = ROOT / 'auditoria69'
ROTULOS = ('desconhecida', 'sustentada', 'refutada', 'contraditória')


def estado(contagens):
    pos, neg = contagens
    return ROTULOS[int(pos > 0) + 2 * int(neg > 0)]


def replay(eventos, chave):
    origem, revisoes = {}, {}
    for evento in eventos:
        if evento[0] == 'O':
            _, id_, relacao, sinal, fonte = evento
            origem.setdefault(id_, (relacao, sinal, fonte))
        else:
            _, id_, alvo, ativa = evento
            revisoes.setdefault(id_, (alvo, ativa))
    ativos = dict(revisoes.values())
    sinais = [s for id_, (k, s, _) in origem.items() if k == chave and ativos.get(id_, True)]
    return sinais.count(1), sinais.count(-1)


def aplicar(db, evento):
    if evento[0] == 'O':
        _, id_, chave, sinal, fonte = evento
        return db.observar(id_, chave, sinal, fonte=fonte)
    _, id_, alvo, ativa = evento
    return db.revisar(id_, alvo, ativa=ativa, autor='operador', motivo='inspeção')


def semantica(estrato, pasta):
    rng = random.Random(69013 if estrato == 'instalacoes' else 69017)
    if estrato == 'instalacoes':
        chaves = [('ala' + str(i // 8), 'sensor' + str(i % 8), 'sinaliza', 'alarme')
                  for i in range(96)]
        deriva = range(16)
    else:
        chaves = [('rede', 'n' + str(i), 'encaminha', 'n' + str(i + 1)) for i in range(96)]
        deriva = range(0, 64, 4)
    sinais = [rng.choice((-1, 1)) for _ in chaves]
    inicial = [('O', f'a{i}', chaves[i], sinais[i], 's1') for i in range(64)]
    fases = [
        inicial, inicial,
        [('O', f'b{i}', chaves[i], -sinais[i], 's2') for i in deriva],
        [('R', f'off-a{i}', f'a{i}', False) for i in deriva],
        [('O', f'a{i}', chaves[i], sinais[i], 's3') for i in range(64, 96)],
        [('R', f'on-a{i}', f'a{i}', True) for i in deriva],
        [('R', f'off-b{i}', f'b{i}', False) for i in deriva],
    ]
    arquivo = pasta / f'{estrato}.db'
    registro = RegistroContinuo(arquivo)
    eventos, ultima = [], {}
    matriz, matriz_lww = Counter(), Counter()
    reaberturas = 0
    retidos = conflitos = retries = 0
    for fase, lote in enumerate(fases):
        for evento in lote:
            aplicado = aplicar(registro, evento)
            assert aplicado == (fase != 1)
            retries += not aplicado
            if evento[0] == 'O':
                ultima[evento[2]] = evento[3]
            eventos.append(evento)
        if fase in (3, 6):
            registro.close()
            registro = RegistroContinuo(arquivo)
            reaberturas += 1
        for i, chave in enumerate(chaves + [('ausente', 'A', 'R', 'B')]):
            esperado = replay(eventos, chave)
            apoio = registro.consultar(chave)
            assert (apoio.favoraveis, apoio.contrarias) == esperado
            matriz[estado(esperado), apoio.estado] += 1
            lww = ultima.get(chave)
            matriz_lww[estado(esperado), estado((lww == 1, lww == -1))] += 1
            if fase > 0 and i < 64 and i not in deriva:
                assert apoio.estado == estado((sinais[i] == 1, sinais[i] == -1))
                retidos += 1
            if fase in (2, 5) and i in deriva:
                assert apoio.estado == 'contraditória'
                conflitos += 1
    registro.close()
    return dict(estrato=estrato, matriz=[[a, b, n] for (a, b), n in matriz.items()],
                matriz_lww=[[a, b, n] for (a, b), n in matriz_lww.items()],
                retidos=retidos, conflitos=conflitos, retries=retries, reaberturas=reaberturas)


def escala(politica):
    rng = random.Random(69031)
    chaves = [('escala', f'a{i}', 'conecta', 'b') for i in range(256)]
    saidas, tempos, crescimento, eventos = [], [], [], []
    jsonl_bytes = 0
    with TemporaryDirectory(dir=OUT) as pasta:
        arquivo = Path(pasta) / 'escala.db'
        db = RegistroContinuo(arquivo) if politica == 'incremental' else None
        inicial = perf_counter(), process_time()
        for i in range(4096):
            chave = rng.choice(chaves)
            evento = ('O', str(i), chave, rng.choice((-1, 1)), 'sensor')
            t = perf_counter()
            if db is not None:
                aplicar(db, evento)
                apoio = db.consultar(chave)
                obtido = apoio.favoraveis, apoio.contrarias
            else:
                eventos.append(evento)
                sinais = [e[3] for e in eventos if e[2] == chave]
                obtido = sinais.count(1), sinais.count(-1)
            tempos.append(perf_counter() - t)
            saidas.append(obtido)
            jsonl_bytes += len(json.dumps(evento, separators=(',', ':')).encode()) + 1
            if (i + 1) % 1024 == 0:
                crescimento.append(dict(eventos=i + 1, jsonl_bytes=jsonl_bytes,
                                       db_bytes=arquivo.stat().st_size if db else None))
        parede, cpu = perf_counter() - inicial[0], process_time() - inicial[1]
        if db:
            db.close()
    return dict(politica=politica, quarto_p50_us=[median(tempos[i:i+1024]) * 1e6
                 for i in range(0, 4096, 1024)],
                quarto_p95_us=[quantiles(tempos[i:i+1024], n=20, method='inclusive')[18] * 1e6
                 for i in range(0, 4096, 1024)], parede_s=parede, cpu_s=cpu,
                rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                crescimento=crescimento, saídas=sha256(json.dumps(saidas).encode()).hexdigest())


def limitar():
    limite = 256 * 1024 * 1024
    resource.setrlimit(resource.RLIMIT_AS, (limite, limite))


def main():
    if len(sys.argv) > 1:
        print(json.dumps(escala(sys.argv[1])))
        return
    with TemporaryDirectory(dir=OUT) as pasta:
        resultados = [semantica(e, Path(pasta)) for e in ('instalacoes', 'roteamento')]
    escalas = []
    for n in range(3):
        politicas = ('incremental', 'replay')[::1 if n % 2 == 0 else -1]
        for politica in politicas:
            resultado = subprocess.run([sys.executable, '-B', '-S', __file__, politica],
                                       check=True, timeout=60, capture_output=True,
                                       text=True, preexec_fn=limitar)
            linha = json.loads(resultado.stdout)
            assert linha['rss_kib'] <= 256 * 1024
            escalas.append(dict(linha, repeticao=n + 1))
    assert len({l['saídas'] for l in escalas}) == 1
    (OUT / 'bruto.json').write_text(json.dumps(dict(semantica=resultados, escala=escalas,
                                                  sqlite=sqlite3.sqlite_version,
                                                  python=sys.version),
                                             ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()
