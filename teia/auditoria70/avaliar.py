"""Da raiz: python -B -S auditoria70/avaliar.py."""
from collections import defaultdict
import json
from pathlib import Path
import platform
import random
import resource
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter, process_time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from teia500 import Teia as V50
from teia600 import Teia as V60
from teia650 import Teia as V65
from teia670 import Arquivo, compactar
from teia680 import LoteRelacional
from teia690 import RegistroContinuo
from teia700 import SessaoComposta, Teia as V70

OUT = ROOT / 'auditoria70'
POLICIES = ('composta', 'direta', 'plano', 'csr')


def carga(estrato):
    local = estrato == 'local'
    rng = random.Random(70021 if local else 70039)
    n = 129 if local else 257
    if local:
        edges = [(i, 8 * (i // 8) + (i + d) % 8, rng.choice((-1, 1)))
                 for i in range(n - 1) for d in (1, 2, 5)]
    else:
        edges = [(0, i, 1) for i in range(1, n)]
        edges += [(i, 0, -1) for i in range(1, n, 4)]
        edges += [(i, i % (n - 1) + 1, rng.choice((-1, 1))) for i in range(1, n)]
        edges.append((0, 0, 1))
    claims, keys = [], []
    for i in range(16):
        a = f'objeto-{i if local else i % 8}'
        b = 'destino' if local else f'destino-{i % 4}'
        keys.append((f'contexto-{i}', a, 'liga', b))
        if local or i < 8:
            claims.extend(((a, 'liga', b, 1, 'F1'), (a, 'liga', b, -1, 'F2')))
            claims.extend((a, 'possui', f'traço-{j}', 1, 'F3')
                          for j in range(12 if local else i + 1))
    seeds = [i * 8 if local else (0 if i % 2 == 0 else rng.randrange(1, n))
             for i in range(16)]
    return n, edges, claims, keys, seeds


def oracle_state(n, edges, entrada):
    state = [(entrada[i // 4] >> (2 * (i % 4))) & 3 for i in range(n)]
    for _ in range(4):
        soma = [v - 1 for v in state]
        for a, b, sinal in edges:
            soma[b] += sinal * state[a]
        state = [min(3, max(0, x)) for x in soma]
    packed = bytearray((n + 3) // 4)
    for i, value in enumerate(state):
        packed[i // 4] |= value << (2 * (i % 4))
    return bytes(packed)


def oracle_claims(claims, chave):
    evidencias = tuple(sorted((s, f) for a, r, b, s, f in claims if (a, r, b) == chave[1:]))
    sinais = {s for s, _ in evidencias}
    estado = 'conflito' if len(sinais) == 2 else (
        'positivo' if 1 in sinais else 'negativo' if -1 in sinais else 'desconhecido')
    return estado, evidencias


def estado_lww(pos, neg):
    return ('contraditória' if pos and neg else 'sustentada' if pos
            else 'refutada' if neg else 'desconhecida')


def consulta_direta(arquivo, registro, grafo, itens, estrategia):
    historicos = [arquivo.consultar(*chave[1:]) for chave, _ in itens]
    registro._db.execute('BEGIN')
    try:
        apoios = [registro.consultar(chave) for chave, _ in itens]
    finally:
        registro._db.rollback()
    estados = grafo.propagar((estado for _, estado in itens), 4, estrategia=estrategia)
    return tuple(zip((chave for chave, _ in itens), historicos, apoios, estados, strict=True))


def ensaio(estrato, politica, pasta):
    n, edges, claims, keys, seeds = carga(estrato)
    banco = pasta / 'registro.db'
    ini = perf_counter()
    blob = compactar(claims, modo='plano' if politica == 'plano' else 'adaptativo')
    arquivo = Arquivo(blob)
    grafo = LoteRelacional(n, edges)
    registro = RegistroContinuo(banco)
    sessao = SessaoComposta(arquivo, grafo, registro)
    criacao = perf_counter() - ini
    def atualizar(lote):
        ini_wall, ini_cpu = perf_counter(), process_time()
        ativa = lote % 64 == 63
        for i, k in enumerate(keys):
            if lote == -1:
                registro.observar(f'P{i}', k, 1, fonte='P')
                registro.observar(f'N{i}', k, -1, fonte='N')
            else:
                registro.revisar(f'R{lote}.{i}', f'N{i}', ativa=ativa, autor='A', motivo='teste')
                revisoes.append((i, ativa))
        atualizacoes.append((perf_counter() - ini_wall, process_time() - ini_cpu))

    estados = [bytes((n + 3) // 4) for _ in keys]
    historicos = {k: oracle_claims(claims, k) for k in keys}
    revisoes, atualizacoes, medidas, reaberturas = [], [], [], []
    total = lww_erros = conflitos = 0
    atualizar(-1)
    for lote in range(128):
        ordem = range(16) if lote % 2 == 0 else range(15, -1, -1)
        ausente = lote % 16
        itens = []
        for i in ordem:
            key = ('ausente', 'sem', 'liga', 'resultado') if i == ausente else keys[i]
            entrada = bytearray(estados[i])
            seed = seeds[i]
            entrada[seed // 4] |= 3 << (2 * (seed % 4))
            itens.append((key, bytes(entrada)))
        t, c = perf_counter(), process_time()
        if politica == 'composta':
            saida = sessao.consultar(itens, rodadas=4)
        else:
            saida = consulta_direta(arquivo, registro, grafo, itens,
                                    'csr' if politica == 'csr' else 'adaptativa')
        medidas.append((perf_counter() - t, process_time() - c))
        revisao_por_indice = dict(revisoes)
        for i, (key, entrada), resultado in zip(ordem, itens, saida, strict=True):
            if politica == 'composta':
                chave, hist, apoio, estado = (resultado.chave, resultado.historico,
                                              resultado.apoio, resultado.ativacao)
            else:
                chave, hist, apoio, estado = resultado
            assert chave == key
            assert hist == historicos.get(key, ('desconhecido', ()))
            esperado = (0, 0) if i == ausente else (1, int(revisao_por_indice.get(i, True)))
            assert (apoio.favoraveis, apoio.contrarias) == esperado
            assert estado == oracle_state(n, edges, entrada)
            estados[i] = estado
            conflitos += esperado == (1, 1)
            lww_erros += apoio.estado != estado_lww(0, int(i != ausente))
            total += 1
        if lote % 32 == 31:
            atualizar(lote)
        if lote in (63, 127):
            t = perf_counter()
            apoio_antes = tuple(registro.consultar(k) for k in keys)
            registro.close()
            registro = RegistroContinuo(banco)
            assert tuple(registro.consultar(k) for k in keys) == apoio_antes
            sessao = SessaoComposta(arquivo, grafo, registro)
            reaberturas.append(perf_counter() - t)
    assert registro._db.execute('SELECT count(*) FROM observacao69').fetchone()[0] == 32
    assert registro._db.execute('SELECT count(*) FROM revisao69').fetchone()[0] == 64
    registro.close()
    return dict(estrato=estrato, politica=politica, nos=n, arestas=len(edges),
                alegacoes=len(claims), arquivo_modo=arquivo.modo, arquivo_bytes=len(blob),
                banco_bytes=banco.stat().st_size, csr_bytes=grafo._csr.bytes_dados,
                rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                construcao_s=criacao, consulta_s=medidas, atualizacao_s=atualizacoes,
                retornos=total, conflitos=conflitos, lww_erros=lww_erros,
                reaberturas_s=reaberturas)


def comum():
    perguntas, dados, oraculo = [], [], {}
    for i in range(32):
        sujeito = f'peca{i}'
        afirmativa = f'{sujeito} possui eixo?'
        ausente = f'{sujeito} possui asa?'
        dados.append(f'{sujeito} {"não " if i % 2 else ""}possui eixo')
        perguntas += [afirmativa, ausente]
        oraculo[afirmativa] = -1 if i % 2 else 1
        oraculo[ausente] = 0
    resultados = defaultdict(list)
    for repeticao in range(3):
        for classe in (V50, V60, V65, V70, None):
            nome = classe.__module__ if classe else 'dicionario'
            teia = classe() if classe else None
            if teia:
                teia.aprender('; '.join(dados))
            matriz, medidas = defaultdict(int), []
            try:
                for q in perguntas:
                    t = perf_counter()
                    resposta = teia.consultar_mensagem(q)['valor'] if teia else oraculo[q]
                    medidas.append(perf_counter() - t)
                    matriz[(oraculo[q], resposta)] += 1
            finally:
                if teia:
                    teia.close()
            resultados[nome].append(dict(repeticao=repeticao + 1, medidas_s=medidas,
                                         matriz=[[a,b,n] for (a,b),n in matriz.items()]))
    return resultados


def limite():
    maximum = 256 * 1024 * 1024
    resource.setrlimit(resource.RLIMIT_AS, (maximum, maximum))


def main():
    if len(sys.argv) > 1:
        with TemporaryDirectory(dir=OUT) as tmp:
            print(json.dumps(ensaio(sys.argv[1], sys.argv[2], Path(tmp)), ensure_ascii=False))
        return
    rows = []
    for i in range(3):
        for kind in ('local', 'hub'):
            for policy in POLICIES[i:] + POLICIES[:i]:
                cmd = [sys.executable, '-B', '-S', __file__, kind, policy]
                result = subprocess.run(cmd, check=True, text=True, capture_output=True,
                                        timeout=60, preexec_fn=limite)
                row = json.loads(result.stdout)
                assert row['rss_kib'] <= 256 * 1024
                rows.append(dict(row, repeticao=i + 1))
                print(i + 1, kind, policy, flush=True)
    (OUT / 'bruto.json').write_text(json.dumps(
        dict(ensaios=rows, comum=comum(), python=sys.version, sqlite=sqlite3.sqlite_version,
             plataforma=platform.platform()), ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()
