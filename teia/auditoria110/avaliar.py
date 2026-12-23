"""Avaliação final da v110 (segundo candidato, frases RETIDAS6). As sementes saem do hash do candidato.

Em teia/: python -B auditoria110/avaliar.py > auditoria110/bruto.json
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
from linha_de_base import V109V108, Busca, Regras, contar  # põe o caminho de busca
from completo import CONDICOES, RETIDAS6, Instancia
import teia1100

SHA = hashlib.sha256(Path(teia1100.__file__).read_bytes()).hexdigest()
N = 30


def embaralhar(treino, semente):
    r = random.Random(semente)
    fatos = [f for p in treino for f in p['fatos']]
    r.shuffle(fatos)
    resto = iter(fatos)
    return [dict(p, fatos=[next(resto) for _ in p['fatos']]) for p in treino]


def instancia(i):
    inst = Instancia(f'{SHA}:{i}', modelos=RETIDAS6)
    teste = inst.teste()
    candidato, obsoletas = contar(teia1100.Aprendiz(inst.treino, inst.pares), teste)
    metodos = {'candidato': candidato}
    for c in (Busca, Regras, V109V108):
        metodos[c.nome] = contar(c(inst.treino, inst.pares), teste)[0]
    controle = contar(teia1100.Aprendiz(embaralhar(inst.treino, f'{SHA}:{i}'), inst.pares), teste)[0]
    return dict(i=i, metodos=metodos, obsoletas=obsoletas, controle=controle)


def custos():
    treino, consulta, tamanho, pico = [], [], [], []
    for i in range(N):
        inst = Instancia(f'{SHA}:{i}', modelos=RETIDAS6)
        teste = inst.teste()
        t = perf_counter()
        m = teia1100.Aprendiz(inst.treino, inst.pares)
        treino.append((perf_counter() - t) * 1e3)
        for p in teste:
            t = perf_counter()
            m.responder(p['frases'])
            consulta.append((perf_counter() - t) * 1e6)
        tamanho.append(m.bytes_modelo())
        tracemalloc.start()
        m = teia1100.Aprendiz(inst.treino, inst.pares)
        for p in teste:
            m.responder(p['frases'])
        pico.append(tracemalloc.get_traced_memory()[1])
        tracemalloc.stop()
    return dict(treino_ms_p50=median(treino), treino_ms_p95=quantiles(treino, n=20)[-1],
                resposta_us_p50=median(consulta), resposta_us_p95=quantiles(consulta, n=20)[-1],
                bytes_modelo_mediana=median(tamanho), bytes_modelo_max=max(tamanho), pico_memoria_bytes_max=max(pico))


def utilidade(l, metodo):
    return mean(l['metodos'][metodo][c][0] - l['metodos'][metodo][c][1] for c in CONDICOES)


def diferenca(linhas, a, b):
    d = [utilidade(l, a) - utilidade(l, b) for l in linhas]
    r = random.Random(110)
    boot = sorted(mean(r.choices(d, k=len(d))) for _ in range(10000))
    return [mean(d), boot[250], boot[9749]]


def principal():
    custo = custos()
    with Pool() as p:
        linhas = p.map(instancia, range(N))
    por_condicao = {m: {c: [mean(l['metodos'][m][c][j] for l in linhas) for j in range(3)] for c in CONDICOES}
                    for m in linhas[0]['metodos']}
    media = {m: [mean(por_condicao[m][c][j] for c in CONDICOES) for j in range(3)] for m in por_condicao}
    controle = [mean(mean(l['controle'][c][j] for c in CONDICOES) for l in linhas) for j in range(3)]
    obsoletas = sum(l['obsoletas'] for l in linhas)
    d = {f'utilidade_contra_{m}': diferenca(linhas, 'candidato', m) for m in ('busca', 'regras', 'v109+v108')}
    portoes = {
        '1_acerto_11_de_12': all(por_condicao['candidato'][c][0] >= 11 / 12 for c in CONDICOES),
        '2_erro_calado_3': media['candidato'][1] <= .03,
        '3_sem_obsoleta': obsoletas == 0,
        '4_utilidade': (d['utilidade_contra_busca'][1] > 0 and d['utilidade_contra_v109+v108'][1] > 0
                        and d['utilidade_contra_regras'][1] > -.05),
        '5_controle': controle[0] <= .20 and controle[1] <= .10,
        '6_custo': (custo['bytes_modelo_mediana'] <= 131072 and custo['treino_ms_p95'] <= 2000
                    and custo['resposta_us_p95'] <= 50000 and custo['pico_memoria_bytes_max'] <= 64 * 2 ** 20)}
    json.dump(dict(candidato_sha256=SHA, instancias=N, ordem=['acerto', 'erro calado', 'não sei'],
                   portoes=portoes, por_condicao=por_condicao, media=media, diferencas=d, controle=controle,
                   conclusoes_obsoletas=obsoletas, custos=custo,
                   ambiente=dict(python=platform.python_version(), sistema=platform.system()), linhas=linhas),
              sys.stdout, ensure_ascii=False, separators=(',', ':'))
    print()


if __name__ == '__main__':
    principal()
