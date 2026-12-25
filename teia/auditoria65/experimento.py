"""Oráculo independente, comparação de políticas e tempos isolados."""
import argparse
from collections import Counter
from dataclasses import asdict
from itertools import product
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
from teia540 import Teia as V54
from teia650 import Experimento, SessaoCausal, Teia

SEMENTES = (65011, 65027, 65071, 65101, 65129)
CENARIOS = ('mascarado', 'inerte', 'parcial', 'passivo_informativo',
            'fora_revelavel', 'fora_alias')
POLITICAS = ('ativa', 'aleatoria', 'passiva')
CONTEXTOS = {f'c{int(a)}{int(c)}': {'ambiente': a, 'carga': c, 'zero': False}
             for a, c in product((False, True), repeat=2)}
LEITURAS = ('resposta', 'sentinela')


def indice(x, t, carga):
    if x == t:
        return 4 + 2 * int(x) + int(carga)
    return 2 * int(t) + int(carga)


def oraculo(mascara, exogeno, fixacoes, fora=False):
    """Consulta uma tabela externa, sem passagem pelo compilador do motor."""
    do = dict(fixacoes)
    x = do.get('chave', exogeno['ambiente'])
    t = do.get('trava', exogeno['ambiente'])
    y = bool((mascara >> indice(x, t, exogeno['carga'])) & 1)
    return {'resposta': y, 'sentinela': not y if fora and x != t else y}


def modelo(mascara):
    termos = [dict(chave=x, trava=t, carga=c) for x, t, c in product((False, True), repeat=3)
              if mascara & (1 << indice(x, t, c))]
    return {'chave': [{'ambiente': True}], 'trava': [{'ambiente': True}],
            'visor': [{'carga': True}], 'resposta': termos or [{'zero': True}],
            'sentinela': [{'resposta': True}]}


def gerar(cenario, semente, n=None):
    rng = random.Random(semente)
    alvos = {x: (False, True) for x in ('chave', 'trava', 'visor')}
    escopo = sorted(CONTEXTOS)
    fora = cenario == 'fora_revelavel'
    if n is not None:
        mascaras = list(range(n))
        verdade = rng.choice(mascaras)
    elif cenario == 'passivo_informativo':
        mascaras = [x << 4 for x in range(16)]
        verdade = rng.choice(mascaras)
    elif cenario == 'fora_alias':
        mascaras = list(range(4))
        verdade = 4 | rng.choice(mascaras)
    else:
        mascaras = list(range(16))
        verdade = rng.choice(mascaras)
    if cenario == 'inerte':
        alvos = {'visor': (False, True)}
    if cenario in ('parcial', 'fora_alias'):
        alvos = {'chave': (False, True), 'visor': (False, True)}
        escopo = ['c00', 'c01']
    ids = rng.sample(range(1000), len(mascaras))
    rotulos = {mask: f'hipotese-{i:03d}' for i, mask in zip(ids, mascaras, strict=True)}
    hipoteses = {rotulos[x]: modelo(x) for x in mascaras}
    publico = {'hipoteses': hipoteses, 'contextos': CONTEXTOS, 'alvos': alvos,
               'leituras': LEITURAS, 'max_fixacoes': 2, 'contextos_experimentais': escopo}
    oculto = {'tabela': verdade, 'fora': fora, 'id': None if fora else rotulos.get(verdade),
              'tabelas_candidatas': {v: k for k, v in rotulos.items()}}
    return publico, oculto


def run(publico, obter, politica, semente):
    """As políticas só veem especificação pública e leituras da ação executada."""
    s = SessaoCausal(**publico)
    rng = random.Random(semente + 1)
    passivos = iter(sorted(publico['contextos'])[1:])
    x = Experimento('c00', ())
    s.observar(x.contexto, obter(x), fonte='calibração sintética')
    inicial = s.diagnosticar()
    passos, parada = [], 'orçamento'
    for _ in range(4):
        if len(s.sobreviventes) <= 1:
            parada = 'zero ou um sobrevivente'
            break
        if politica == 'passiva':
            contexto = next(passivos, None)
            if contexto is None:
                parada = 'contextos passivos esgotados'
                break
            x = Experimento(contexto, ())
            s.observar(contexto, obter(x), fonte='observação sintética')
        else:
            if politica == 'ativa':
                escolha = s.sugerir()
                if escolha is None:
                    parada = 'nenhuma intervenção discriminante'
                    break
                x = escolha['experimento']
                passos.append({'pares_previstos': escolha['pares_separados'],
                               'particao_prevista': escolha['tamanhos_previstos'],
                               'experimento': asdict(x)})
            else:
                opcoes = s.disponiveis()
                if not opcoes:
                    parada = 'intervenções esgotadas'
                    break
                x = rng.choice(opcoes)
            s.registrar_intervencao(x, obter(x), fonte='intervenção sintética')
    return {'inicial': inicial, 'final': s.diagnosticar(), 'passos_ativos': passos,
            'parada': parada, 'historico': [asdict(x) for x in s.historico]}


def identificavel(publico, oculto):
    """Auditoria exaustiva independente. Nunca entregue ao seletor."""
    if oculto['id'] is None:
        return False
    alvos = tuple(publico['alvos'])
    testes = [Experimento(c, ()) for c in publico['contextos']]
    # Exhaustive filter is intentionally separate from the planning enumerator.
    for c, fixas in product(publico['contextos_experimentais'],
                            product((None, False, True), repeat=len(alvos))):
        pares = tuple((n, v) for n, v in zip(alvos, fixas, strict=True) if v is not None)
        if 1 <= len(pares) <= publico['max_fixacoes']:
            testes.append(Experimento(c, pares))
    def assinatura(m):
        return tuple(tuple(oraculo(m, CONTEXTOS[e.contexto], e.fixacoes).values()) for e in testes)
    real = assinatura(oculto['tabela'])
    return sum(assinatura(m) == real for m in oculto['tabelas_candidatas'].values()) == 1


def qualidade():
    for cenario, semente in product(CENARIOS, SEMENTES):
        publico, oculto = gerar(cenario, semente)

        def obter(x):
            return oraculo(oculto['tabela'], CONTEXTOS[x.contexto], x.fixacoes, fora=oculto['fora'])

        yield {'cenario': cenario, 'semente': semente, 'problema': publico,
               'referencia': oculto, 'identificavel': identificavel(publico, oculto),
               'resultados': {p: run(publico, obter, p, semente) for p in POLITICAS}}


def metricas(casos, politica):
    contagem = Counter(dict(tp=0, fp=0, fn=0, identificaveis=0, acertos_identificaveis=0))
    intervencoes, observacoes, estados = [], [], Counter()
    for x in casos:
        r = x['resultados'][politica]
        final = r['final']
        alvo = x['referencia']['id']
        unica = final['estado'] == 'identificada_no_conjunto'
        correta = unica and final['sobreviventes'][0] == alvo
        contagem.update(tp=int(correta), fp=int(unica and not correta),
                        fn=int(alvo is not None and not correta),
                        identificaveis=int(x['identificavel']),
                        acertos_identificaveis=int(x['identificavel'] and correta))
        i = sum(h['tipo'] == 'intervenção' for h in r['historico'])
        intervencoes.append(i)
        observacoes.append(len(r['historico']) - i)
        estados[final['estado']] += 1
    tp, fp, fn = (contagem[k] for k in ('tp', 'fp', 'fn'))
    return {**contagem, 'casos': len(casos), 'precisao': tp / (tp + fp) if tp + fp else None,
            'revocacao': tp / (tp + fn) if tp + fn else None,
            'f1': 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else None,
            'cobertura': (tp + fp) / len(casos),
            'cobertura_correta_identificavel': (contagem['acertos_identificaveis'] / contagem['identificaveis']
                                              if contagem['identificaveis'] else None),
            'intervencoes_total': sum(intervencoes), 'intervencoes_mediana': statistics.median(intervencoes),
            'observacoes_total': sum(observacoes), 'estados': estados}


def ponte_v54_v64():
    from auditoria64.experimento import argumentos, chamada, gerar as gerar64, preparar

    resultados = []
    regras = {
        'propagação': {'b': [{'a': True}], 'c': [{'b': True}]},
        'cancelamento': {'b': [{'a': True}], 'c': [{'b': True, 'a': False}]},
    }
    for cenario in ('compativel', 'oculto'):
        caso = gerar64(cenario, 64031)
        t, v54 = Teia(), V54()
        try:
            preparar(t, caso)
            v64 = chamada(t, caso, 'v64', argumentos(caso, 'v64'))
            s = t.planejar_causal(regras, {'bancada': {'a': False}}, leituras=('c',),
                                  alvos={'a': (False, True), 'b': (False, True)})
            s.observar('bancada', {'c': False}, fonte='controle legado')
            e = s.sugerir()['experimento']
            previsoes = {k: v54.contrafactual(r, {'a': False}, dict(e.fixacoes))['alternativo']['c']
                         for k, r in regras.items()}
            leitura = caso['controle_e_tratamento_alvo_retirado']
            assert e.fixacoes == (('a', True),)
            s.registrar_intervencao(e, {'c': leitura[1]}, fonte='modelo retido da v64')
            resultados.append({'cenario': cenario, 'propostas_v64': v64['propostas'],
                               'previsoes_v54_modelos_fornecidos': previsoes, 'experimento_v65': asdict(e),
                               'medida_retida': leitura[1], 'estado_v65': s.diagnosticar()})
        finally:
            t.close()
            v54.close()
    return resultados


def pico():
    for l in Path('/proc/self/status').read_text().splitlines():
        if l.startswith('VmHWM:'):
            return int(l.split()[1]) * 1024
    raise RuntimeError('VmHWM ausente')


def medir(entrada, banco):
    publica = json.loads(Path(entrada).read_text())
    teia = Teia(banco)
    try:
        ini, cpu = time.perf_counter_ns(), time.process_time_ns()
        s = teia.planejar_causal(**publica)
        montagem = {'parede_ns': time.perf_counter_ns() - ini, 'cpu_ns': time.process_time_ns() - cpu}
        alternativas = len(s.disponiveis())
        amostras = []
        for _ in range(5):
            ini, cpu = time.perf_counter_ns(), time.process_time_ns()
            e = s.sugerir()
            amostras.append({'parede_ns': time.perf_counter_ns() - ini,
                             'cpu_ns': time.process_time_ns() - cpu})
        s.observar('c00', {'resposta': False, 'sentinela': False}, fonte='calibração')
        assert e is not None
        s.registrar_intervencao(e['experimento'], {'resposta': False, 'sentinela': False}, fonte='medida')
        return {'montagem': montagem, 'amostras': amostras, 'rss_bytes': pico(),
                'sqlite_bytes': Path(banco).stat().st_size, 'problema_bytes': Path(entrada).stat().st_size,
                'alternativas': alternativas,
                'historico_bytes': len(json.dumps([asdict(x) for x in s.historico]).encode()),
                'diagnostico': s.diagnosticar()}
    finally:
        teia.close()


def escala():
    with tempfile.TemporaryDirectory(dir=RAIZ) as pasta:
        for n in (16, 64):
            publico, _ = gerar('mascarado', SEMENTES[0], n)
            entrada, banco = Path(pasta) / f'{n}.json', Path(pasta) / f'{n}.db'
            entrada.write_text(json.dumps(publico))
            t = Teia(banco)
            t.close()
            for rep in range(3):
                bruto = subprocess.check_output(
                    [sys.executable, '-B', '-S', __file__, '--filho', str(entrada), str(banco)], text=True)
                yield {'hipoteses': n, 'rep': rep, **json.loads(bruto)}


def tempos(runs):
    return {'montagem_ms': statistics.median(r['montagem']['parede_ns'] for r in runs) / 1e6,
            'primeira_ms': statistics.median(r['amostras'][0]['parede_ns'] for r in runs) / 1e6,
            'quente_ms': statistics.median(a['parede_ns'] for r in runs for a in r['amostras'][1:]) / 1e6,
            'cpu_quente_ms': statistics.median(a['cpu_ns'] for r in runs for a in r['amostras'][1:]) / 1e6,
            'rss_max_bytes': max(r['rss_bytes'] for r in runs),
            **{k: runs[0][k] for k in ('alternativas', 'sqlite_bytes', 'problema_bytes', 'historico_bytes')}}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--filho', nargs=2)
    args = p.parse_args()
    if args.filho:
        print(json.dumps(medir(*args.filho), ensure_ascii=False))
    else:
        q, custos = list(qualidade()), list(escala())
        resumo = {p: {c: metricas([x for x in q if c in ('todos', x['cenario'])], p)
                      for c in ('todos', *CENARIOS)} for p in POLITICAS}
        print(json.dumps({'ambiente': {'sistema': platform.platform(), 'python': platform.python_version(),
                                       'sqlite': sqlite3.sqlite_version},
                          'qualidade': q, 'resumo': resumo, 'ponte_v54_v64': ponte_v54_v64(),
                          'custos': custos, 'resumo_desempenho': {
                              n: tempos([x for x in custos if x['hipoteses'] == n]) for n in (16, 64)}},
                         indent=2, ensure_ascii=False))
