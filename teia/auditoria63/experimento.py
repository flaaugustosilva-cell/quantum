"""Conjuntos finais sintéticos, comparação direta e medição isolada em Linux."""
import argparse
from collections import Counter
import json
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
from teia530 import Teia as V53
from teia630 import Teia as V63

SEMENTES = (63037, 63073, 63101, 63113, 63127)
CENARIOS = ('amostragem', 'reversao', 'conflito', 'ausencia', 'oculto')
MODOS = ('v53', 'v53-descoberta', 'v63')


def gerar(cenario, semente, por_estrato=16):
    rng = random.Random(semente)
    fontes, linhas = {}, []
    gold = {('elasticidade', 'resiliência')}
    if cenario in ('amostragem', 'conflito', 'ausencia'):
        gold.add(('dureza', 'rigidez'))
    for p in ('descoberta', 'confirmacao'):
        for g in range(2):
            for c in range(2):
                fonte = f'{p}-observatório-{g}{c}'
                fontes[fonte] = (p, f'campo-{g}', f'estação-{c}')
                unidades = list(range(por_estrato))
                rng.shuffle(unidades)
                for pos, i in enumerate(unidades):
                    no = f'{fonte}-unidade-{pos}'
                    x, y = 1 - 2 * (i % 2), 1 - 2 * ((i // 2) % 2)
                    atributos = [('elasticidade', x), ('resiliência', x)]
                    if cenario in ('amostragem', 'escala'):
                        atributos += [('crachá', 2 * g - 1), ('remessa', 2 * g - 1)]
                        if cenario == 'amostragem':
                            atributos += [('horário', 2 * c - 1), ('calendário', 2 * c - 1),
                                          ('ordem', 2 * (c ^ g) - 1), ('cronograma', 2 * (c ^ g) - 1),
                                          ('dureza', y), ('rigidez', y)]
                    elif cenario == 'reversao':
                        atributos += [('contrapeso', y), ('pressão', y if p == 'descoberta' else -y)]
                    elif cenario == 'conflito':
                        atributos += [('dureza', y), ('rigidez', y)]
                        if p == 'confirmacao' and i % 4 in (0, 1):
                            atributos.append(('rigidez', -y))
                    elif cenario == 'ausencia':
                        atributos += [('dureza', y), ('rigidez', y)]
                        atributos = [a for a in atributos if a[0] not in ('dureza', 'rigidez') or a[1] > 0]
                    elif cenario == 'oculto':
                        # Hidden nuisance is stable across all observed variables.
                        atributos += [('rubrica', y), ('selo', y)]
                    linhas.extend((no, 'possui', a, s, fonte) for a, s in atributos)
    return fontes, linhas, gold


def inserir(t, linhas):
    with t.db:
        t.db.executemany('INSERT INTO alegacao VALUES (?,?,?,?,?)', linhas)


def avaliar(banco, modo, fontes, max_alegacoes):
    t = (V63 if modo == 'v63' else V53)(banco)
    try:
        if modo == 'v63':
            return t.formar_conceitos_estaveis(fontes, max_alegacoes=max_alegacoes)
        return t.formar_conceitos(max_alegacoes=max_alegacoes)
    finally:
        t.close()


def metricas(gold, pred):
    tp, fp, fn = len(gold & pred), len(pred - gold), len(gold - pred)
    return {'tp': tp, 'fp': fp, 'fn': fn, 'precisao': tp / (tp + fp) if tp + fp else None,
            'revocacao': tp / (tp + fn) if tp + fn else None,
            'f1': 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else None}


def qualidade():
    for cenario in CENARIOS:
        for semente in SEMENTES:
            fontes, linhas, gold = gerar(cenario, semente)
            t = V63()
            d = V53()
            try:
                inserir(t, linhas)
                inserir(d, [x for x in linhas if fontes[x[-1]][0] == 'descoberta'])
                r = {'v53': t.formar_conceitos(), 'v53-descoberta': d.formar_conceitos(),
                     'v63': t.formar_conceitos_estaveis(fontes)}
            finally:
                t.close()
                d.close()
            universo = r['v63']['candidatos']
            resultados = {}
            for modo, dados in r.items():
                pred = {tuple(x['atributos']) for x in dados['conceitos']}
                descobertos = ({tuple(x['atributos']) for x in r['v63']['conceitos']}
                              | {tuple(x['atributos']) for x in r['v63']['abstencoes']}
                              | {tuple(x) for x in r['v63']['fora_do_limite']})
                resultados[modo] = {**metricas(gold, pred), 'aceitos_na_descoberta': len(pred & descobertos),
                                    'cobertura': len(pred & descobertos) / universo if universo else None,
                                    'resultado': dados}
            yield {'cenario': cenario, 'semente': semente, 'fontes': fontes,
                   'referencia': sorted(gold), 'alegacoes': len(linhas), 'universo': universo,
                   'modos': resultados}


def pico_bytes():
    for l in Path('/proc/self/status').read_text().splitlines():
        if l.startswith('VmHWM:'):
            return int(l.split()[1]) * 1024
    raise RuntimeError('VmHWM indisponível')


def medir(banco, modo, meta, limite):
    fontes = json.loads(Path(meta).read_text())
    classe = V63 if modo == 'v63' else V53
    t = classe(banco)
    try:
        amostras = []
        for _ in range(5):
            ini, cpu = time.perf_counter_ns(), time.process_time_ns()
            if modo == 'v63':
                r = t.formar_conceitos_estaveis(fontes, max_alegacoes=limite)
            else:
                r = t.formar_conceitos(max_alegacoes=limite)
            amostras.append({'parede_ns': time.perf_counter_ns() - ini,
                             'cpu_ns': time.process_time_ns() - cpu})
        return {'amostras': amostras, 'rss_bytes': pico_bytes(),
                'disco_bytes': Path(banco).stat().st_size,
                'saida': r}
    finally:
        t.close()


def escala():
    with tempfile.TemporaryDirectory(dir=RAIZ) as d:
        pasta = Path(d)
        for n in (1024, 4096):
            fontes, linhas, _ = gerar('escala', SEMENTES[0], n // 8)
            mapa = pasta / 'fontes.json'
            mapa.write_text(json.dumps(fontes))
            bancos = {'v53': pasta / f'{n}-completo.db',
                      'v53-descoberta': pasta / f'{n}-descoberta.db'}
            bancos['v63'] = bancos['v53']
            for modo in ('v53', 'v53-descoberta'):
                t = V53(bancos[modo])
                try:
                    inserir(t, linhas if modo == 'v53' else
                            [x for x in linhas if fontes[x[-1]][0] == 'descoberta'])
                finally:
                    t.close()
            for rep in range(3):
                for modo in MODOS[rep:] + MODOS[:rep]:
                    bruto = subprocess.check_output(
                        [sys.executable, '-B', '-S', __file__, '--filho', str(bancos[modo]),
                         modo, str(mapa), str(len(linhas))], text=True)
                    yield {'modo': modo, 'entidades_base_completa': n,
                           'alegacoes_base_completa': len(linhas), 'rep': rep, **json.loads(bruto)}


def resumo(q, custos):
    agregado = {}
    for modo in MODOS:
        grupos = {}
        for cenario in ('todos', *CENARIOS):
            linhas = [x for x in q if cenario in ('todos', x['cenario'])]
            a = Counter()
            for linha in linhas:
                r = linha['modos'][modo]
                for k in ('tp', 'fp', 'fn', 'aceitos_na_descoberta'):
                    a[k] += r[k]
                a['universo'] += linha['universo']
            tp, fp, fn = (a[k] for k in ('tp', 'fp', 'fn'))
            grupos[cenario] = {**a, 'precisao': tp / (tp + fp) if tp + fp else None,
                               'revocacao': tp / (tp + fn), 'f1': 2 * tp / (2 * tp + fp + fn),
                               'cobertura': a['aceitos_na_descoberta'] / a['universo']}
        agregado[modo] = {'qualidade': grupos, 'escala': {}}
        for n in (1024, 4096):
            runs = [r for r in custos if r['modo'] == modo and r['entidades_base_completa'] == n]
            agregado[modo]['escala'][n] = {
                'primeira_ms': statistics.median(r['amostras'][0]['parede_ns'] for r in runs) / 1e6,
                'quente_ms': statistics.median(a['parede_ns'] for r in runs for a in r['amostras'][1:]) / 1e6,
                'cpu_quente_ms': statistics.median(a['cpu_ns'] for r in runs for a in r['amostras'][1:]) / 1e6,
                'rss_max_bytes': max(r['rss_bytes'] for r in runs),
                'disco_bytes': runs[0]['disco_bytes'],
            }
    return agregado


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--filho', nargs=4)
    args = p.parse_args()
    if args.filho:
        banco, modo, meta, limite = args.filho
        print(json.dumps(medir(banco, modo, meta, int(limite)), ensure_ascii=False))
    else:
        q, custos = list(qualidade()), list(escala())
        ambiente = {'plataforma': platform.platform(), 'python': platform.python_version(),
                    'sqlite': sqlite3.sqlite_version}
        print(json.dumps({'ambiente': ambiente, 'qualidade': q, 'escala': custos,
                          'resumo': resumo(q, custos)}, ensure_ascii=False, indent=2))
