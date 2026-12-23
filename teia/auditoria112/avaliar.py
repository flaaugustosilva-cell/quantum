"""Avaliação final da v112 (segundo candidato, perguntas RETIDAS2; o primeiro foi medido com RETIDAS). As sementes saem do hash do candidato.

Em teia/: python -B auditoria112/avaliar.py > auditoria112/bruto.json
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
from perguntas import MANUAL, NENHUM, SEM_COMANDO, Instancia, resposta  # noqa: E402
sys.path.insert(0, str(AQUI.parent))
import teia1120  # noqa: E402

SHA = hashlib.sha256(Path(teia1120.__file__).read_bytes()).hexdigest()
N = 30
CONJUNTO = 'RETIDAS2'


def candidato(treino):
    return teia1120.Assistente(treino, MANUAL, NENHUM, SEM_COMANDO)


def embaralhar(treino, semente):
    alvos = [a for _, a in treino]
    random.Random(semente).shuffle(alvos)
    return [(f, a) for (f, _), a in zip(treino, alvos)]


def contar(modelo, teste):
    """Acerto, erro calado e não sei (frações); comandos indevidos e comandos negados (contagens)."""
    acerto = erro = nao_sei = indevido = negado = 0
    respostas = []
    for pergunta, (tipo, comando) in teste:
        certo = resposta(tipo, comando)
        r = modelo.responder(pergunta)
        respostas.append(r)
        if r == certo:
            acerto += 1
        elif r is None:
            nao_sei += 1
        else:
            erro += 1
            if r == SEM_COMANDO:
                negado += 1
            else:
                indevido += 1
    n = len(teste)
    return dict(fracoes=[acerto / n, erro / n, nao_sei / n], indevidos=indevido, negados=negado, respostas=respostas)


def instancia(i):
    inst = Instancia(f'{SHA}:{i}', conjunto=CONJUNTO)
    teste = inst.teste()
    metodos = {'candidato': contar(candidato(inst.treino), teste)}
    for nome, c in (('busca', Busca), ('regras', Regras)):
        metodos[nome] = contar(c(inst.treino), teste)
    controle = contar(candidato(embaralhar(inst.treino, f'{SHA}:{i}')), teste)
    return dict(i=i, teste=teste, metodos=metodos, controle=controle)


def custos():
    treino, consulta, tamanho, pico = [], [], [], []
    for i in range(N):
        inst = Instancia(f'{SHA}:{i}', conjunto=CONJUNTO)
        teste = inst.teste()
        t = perf_counter()
        m = candidato(inst.treino)
        treino.append((perf_counter() - t) * 1e3)
        for pergunta, _ in teste:
            t = perf_counter()
            m.responder(pergunta)
            consulta.append((perf_counter() - t) * 1e6)
        tamanho.append(m.bytes_modelo())
    for i in range(N):  # memória medida à parte, para não pesar no tempo
        inst = Instancia(f'{SHA}:{i}', conjunto=CONJUNTO)
        teste = inst.teste()
        tracemalloc.start()
        m = candidato(inst.treino)
        for pergunta, _ in teste:
            m.responder(pergunta)
        pico.append(tracemalloc.get_traced_memory()[1])
        tracemalloc.stop()
    return dict(treino_ms_p50=median(treino), treino_ms_p95=quantiles(treino, n=20)[-1],
                resposta_us_p50=median(consulta), resposta_us_p95=quantiles(consulta, n=20)[-1],
                bytes_modelo_mediana=median(tamanho), bytes_modelo_max=max(tamanho), pico_memoria_bytes_max=max(pico))


def utilidade(l, metodo):
    f = l['metodos'][metodo]['fracoes']
    return f[0] - f[1]


def intervalo(valores, semente=112):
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
    negados = {m: sum(l['metodos'][m]['negados'] for l in linhas) / total for m in media}
    controle = [mean(l['controle']['fracoes'][j] for l in linhas) for j in range(3)]
    d = {f'utilidade_contra_{m}': intervalo([utilidade(l, 'candidato') - utilidade(l, m) for l in linhas])
         for m in ('busca', 'regras')}
    portoes = {
        '1_acerto_11_de_12': media['candidato'][0] >= 11 / 12,
        '2_comando_indevido_1': indevidos['candidato'] <= .01,
        '3_erro_calado_3': media['candidato'][1] <= .03,
        '4_utilidade': d['utilidade_contra_busca'][1] > 0 and d['utilidade_contra_regras'][1] > -.05,
        '5_controle': controle[0] <= .20,
        '6_custo': (custo['bytes_modelo_mediana'] <= 131072 and custo['treino_ms_p95'] <= 2000
                    and custo['resposta_us_p95'] <= 5000 and custo['pico_memoria_bytes_max'] <= 64 * 2 ** 20)}
    json.dump(dict(candidato_sha256=SHA, instancias=N, conjunto=CONJUNTO, ordem=['acerto', 'erro calado', 'não sei'],
                   portoes=portoes, media=media, comandos_indevidos=indevidos, comandos_negados=negados,
                   diferencas=d, controle=controle, custos=custo,
                   ambiente=dict(python=platform.python_version(), sistema=platform.system()), linhas=linhas),
              sys.stdout, ensure_ascii=False, separators=(',', ':'))
    print()


if __name__ == '__main__':
    principal()
