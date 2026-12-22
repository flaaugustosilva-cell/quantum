"""Agrega a matriz preservando repetições no arquivo bruto."""
import argparse
import json
from collections import Counter
import statistics
from pathlib import Path

PASTA = Path(__file__).resolve().parent
REFERENCIA = (1, -1, 0, 0, 1, 1)


def razao(a, b):
    return a / b if b else None


def resumo(grupo, bases):
    quentes = [x for g in grupo for x in g['amostras'][1:]]
    completas = [x for x in quentes if not x['truncado']]
    tp = fp = fn = semantica = contexto = truncadas = corretas = 0
    for g in grupo:
        base = bases[g['rep'], g['sessao']]
        for i, (x, b) in enumerate(zip(g['amostras'], base['amostras'], strict=True)):
            semantica += x['semantica'] == b['semantica']
            corretas += x['semantica']['valor'] == REFERENCIA[i % len(REFERENCIA)]
            contexto += (not x['truncado'] and x.get('qualidade_contexto') != 'aproximado'
                         and x['contexto'] == b['contexto'])
            truncadas += x['truncado']
            obtido = {no for no, _ in x['contexto']} if not x['truncado'] else set()
            esperado = {no for no, _ in b['contexto']}
            tp += len(esperado & obtido)
            fp += len(obtido - esperado)
            fn += len(esperado - obtido)
    n = sum(len(g['amostras']) for g in grupo)
    saida = {'primeira_mediana_ms': statistics.median(g['amostras'][0]['parede_ns'] for g in grupo) / 1e6,
            'quente_mediana_ms': statistics.median(x['parede_ns'] for x in quentes) / 1e6,
            'quente_com_contexto_mediana_ms': (
                statistics.median(x['parede_ns'] for x in completas) / 1e6 if completas else None),
            'quente_p90_ms': statistics.quantiles([x['parede_ns'] for x in quentes], n=10)[8] / 1e6,
            'cpu_por_parede_quente': razao(sum(x['cpu_ns'] for x in quentes),
                                          sum(x['parede_ns'] for x in quentes)),
            'rss_max_mib': max(g['pico_rss_bytes'] for g in grupo) / 2**20,
            'resultados': n, 'logica_identica': semantica, 'logica_correta': corretas,
            'contexto_exato': contexto, 'truncamentos': truncadas,
            'tp': tp, 'fp': fp, 'fn': fn, 'precisao': razao(tp, tp + fp),
            'revocacao': razao(tp, tp + fn), 'f1': razao(2 * tp, 2 * tp + fp + fn)}
    amostras = [x for g in grupo for x in g['amostras']]
    if any(x.get('qualidade_contexto') for x in amostras):
        saida['qualidade'] = Counter(x['qualidade_contexto'] for x in amostras)
        saida['motores'] = Counter(x['motor'] or 'abstenção' for x in amostras)
        transicoes = []
        for g in grupo:
            estreias = [x for x in g['amostras'] if x.get('motor') == 'csr']
            if estreias:
                transicoes.append(estreias[0]['parede_ns'] / 1e6)
        saida['primeiro_csr_ms'] = transicoes
        saida['carga_snapshot_max_bytes'] = max(g['carga_snapshot_bytes'] or 0 for g in grupo)
    return saida


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('arquivo', nargs='?', type=Path, default=PASTA / 'bruto-matriz.json')
    dados = json.loads(p.parse_args().arquivo.read_text())
    totais = {}
    for tipo in dict.fromkeys(d['topologia'] for d in dados['resultados']):
        linhas = [d for d in dados['resultados'] if d['topologia'] == tipo]
        modos = dict.fromkeys(d['modo'] for d in linhas)
        bases = {(d['rep'], d['sessao']): d for d in linhas if d['modo'] == 'v50-c1'}
        grafo = next(d['grafo'] for d in linhas if 'grafo' in d)
        totais[tipo] = {'grafo': grafo}
        for sessao in (False, True):
            totais[tipo]['sessao' if sessao else 'reinicio'] = {
                modo: resumo([d for d in linhas if d['modo'] == modo and d['sessao'] == sessao], bases)
                for modo in modos}
    print(json.dumps({'ambiente': dados['ambiente'], 'topologias': totais},
                     indent=2, ensure_ascii=False))
