"""Avaliação final da v108. As sementes saem do hash do candidato.

Em teia/: python -B auditoria108/avaliar.py > auditoria108/bruto.json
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
sys.path[0:1] = [str(AQUI), str(AQUI.parent)]
from linha_de_base import FORMAS, V107, Copia, Troca, contar
from papeis import RETIDAS, Instancia
import teia1080

SHA = hashlib.sha256(Path(teia1080.__file__).read_bytes()).hexdigest()
N = 30


def instancia(i):
    inst = Instancia(f'{SHA}:{i}', grupo=RETIDAS)
    teste = inst.teste()
    metodos = {'candidato': contar(teia1080.Aprendiz(inst.treino), teste),
               'copia': contar(Copia(inst.treino), teste), 'troca': contar(Troca(inst.treino), teste), 'v107': contar(V107(inst.treino), teste)}
    textos = [t for _, t in inst.treino]
    random.Random(f'{SHA}:{i}').shuffle(textos)
    controle = contar(teia1080.Aprendiz([(f, t) for (f, _), t in zip(inst.treino, textos)]), teste)
    return dict(i=i, metodos=metodos, controle=controle)


def custos():
    """Tempo sem tracemalloc; pico de memória numa passada separada (adendo do protocolo)."""
    treino, escrita, tamanho, pico = [], [], [], []
    for i in range(N):
        inst = Instancia(f'{SHA}:{i}', grupo=RETIDAS)
        teste = inst.teste()
        t = perf_counter()
        m = teia1080.Aprendiz(inst.treino)
        treino.append((perf_counter() - t) * 1e3)
        for forma, _ in teste:
            t = perf_counter()
            m.escrever(forma)
            escrita.append((perf_counter() - t) * 1e6)
        tamanho.append(m.bytes_modelo())
        tracemalloc.start()
        m = teia1080.Aprendiz(inst.treino)
        for forma, _ in teste:
            m.escrever(forma)
        pico.append(tracemalloc.get_traced_memory()[1])
        tracemalloc.stop()
    return dict(treino_ms_p50=median(treino), treino_ms_p95=quantiles(treino, n=20)[-1],
                escrita_us_p50=median(escrita), escrita_us_p95=quantiles(escrita, n=20)[-1],
                bytes_modelo_mediana=median(tamanho), bytes_modelo_max=max(tamanho),
                pico_memoria_bytes_max=max(pico))


def utilidade(l, metodo):
    return mean(l['metodos'][metodo][f][0] - l['metodos'][metodo][f][1] for f in FORMAS)


def diferenca(linhas, a, b):
    d = [utilidade(l, a) - utilidade(l, b) for l in linhas]
    r = random.Random(108)
    boot = sorted(mean(r.choices(d, k=len(d))) for _ in range(10000))
    return [mean(d), boot[250], boot[9749]]


def principal():
    custo = custos()
    with Pool() as p:
        linhas = p.map(instancia, range(N))
    por_forma = {m: {f: [mean(l['metodos'][m][f][j] for l in linhas) for j in range(3)] for f in FORMAS}
                 for m in linhas[0]['metodos']}
    media = {m: [mean(por_forma[m][f][j] for f in FORMAS) for j in range(3)] for m in por_forma}
    controle = [mean(mean(l['controle'][f][j] for f in FORMAS) for l in linhas) for j in range(3)]
    d = dict(utilidade_contra_copia=diferenca(linhas, 'candidato', 'copia'),
             utilidade_contra_troca=diferenca(linhas, 'candidato', 'troca'),
             utilidade_contra_v107=diferenca(linhas, 'candidato', 'v107'))
    portoes = {
        '1_acerto_11_de_12': all(por_forma['candidato'][f][0] >= 11 / 12 for f in FORMAS),
        '2_erro_calado_3': media['candidato'][1] <= .03,
        '3_utilidade': all(d[k][1] > 0 for k in d),
        '4_controle': controle[0] <= .05,
        '5_custo': (custo['bytes_modelo_mediana'] <= 65536 and custo['treino_ms_p95'] <= 2000
                    and custo['escrita_us_p95'] <= 20000 and custo['pico_memoria_bytes_max'] <= 32 * 2 ** 20)}
    json.dump(dict(candidato_sha256=SHA, instancias=N, ordem=['acerto', 'erro calado', 'não sei'],
                   portoes=portoes, por_forma=por_forma, media=media, diferencas=d, controle=controle,
                   custos=custo, ambiente=dict(python=platform.python_version(), sistema=platform.system()),
                   linhas=linhas), sys.stdout, ensure_ascii=False, separators=(',', ':'))
    print()


if __name__ == '__main__':
    principal()
