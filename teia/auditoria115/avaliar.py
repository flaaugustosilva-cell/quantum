"""Avaliação final da v115 (RETIDAS4 em três condições). As sementes saem do hash do candidato.

Em teia/: python -B auditoria115/avaliar.py > auditoria115/bruto.json
"""
import hashlib
import importlib.util
import json
from multiprocessing import Pool
from pathlib import Path
import platform
import random
from statistics import mean, median, quantiles
import sys
from time import perf_counter
import tracemalloc

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from pedidos115 import RETIDAS4, SOLTAS, SOLTAS_NOVAS, Instancia, todas_as_anteriores  # noqa: E402
sys.path.insert(0, str(AQUI.parent))
import teia1110  # noqa: E402
import teia1140  # noqa: E402
import teia1150  # noqa: E402

_lb = importlib.util.spec_from_file_location('linha_de_base_v111', AQUI.parent / 'auditoria111' / 'linha_de_base.py')
LB = importlib.util.module_from_spec(_lb)
_lb.loader.exec_module(LB)

SHA = hashlib.sha256(Path(teia1150.__file__).read_bytes()).hexdigest()
N = 30
NOTA = 'criar nota'
CONDICOES = {'puro': None, 'ensinada': SOLTAS, 'nova': SOLTAS_NOVAS}
REPETIDAS = {f.lower().strip('.?! ') for fs in RETIDAS4.values() for f in fs} & todas_as_anteriores()
METODOS = (('candidato', teia1150.Leitor), ('v114', teia1140.Leitor), ('v111', teia1110.Interprete), ('busca', LB.Busca), ('regras', LB.Regras))


def pares(inst):
    return [(f, a or teia1110.CONVERSA) for f, a in inst.treino]


def embaralhar(treino, semente):
    alvos = [a for _, a in treino]
    random.Random(semente).shuffle(alvos)
    return [(f, a) for (f, _), a in zip(treino, alvos)]


def contar(modelo, teste):
    acerto = erro = nao_sei = indevido = nota = 0
    respostas = []
    for frase, alvo in teste:
        certo = alvo or teia1110.CONVERSA
        r = modelo.interpretar(frase)
        respostas.append(r)
        if r == certo:
            acerto += 1
        elif r is None:
            nao_sei += 1
        else:
            erro += 1
            if r != teia1110.CONVERSA:
                indevido += 1
                nota += r.startswith(NOTA + ' ') and not certo.startswith(NOTA + ' ')
    n = len(teste)
    return dict(fracoes=[acerto / n, erro / n, nao_sei / n], indevidos=indevido, notas_indevidas=nota,
                respostas=respostas)


def instancia(i):
    semente = f'{SHA}:{i}'
    inst = Instancia(semente, RETIDAS4)
    treino = pares(inst)
    modelos = {nome: c(treino) for nome, c in METODOS}
    testes = {cond: inst.teste(soltas) for cond, soltas in CONDICOES.items()}
    return dict(i=i, testes=testes,
                **{cond: {nome: contar(m, teste) for nome, m in modelos.items()} for cond, teste in testes.items()},
                controle=contar(teia1150.Leitor(embaralhar(treino, semente)), testes['ensinada']))


def custos():
    treino, consulta, tamanho, pico = [], [], [], []
    for i in range(N):
        inst = Instancia(f'{SHA}:{i}', RETIDAS4)
        teste = inst.teste(SOLTAS)
        t = perf_counter()
        m = teia1150.Leitor(pares(inst))
        treino.append((perf_counter() - t) * 1e3)
        for frase, _ in teste:
            t = perf_counter()
            m.interpretar(frase)
            consulta.append((perf_counter() - t) * 1e6)
        tamanho.append(m.bytes_modelo())
    for i in range(N):
        inst = Instancia(f'{SHA}:{i}', RETIDAS4)
        teste = inst.teste(SOLTAS)
        tracemalloc.start()
        m = teia1150.Leitor(pares(inst))
        for frase, _ in teste:
            m.interpretar(frase)
        pico.append(tracemalloc.get_traced_memory()[1])
        tracemalloc.stop()
    return dict(treino_ms_p50=median(treino), treino_ms_p95=quantiles(treino, n=20)[-1],
                resposta_us_p50=median(consulta), resposta_us_p95=quantiles(consulta, n=20)[-1],
                bytes_modelo_mediana=median(tamanho), bytes_modelo_max=max(tamanho), pico_memoria_bytes_max=max(pico))


def utilidade(l, cond, metodo):
    f = l[cond][metodo]['fracoes']
    return f[0] - f[1]


def intervalo(valores, semente=115):
    r = random.Random(semente)
    boot = sorted(mean(r.choices(valores, k=len(valores))) for _ in range(10000))
    return [mean(valores), boot[250], boot[9749]]


def principal():
    if REPETIDAS:
        raise SystemExit(f'frases do teste já usadas antes: {sorted(REPETIDAS)}')
    custo = custos()
    with Pool() as p:
        linhas = p.map(instancia, range(N))
    total = N * len(linhas[0]['testes']['puro'])
    resumo, d = {}, {}
    for cond in CONDICOES:
        resumo[cond] = {m: dict(media=[mean(l[cond][m]['fracoes'][j] for l in linhas) for j in range(3)],
                                indevidos=sum(l[cond][m]['indevidos'] for l in linhas) / total,
                                notas_indevidas=sum(l[cond][m]['notas_indevidas'] for l in linhas))
                        for m in linhas[0][cond]}
        for m in ('v114', 'v111', 'busca', 'regras'):
            d[f'{cond}_contra_{m}'] = intervalo([utilidade(l, cond, 'candidato') - utilidade(l, cond, m) for l in linhas])
        d[f'{cond}_nao_sei_contra_v114'] = intervalo(
            [l[cond]['candidato']['fracoes'][2] - l[cond]['v114']['fracoes'][2] for l in linhas])
    controle = [mean(l['controle']['fracoes'][j] for l in linhas) for j in range(3)]
    c = {cond: resumo[cond]['candidato'] for cond in CONDICOES}
    portoes = {
        '1_menos_nao_sei': all(d[f'{x}_nao_sei_contra_v114'][2] < -.05 for x in ('puro', 'ensinada')),
        '2_utilidade_maior': all(d[f'{x}_contra_v114'][1] > 0 for x in CONDICOES),
        '3_comando_indevido': (c['puro']['indevidos'] <= .01 and c['ensinada']['indevidos'] <= .01
                               and c['nova']['indevidos'] <= .03),
        '4_nenhuma_nota_indevida': all(c[x]['notas_indevidas'] == 0 for x in CONDICOES),
        '5_linhas_de_base': all(d[f'{x}_contra_busca'][1] > 0 and d[f'{x}_contra_regras'][1] > -.05
                                for x in ('puro', 'ensinada')),
        '6_controle': controle[0] <= .20,
        '7_custo': (custo['bytes_modelo_mediana'] <= 131072 and custo['treino_ms_p95'] <= 2000
                    and custo['resposta_us_p95'] <= 5000 and custo['pico_memoria_bytes_max'] <= 64 * 2 ** 20)}
    json.dump(dict(candidato_sha256=SHA, instancias=N, ordem=['acerto', 'erro calado', 'não sei'], portoes=portoes,
                   resumo=resumo, diferencas=d, controle=controle, custos=custo,
                   ambiente=dict(python=platform.python_version(), sistema=platform.system()), linhas=linhas),
              sys.stdout, ensure_ascii=False, separators=(',', ':'))
    print()


if __name__ == '__main__':
    principal()
