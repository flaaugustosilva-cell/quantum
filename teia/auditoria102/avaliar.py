"""Avaliação final da v102. As sementes saem do hash do candidato.

Em teia/: python -B auditoria102/avaliar.py > auditoria102/bruto.json
"""
from collections import Counter
import hashlib
import json
from multiprocessing import Pool
from pathlib import Path
import platform
import random
from statistics import mean, median, quantiles
import sys
from time import perf_counter

from comum import SIMPLES, V101, contar
from gerador import Aleatoria, textos_reversiveis
from retidas import RETIDAS, VIGIAS
import teia1020

SHA = hashlib.sha256(Path(teia1020.__file__).read_bytes()).hexdigest()
FAMILIAS = {f.__name__: f for f in RETIDAS}
N = 30


def instancia(caso):
    familia, i = caso
    inst = FAMILIAS[familia](f'{SHA}:{i}')
    pos, neg = inst.teste()
    m = teia1020.Aprendiz(inst.treino)
    motivos = Counter(f'{"válido" if v else "inválido"}: {r}, {q}' for v, textos in ((1, pos), (0, neg))
                      for r, q in map(m.explicar, textos))
    metodos = {'candidato': contar(m, pos, neg)}
    metodos.update({c.nome: contar(c(inst.treino), pos, neg) for c in (V101,) + SIMPLES})
    return dict(familia=familia, i=i, metodos=metodos, motivos=dict(sorted(motivos.items())))


def custos():
    treino, consulta, tamanho = [], [], []
    for f in RETIDAS:
        for i in range(N):
            inst = f(f'{SHA}:{i}')
            pos, neg = inst.teste()
            t = perf_counter()
            m = teia1020.Aprendiz(inst.treino)
            treino.append((perf_counter() - t) * 1e3)
            tamanho.append(m.bytes_modelo())
            for x in pos + neg:
                t = perf_counter()
                m.responder(x)
                consulta.append((perf_counter() - t) * 1e6)
    return dict(treino_ms_p50=median(treino), treino_ms_p95=quantiles(treino, n=20)[-1],
                consulta_us_p50=median(consulta), consulta_us_p95=quantiles(consulta, n=20)[-1],
                bytes_modelo_mediana=median(tamanho), bytes_modelo_max=max(tamanho))


def diferenca(linhas, medida, a, b, familias=FAMILIAS):
    """Média por família de medida(a) - medida(b), com intervalo de 95% pareado."""
    d = [[medida(l['metodos'][a]) - medida(l['metodos'][b]) for l in linhas if l['familia'] == f] for f in familias]
    r = random.Random(102)
    boot = sorted(mean(mean(r.choices(v, k=len(v))) for v in d) for _ in range(10000))
    return [mean(map(mean, d)), boot[250], boot[9749]]


def principal():
    custo = custos()
    with Pool() as p:
        linhas = p.map(instancia, [(f, i) for f in FAMILIAS for i in range(N)], chunksize=4)
    metodos = list(linhas[0]['metodos'])
    por_familia = {f: {m: [mean(l['metodos'][m][j] for l in linhas if l['familia'] == f) for j in range(3)]
                       for m in metodos} for f in FAMILIAS}
    media = {m: [mean(por_familia[f][m][j] for f in FAMILIAS) for j in range(3)] for m in metodos}
    acerto, erro = (lambda v: v[0]), (lambda v: v[1])
    utilidade = lambda v: v[0] - v[1]
    simples = max((c.nome for c in SIMPLES), key=lambda m: utilidade(media[m]))
    d = dict(erro_contra_v101=diferenca(linhas, erro, 'candidato', 'v101'),
             utilidade_contra_v101=diferenca(linhas, utilidade, 'candidato', 'v101'),
             utilidade_contra_simples=diferenca(linhas, utilidade, 'candidato', simples),
             acerto_nas_vigias=diferenca(linhas, acerto, 'candidato', 'v101', VIGIAS))
    controle = mean(teia1020.Aprendiz(Aleatoria(f'{SHA}:{i}').treino).estrutura for i in range(N))
    falhas = total = 0
    for f in RETIDAS:
        inst = f(f'{SHA}:0')
        m = teia1020.Aprendiz(inst.treino)
        for b in textos_reversiveis(SHA) + [x.encode() for x in inst.treino + inst.teste()[0]]:
            total += 1
            falhas += m.decodificar(m.codificar(b)) != b
    portoes = {
        '1_erros_pela_metade': media['candidato'][1] <= media['v101'][1] / 2 and d['erro_contra_v101'][2] < 0,
        '2_utilidade': d['utilidade_contra_v101'][1] > 0 and d['utilidade_contra_simples'][1] > 0,
        '3_vigias': d['acerto_nas_vigias'][0] >= -.05,
        '4_controle': controle <= .10,
        '5_custo': (custo['bytes_modelo_mediana'] <= 8192 and custo['treino_ms_p95'] <= 1000
                    and custo['consulta_us_p95'] <= 1000),
        'reversibilidade': falhas == 0}
    json.dump(dict(candidato_sha256=SHA, instancias=N, ordem=['acerto', 'erro silencioso', 'não sei'],
                   portoes=portoes, media=media, melhor_simples=simples, diferencas=d, por_familia=por_familia,
                   controle_falsa_estrutura=controle, reversiveis=dict(textos=total, falhas=falhas), custos=custo,
                   ambiente=dict(python=platform.python_version(), sistema=platform.system()), linhas=linhas),
              sys.stdout, ensure_ascii=False, separators=(',', ':'))
    print()


if __name__ == '__main__':
    principal()
