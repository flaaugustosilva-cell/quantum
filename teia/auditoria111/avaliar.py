"""Avaliação final da v111 (segundo candidato, frases RETIDAS2; o primeiro foi medido com RETIDAS). As sementes saem do hash do candidato.

Em teia/: python -B auditoria111/avaliar.py > auditoria111/bruto.json
"""
import hashlib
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
from linha_de_base import Busca, Regras  # noqa: E402
from pedidos import RETIDAS2, Instancia  # noqa: E402
sys.path.insert(0, str(AQUI.parent))
import teia1110  # noqa: E402

SHA = hashlib.sha256(Path(teia1110.__file__).read_bytes()).hexdigest()
N = 30
NOTA = 'criar nota'


def pares(inst):
    return [(f, a or teia1110.CONVERSA) for f, a in inst.treino]


def embaralhar(treino, semente):
    alvos = [a for _, a in treino]
    random.Random(semente).shuffle(alvos)
    return [(f, a) for (f, _), a in zip(treino, alvos)]


def contar(modelo, teste):
    """Acerto, erro calado e não sei (frações); comandos indevidos e notas indevidas (contagens)."""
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
    inst = Instancia(f'{SHA}:{i}', modelos=RETIDAS2)
    teste = inst.teste()
    treino = pares(inst)
    metodos = {'candidato': contar(teia1110.Interprete(treino), teste)}
    for nome, c in (('busca', Busca), ('regras', Regras)):
        metodos[nome] = contar(c(treino), teste)
    controle = contar(teia1110.Interprete(embaralhar(treino, f'{SHA}:{i}')), teste)
    return dict(i=i, teste=teste, metodos=metodos, controle=controle)


def custos():
    treino, consulta, tamanho, pico = [], [], [], []
    for i in range(N):
        inst = Instancia(f'{SHA}:{i}', modelos=RETIDAS2)
        teste = inst.teste()
        t = perf_counter()
        m = teia1110.Interprete(pares(inst))
        treino.append((perf_counter() - t) * 1e3)
        for frase, _ in teste:
            t = perf_counter()
            m.interpretar(frase)
            consulta.append((perf_counter() - t) * 1e6)
        tamanho.append(m.bytes_modelo())
    for i in range(N):  # memória medida à parte, para não pesar no tempo
        inst = Instancia(f'{SHA}:{i}', modelos=RETIDAS2)
        teste = inst.teste()
        tracemalloc.start()
        m = teia1110.Interprete(pares(inst))
        for frase, _ in teste:
            m.interpretar(frase)
        pico.append(tracemalloc.get_traced_memory()[1])
        tracemalloc.stop()
    return dict(treino_ms_p50=median(treino), treino_ms_p95=quantiles(treino, n=20)[-1],
                resposta_us_p50=median(consulta), resposta_us_p95=quantiles(consulta, n=20)[-1],
                bytes_modelo_mediana=median(tamanho), bytes_modelo_max=max(tamanho), pico_memoria_bytes_max=max(pico))


def utilidade(l, metodo):
    f = l['metodos'][metodo]['fracoes']
    return f[0] - f[1]


def intervalo(valores, semente=111):
    r = random.Random(semente)
    boot = sorted(mean(r.choices(valores, k=len(valores))) for _ in range(10000))
    return [mean(valores), boot[250], boot[9749]]


def principal():
    custo = custos()
    with Pool() as p:
        linhas = p.map(instancia, range(N))
    media = {m: [mean(l['metodos'][m]['fracoes'][j] for l in linhas) for j in range(3)] for m in linhas[0]['metodos']}
    total = N * len(linhas[0]['teste'])
    indevidos = {m: sum(l['metodos'][m]['indevidos'] for l in linhas) / total for m in media}
    notas = {m: sum(l['metodos'][m]['notas_indevidas'] for l in linhas) for m in media}
    controle = [mean(l['controle']['fracoes'][j] for l in linhas) for j in range(3)]
    d = {f'utilidade_contra_{m}': intervalo([utilidade(l, 'candidato') - utilidade(l, m) for l in linhas])
         for m in ('busca', 'regras')}
    portoes = {
        '1_acerto_95': media['candidato'][0] >= .95,
        '2_comando_indevido_1': indevidos['candidato'] <= .01,
        '3_nenhuma_nota_indevida': notas['candidato'] == 0,
        '4_utilidade': d['utilidade_contra_busca'][1] > 0 and d['utilidade_contra_regras'][1] > -.05,
        '5_controle': controle[0] <= .20,
        '6_custo': (custo['bytes_modelo_mediana'] <= 131072 and custo['treino_ms_p95'] <= 2000
                    and custo['resposta_us_p95'] <= 5000 and custo['pico_memoria_bytes_max'] <= 64 * 2 ** 20)}
    json.dump(dict(candidato_sha256=SHA, instancias=N, ordem=['acerto', 'erro calado', 'não sei'],
                   portoes=portoes, media=media, comandos_indevidos=indevidos, notas_indevidas=notas,
                   diferencas=d, controle=controle, custos=custo,
                   ambiente=dict(python=platform.python_version(), sistema=platform.system()), linhas=linhas),
              sys.stdout, ensure_ascii=False, separators=(',', ':'))
    print()


if __name__ == '__main__':
    principal()
