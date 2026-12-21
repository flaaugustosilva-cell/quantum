"""Replay pareado, oráculo externo, coleta guiada e custo de revisão."""
import argparse
from collections import Counter
from dataclasses import asdict
import json
from math import log
import platform
import random
import sqlite3
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from teia650 import Experimento, SessaoCausal
from teia660 import Fonte, SessaoRevisavel, Teia

SEMENTES = (66029, 66047, 66071, 66103, 66137)
CENARIOS = ('limpo', 'ruido', 'correlacionadas', 'sensor_baixo', 'sensor_superestimado',
            'ausencia', 'contradicao', 'fora_detectavel', 'fora_indistinguivel')
LEITURAS = ('y', 'sentinela')
HIPOTESES = {
    'direto': {'y': [{'x': True}], 'sentinela': [{'y': True}]},
    'inverso': {'y': [{'x': False}], 'sentinela': [{'y': True}]},
    'nulo': {'y': [{'zero': True}], 'sentinela': [{'y': True}]},
}
ESPACO = {'hipoteses': HIPOTESES, 'contextos': {'bancada': {'x': False, 'zero': False}},
          'leituras': LEITURAS, 'alvos': {'x': (True,)}}


def oraculo(modelo, valor):
    tabelas = {'direto': (False, True), 'inverso': (True, False), 'nulo': (False, False),
               'fora_detectavel': (False, True), 'fora_indistinguivel': (True, True)}
    y = tabelas[modelo][int(valor)]
    return {'y': y, 'sentinela': not y if modelo == 'fora_detectavel' else y}


def evento(valor):
    return Experimento('bancada', (('x', True),) if valor else ())


def gerar(cenario, semente):
    rng = random.Random(semente)
    modelo = cenario if cenario.startswith('fora_') else rng.choice(('direto', 'inverso'))
    fontes, linhas = {}, []

    def registrar(x, q, *, inverter=False, ausente=False, unidades=None, ensaio=None,
                  leituras=LEITURAS):
        i = len(linhas)
        fonte = f'fonte-{i:02d}'
        verdade = oraculo(modelo, x)
        unidade = unidades if unidades is not None else fonte
        fontes[fonte] = Fonte(unidade, q)
        medidas = {y: None if ausente else verdade[y] ^ inverter for y in leituras}
        linhas.append({'experimento': asdict(evento(x)), 'ensaio': ensaio or f'ensaio-{i}',
                       'fonte': fonte, 'medidas': medidas, 'verdade': verdade})

    if cenario == 'limpo':
        for x in (False, True) * 3:
            registrar(x, .95)
    elif cenario == 'ruido':
        for x in (False, True) * 6:
            registrar(x, .75, inverter=rng.random() > .75, leituras=('y',))
    elif cenario == 'correlacionadas':
        for _ in range(6):
            registrar(True, .95, inverter=True, unidades='sensor-compartilhado', ensaio='ensaio-copiado')
        for x in (False, True) * 3:
            registrar(x, .95)
    elif cenario == 'sensor_baixo':
        for x in (False, True) * 2:
            registrar(x, .55, inverter=True, unidades='sensor-instavel')
        for x in (False, True) * 3:
            registrar(x, .90)
    elif cenario == 'sensor_superestimado':
        # The four apparent units share an undisclosed direction of failure.
        for x in (False, True) * 2:
            registrar(x, .98, inverter=True)
        for x in (False, True):
            registrar(x, .60)
    elif cenario == 'ausencia':
        registrar(False, .95, ausente=True)
        registrar(True, .95, ausente=True)
    elif cenario == 'contradicao':
        for x in (False, True) * 4:
            registrar(x, .75, inverter=(len(linhas) // 2) % 2 == 1)
    elif cenario == 'fora_detectavel':
        for _ in range(5):
            registrar(True, .95)
    elif cenario == 'fora_indistinguivel':
        # The separating operation x=True is outside the replayed space.
        for _ in range(5):
            registrar(False, .95)
    return modelo, fontes, linhas


def replay(cenario, fontes, linhas):
    publico = dict(ESPACO, alvos={} if cenario == 'fora_indistinguivel' else ESPACO['alvos'])
    rigido, rev = SessaoCausal(**publico), SessaoRevisavel(**publico, fontes=fontes)
    nomes = tuple(sorted(HIPOTESES))
    previsoes = []
    for r in linhas:
        x = Experimento(r['experimento']['contexto'],
                        tuple(tuple(v) for v in r['experimento']['fixacoes']))
        fonte = r['fonte']
        votos = {nome: v for nome, v in r['medidas'].items() if v is not None}
        for leitura, y in votos.items():
            sobreviventes = set(rigido.sobreviventes)
            sinais = rigido._assinaturas(x)
            bit = rigido._bits[leitura]
            p = (sum(bool(s & bit) for n, s in zip(nomes, sinais, strict=True) if n in sobreviventes)
                 / len(sobreviventes) if sobreviventes else .5)
            q = fontes[fonte].acuracia
            r_soft = rev.prever(x, leitura, fonte=fonte)
            previsoes.append({'ensaio': r['ensaio'], 'leitura': leitura, 'fonte': fonte,
                              'observada': y, 'verdade': r['verdade'][leitura],
                              'v65': p, 'v65_canal': (1 - q) + (2 * q - 1) * p,
                              'v66': r_soft['leitura_positiva'], 'latente_v66': r_soft['latente']})
        if x.fixacoes:
            if votos:
                rigido.registrar_intervencao(x, votos, fonte=fonte)
            rev.registrar_intervencao(x, r['medidas'], fonte=fonte)
        else:
            if votos:
                rigido.observar(x.contexto, votos, fonte=fonte)
            rev.observar(x.contexto, r['medidas'], fonte=fonte)
    d = rigido.diagnosticar()
    return {'v65': {'estado': d['estado'],
                    'preferida': d['sobreviventes'][0] if d['estado'] == 'identificada_no_conjunto' else None,
                    'sobreviventes': d['sobreviventes']},
            'v66': rev.diagnosticar(), 'previsoes': previsoes,
            'historico_v65': rigido.historico, 'historico_v66': rev.historico,
            'ensaios_distintos': len({x['ensaio'] for x in linhas}),
            'intervencoes_distintas': len({x['ensaio'] for x in linhas if x['experimento']['fixacoes']})}


def coletar(cenario):
    modelo = 'fora_detectavel' if cenario == 'fora_detectavel' else 'direto'
    fontes = {f'fonte-{i}': Fonte(f'unidade-{i}', .95) for i in range(5)}
    s = SessaoRevisavel(**ESPACO, fontes=fontes)
    acoes = []
    for i, fonte in enumerate(fontes):
        p = s.solicitar()
        if p is None:
            break
        x, leitura = p['experimento'], p['leitura']
        v = oraculo(modelo, bool(x.fixacoes))[leitura]
        # The first response in the noise witness is a held-out misread.
        m = {leitura: v ^ (cenario == 'ruido' and i == 0)}
        if x.fixacoes:
            s.registrar_intervencao(x, m, fonte=fonte)
        else:
            s.observar(x.contexto, m, fonte=fonte)
        acoes.append({**p, 'resultado_recebido': m, 'estado': s.diagnosticar()['estado']})
    return {'cenario': cenario, 'acoes': acoes, 'diagnostico': s.diagnosticar()}


def calibracao(dados, estilo, latente=False):
    pares = [(x[estilo], x['verdade' if latente else 'observada']) for x in dados]
    if not pares:
        return None
    faixas = [list() for _ in range(5)]
    for p, y in pares:
        faixas[min(4, int(5 * p))].append((p, y))
    ece = sum(abs(sum(p - y for p, y in b)) for b in faixas) / len(pares)
    return {'n': len(pares), 'brier': statistics.mean((p - y) ** 2 for p, y in pares),
            'log_loss': statistics.mean(-log(max(1e-12, p if y else 1 - p)) for p, y in pares),
            'ece': ece, 'faixas': [{'n': len(b), 'previsao': statistics.mean(p for p, _ in b),
                                    'frequencia': statistics.mean(y for _, y in b)} if b else {'n': 0}
                                   for b in faixas]}


def metricas(casos, modo):
    tp = fp = fn = 0
    estados = Counter()
    for x in casos:
        real, r = x['modelo'], x['resultado'][modo]
        pred = r['preferida']
        tp += pred == real
        fp += pred is not None and pred != real
        fn += real in HIPOTESES and pred != real
        estados[r['estado']] += 1
    return {'tp': tp, 'fp': fp, 'fn': fn, 'casos': len(casos), 'estados': estados,
            'precisao': tp / (tp + fp) if tp + fp else None,
            'revocacao': tp / (tp + fn) if tp + fn else None,
            'f1': 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else None,
            'cobertura': (tp + fp) / len(casos),
            'ensaios_distintos': sum(x['resultado']['ensaios_distintos'] for x in casos),
            'intervencoes_distintas': sum(x['resultado']['intervencoes_distintas'] for x in casos)}


def qualidade():
    for cenario in CENARIOS:
        for semente in SEMENTES:
            modelo, fontes, linhas = gerar(cenario, semente)
            yield {'cenario': cenario, 'semente': semente, 'modelo': modelo,
                   'fontes': fontes, 'leituras': linhas, 'resultado': replay(cenario, fontes, linhas)}


def pico():
    for l in Path('/proc/self/status').read_text().splitlines():
        if l.startswith('VmHWM:'):
            return int(l.split()[1]) * 1024
    raise RuntimeError('VmHWM ausente')


def medir(entrada, banco, modo):
    dado = json.loads(Path(entrada).read_text())
    fontes = {n: Fonte(**f) for n, f in dado['fontes'].items()}
    t = Teia(banco)
    try:
        s = (t.revisar_causal(**dado['publico'], fontes=fontes) if modo == 'v66'
             else t.planejar_causal(**dado['publico']))
        for i in range(64):
            fonte = f'fonte-{i}'
            if i % 2:
                x = Experimento('c00', (('chave', True),))
                s.registrar_intervencao(x, {'resposta': bool(i % 3)}, fonte=fonte)
            else:
                s.observar('c00', {'resposta': False}, fonte=fonte)
        tempos = []
        for _ in range(5):
            ini, cpu = time.perf_counter_ns(), time.process_time_ns()
            diagnostico = s.diagnosticar()
            tempos.append({'parede_ns': time.perf_counter_ns() - ini,
                           'cpu_ns': time.process_time_ns() - cpu})
        return {'amostras': tempos, 'rss_bytes': pico(), 'sqlite_bytes': Path(banco).stat().st_size,
                'entrada_bytes': Path(entrada).stat().st_size,
                'historico_bytes': len(json.dumps(s.historico, default=asdict).encode()),
                'diagnostico': diagnostico}
    finally:
        t.close()


def escala():
    from auditoria65.experimento import gerar as gerar65

    with tempfile.TemporaryDirectory(dir=RAIZ) as pasta:
        for n in (16, 64):
            publico, _ = gerar65('mascarado', 65011, n)
            fontes = {f'fonte-{i}': Fonte(f'unidade-{i}', .85) for i in range(64)}
            entrada, banco = Path(pasta) / f'{n}.json', Path(pasta) / f'{n}.db'
            entrada.write_text(json.dumps({'publico': publico, 'fontes': fontes}, default=asdict))
            t = Teia(banco)
            t.close()
            for rep in range(3):
                for modo in (('v65', 'v66') if rep % 2 == 0 else ('v66', 'v65')):
                    bruto = subprocess.check_output(
                        [sys.executable, '-B', '-S', __file__, '--filho', str(entrada), str(banco), modo],
                        text=True)
                    yield {'hipoteses': n, 'rep': rep, 'modo': modo, **json.loads(bruto)}


def resumo_tempos(runs):
    return {'primeira_ms': statistics.median(r['amostras'][0]['parede_ns'] for r in runs) / 1e6,
            'quente_ms': statistics.median(x['parede_ns'] for r in runs for x in r['amostras'][1:]) / 1e6,
            'cpu_quente_ms': statistics.median(x['cpu_ns'] for r in runs for x in r['amostras'][1:]) / 1e6,
            'rss_max_bytes': max(r['rss_bytes'] for r in runs),
            **{k: runs[0][k] for k in ('sqlite_bytes', 'entrada_bytes', 'historico_bytes')}}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--filho', nargs=3)
    args = p.parse_args()
    if args.filho:
        print(json.dumps(medir(*args.filho), default=asdict, ensure_ascii=False))
    else:
        q, custos = list(qualidade()), list(escala())
        resumo, cal = {}, {}
        for c in ('todos', *CENARIOS):
            casos = [x for x in q if c in ('todos', x['cenario'])]
            dados = [p for x in casos for p in x['resultado']['previsoes']]
            resumo[c] = {modo: metricas(casos, modo) for modo in ('v65', 'v66')}
            cal[c] = {modo: calibracao(dados, modo) for modo in ('v65', 'v65_canal', 'v66')}
            cal[c].update(v65_latente=calibracao(dados, 'v65', latente=True),
                          v66_latente=calibracao(dados, 'latente_v66', latente=True))
        print(json.dumps({'ambiente': {'plataforma': platform.platform(), 'python': platform.python_version(),
                                       'sqlite': sqlite3.sqlite_version},
                          'qualidade': q, 'resumo': resumo, 'calibracao': cal,
                          'coleta_guiada': [coletar(c) for c in ('ruido', 'fora_detectavel')],
                          'custos': custos, 'resumo_desempenho': {
                              modo: {n: resumo_tempos([r for r in custos
                                                       if r['hipoteses'] == n and r['modo'] == modo])
                                     for n in (16, 64)} for modo in ('v65', 'v66')}},
                         ensure_ascii=False, indent=2, default=asdict))
