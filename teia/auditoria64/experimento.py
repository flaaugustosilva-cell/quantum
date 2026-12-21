"""Avaliação final independente e medição em processos Linux separados."""
import argparse
from collections import Counter
from dataclasses import asdict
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
from teia550 import Teia as V55
from teia640 import Contraste, Sonda, Teia as V64

SEMENTES = (64031, 64067, 64091, 64123, 64151)
CENARIOS = ('compativel', 'invertido', 'nulo', 'indistinguivel_positivo',
            'indistinguivel_negativo', 'observacional', 'outro_contexto',
            'contraditorio', 'duplicado', 'papeis', 'estrutura_diferente', 'oculto')
METODOS = ('v55', 'v64-sem-sondas', 'v64')
NOS = ('a', 'b', 'c', 'd')
PROBAS = (('a', 'b'), ('b', 'c'), ('a', 'd'))


def mundo(modelo, intervencao=()):
    """Oráculo booleano, com fixação exógena de uma variável por intervenção."""
    do = dict(intervencao)
    a = do.get('a', False)
    b = do.get('b', not a if modelo == 'invertido' else a)
    c = {'nulo': False, 'oculto': b and not a}.get(modelo, b)
    return {'a': a, 'b': b, 'c': do.get('c', c), 'd': do.get('d', a)}


def gerar(cenario, semente, tamanho=4):
    rng = random.Random(semente)
    nomes = rng.sample(range(10000), 2 * tamanho)
    origem = [f'no{i:04}' for i in nomes[:tamanho]]
    destino = [f'no{i:04}' for i in nomes[tamanho:]]
    modelo = {'invertido': 'invertido', 'nulo': 'nulo', 'oculto': 'oculto',
              'indistinguivel_negativo': 'oculto'}.get(cenario, 'propagação')
    fatos, papeis = [], {}
    for indice, dominio in enumerate((origem, destino)):
        # The role-annotation control contains two isomorphic paths per domain.
        if cenario == 'papeis':
            for i, no in enumerate(dominio):
                papeis[no] = f'canal{i // 4}-papel{i % 4}'
        if indice and cenario == 'estrutura_diferente':
            arcos = [(0, 1), (0, 2), (0, 3)]
        else:
            arcos = list(zip(range(3), range(1, 4)))
        if cenario == 'papeis':
            arcos += list(zip(range(4, 7), range(5, 8)))
        fatos.extend((dominio[a], 'faz parte de', dominio[b], 1) for a, b in arcos)
        if cenario != 'papeis':
            # Dense signed background, outside both the alignment and transferred relation.
            fatos.extend((a, 'inibe', b, -1 if (i + j) % 5 == 0 else 1)
                         for i, a in enumerate(dominio[4:]) for j, b in enumerate(dominio[4:])
                         if i != j)
    origem_alvo = (origem[0], 'influencia', origem[2], 1)
    alvo = (destino[0], 'influencia', destino[2], 1)
    fatos.append(origem_alvo)
    fontes, contrastes = {}, []
    for lado, (dominio, tipo) in enumerate(((origem, 'propagação'), (destino, modelo))):
        nomes_ = dict(zip(NOS, dominio))
        for rep in range(2):
            fonte = f'estudo-{lado}-{rep}'
            unidade = f'grupo-{lado}-{0 if cenario == "duplicado" and lado else rep}'
            metodo = 'observacional' if lado and cenario == 'observacional' else 'intervencao'
            fontes[fonte] = (unidade, metodo)
            for a, b in PROBAS:
                if cenario.startswith('indistinguivel'):
                    continue
                sonda = Sonda(nomes_[a], nomes_[b], 'protocolo-binário')
                controle = mundo(tipo, ((a, False),))[b]
                tratamento = mundo(tipo, ((a, True),))[b]
                contexto = 'modo-secundário' if lado and cenario == 'outro_contexto' else 'modo-principal'
                if lado and rep and cenario == 'contraditorio' and (a, b) == ('b', 'c'):
                    controle, tratamento = tratamento, controle
                contrastes.append(Contraste(sonda, contexto, fonte, controle, tratamento))
    rng.shuffle(fatos)
    rng.shuffle(contrastes)
    niveis = [mundo(modelo, (('a', v),))['c'] for v in (False, True)]
    return {'cenario': cenario, 'semente': semente, 'origem': origem, 'destino': destino,
            'fatos': fatos, 'papeis': papeis, 'fontes': fontes,
            'contrastes': [asdict(c) for c in contrastes], 'chave': origem_alvo[:3],
            'sondas': [asdict(Sonda(origem[NOS.index(a)], origem[NOS.index(b)], 'protocolo-binário'))
                       for a, b in PROBAS],
            'referencia': [alvo] if niveis == [False, True] else [],
            'modelo_destino': modelo, 'controle_e_tratamento_alvo_retirado': niveis}


def preparar(t, caso):
    with t.db:
        ids = {no: t.id(no, criar=True) for no in caso['origem'] + caso['destino']}
        t.db.executemany('INSERT INTO fato VALUES (?,?,?,?,1)',
                         ((ids[a], r, ids[b], s) for a, r, b, s in caso['fatos']))


def argumentos(caso, modo):
    comuns = dict(ancoras=['faz parte de'], transferiveis=['influencia'])
    if modo == 'v55':
        return comuns
    contrastes = tuple(Contraste(Sonda(**c['sonda']), c['contexto'], c['fonte'],
                                 c['controle'], c['tratamento'])
                       for c in caso['contrastes']) if modo == 'v64' else ()
    return {**comuns, 'contexto': 'modo-principal', 'fontes': caso['fontes'],
            'papeis': caso['papeis'], 'contrastes': contrastes,
            'planos': {tuple(caso['chave']): tuple(Sonda(**s) for s in caso['sondas'])}}


def chamada(t, caso, modo, args):
    metodo = t.transferir_conhecimento if modo == 'v55' else t.transferir_hipoteses
    return metodo(caso['origem'], caso['destino'], **args)


def qualidade():
    for cenario in CENARIOS:
        for semente in SEMENTES:
            caso = gerar(cenario, semente, 8 if cenario == 'papeis' else 4)
            t = V64()
            try:
                preparar(t, caso)
                r = {modo: chamada(t, caso, modo, argumentos(caso, modo)) for modo in METODOS}
            finally:
                t.close()
            yield {'caso': caso, 'resultados': r}


def pico():
    for l in Path('/proc/self/status').read_text().splitlines():
        if l.startswith('VmHWM:'):
            return int(l.split()[1]) * 1024
    raise RuntimeError('VmHWM ausente')


def medir(banco, arquivo, modo):
    inicio, cpu = time.perf_counter_ns(), time.process_time_ns()
    caso = json.loads(Path(arquivo).read_text())
    args = argumentos(caso, modo)
    carga_parede, carga_cpu = time.perf_counter_ns() - inicio, time.process_time_ns() - cpu
    classe = V55 if modo == 'v55' else V64
    t = classe(banco)
    try:
        amostras = []
        for _ in range(5):
            inicio, cpu = time.perf_counter_ns(), time.process_time_ns()
            r = chamada(t, caso, modo, args)
            amostras.append({'parede_ns': time.perf_counter_ns() - inicio,
                             'cpu_ns': time.process_time_ns() - cpu})
        return {'amostras': amostras, 'rss_bytes': pico(), 'sqlite_bytes': Path(banco).stat().st_size,
                'arquivo_entrada_bytes': Path(arquivo).stat().st_size,
                'carga_parede_ns': carga_parede, 'carga_cpu_ns': carga_cpu,
                'resultado': r}
    finally:
        t.close()


def escala():
    with tempfile.TemporaryDirectory(dir=RAIZ) as pasta:
        for n in (8, 64):
            caso = gerar('compativel', SEMENTES[0], n)
            banco, entrada = Path(pasta) / f'{n}.db', Path(pasta) / f'{n}.json'
            t = V64(banco)
            try:
                preparar(t, caso)
            finally:
                t.close()
            # The common input is the domain selection. Graph rows are already in SQLite.
            entrada_caso = {k: caso[k] for k in ('origem', 'destino', 'papeis', 'fontes',
                                                 'contrastes', 'chave', 'sondas')}
            mapa_comum = {k: entrada_caso[k] for k in ('origem', 'destino')}
            arq_v55 = Path(pasta) / f'{n}-v55.json'
            arq_v55.write_text(json.dumps(mapa_comum, ensure_ascii=False))
            entrada.write_text(json.dumps(entrada_caso, ensure_ascii=False))
            for rep in range(3):
                for modo in (('v55', 'v64') if rep % 2 == 0 else ('v64', 'v55')):
                    saida = subprocess.check_output(
                        [sys.executable, '-B', '-S', __file__, '--filho', str(banco),
                         str(arq_v55 if modo == 'v55' else entrada), modo], text=True)
                    yield {'modo': modo, 'nos_por_dominio': n, 'rep': rep,
                           'arestas_total': len(caso['fatos']), **json.loads(saida)}


def resumo_qualidade(linhas, modo):
    totais = Counter(dict(tp=0, fp=0, fn=0, propostas=0, incompatibilidades=0,
                          incompatibilidades_incorretas=0, estrutural=0))
    for x in linhas:
        gold = {tuple(p) for p in x['caso']['referencia']}
        r = x['resultados'][modo]
        predito = {tuple(p['proposicao']) for p in r['propostas']}
        incompat = [d for d in r.get('decisoes', ()) if d['estado'] == 'incompatível']
        totais.update(tp=len(gold & predito), fp=len(predito - gold), fn=len(gold - predito),
                      propostas=len(predito), incompatibilidades=len(incompat),
                      incompatibilidades_incorretas=sum(tuple(d['proposicao']) in gold for d in incompat),
                      estrutural=r.get('candidatos_estruturais', len(predito)))
    tp, fp, fn = (totais[k] for k in ('tp', 'fp', 'fn'))
    return {**totais, 'casos': len(linhas), 'precisao': tp / (tp + fp) if tp + fp else None,
            'revocacao': tp / (tp + fn) if tp + fn else None,
            'f1': 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else None,
            'cobertura_propostas': totais['propostas'] / len(linhas),
            'cobertura_decisiva': (totais['propostas'] + totais['incompatibilidades']) / len(linhas)}


def resumo_escala(runs):
    return {'primeira_ms': statistics.median(x['amostras'][0]['parede_ns'] for x in runs) / 1e6,
            'quente_ms': statistics.median(a['parede_ns'] for x in runs for a in x['amostras'][1:]) / 1e6,
            'cpu_quente_ms': statistics.median(a['cpu_ns'] for x in runs for a in x['amostras'][1:]) / 1e6,
            'carga_ms': statistics.median(x['carga_parede_ns'] for x in runs) / 1e6,
            'rss_max_bytes': max(x['rss_bytes'] for x in runs),
            'sqlite_bytes': runs[0]['sqlite_bytes'], 'arquivo_entrada_bytes': runs[0]['arquivo_entrada_bytes']}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--filho', nargs=3)
    args = p.parse_args()
    if args.filho:
        print(json.dumps(medir(*args.filho), ensure_ascii=False))
    else:
        q, custos = list(qualidade()), list(escala())
        resumo = {m: {c: resumo_qualidade([x for x in q if c in ('todos', x['caso']['cenario'])], m)
                      for c in ('todos', *CENARIOS)} for m in METODOS}
        tempos = {m: {n: resumo_escala([x for x in custos if x['modo'] == m and x['nos_por_dominio'] == n])
                      for n in (8, 64)} for m in ('v55', 'v64')}
        print(json.dumps({'ambiente': {'sistema': platform.platform(), 'python': platform.python_version(),
                                       'sqlite': sqlite3.sqlite_version},
                          'qualidade': q, 'custos': custos, 'resumo': resumo,
                          'resumo_desempenho': tempos}, indent=2, ensure_ascii=False))
