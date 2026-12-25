"""Avaliação final da v103. As sementes saem do hash do candidato.

Em teia/: python -B auditoria103/avaliar.py > auditoria103/bruto.json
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

AQUI = Path(__file__).resolve().parent
sys.path[0:1] = [str(AQUI), str(AQUI.parent), str(AQUI.parent / 'auditoria101')]
from comparadores import Caracteres
from gerador import Aleatoria, textos_reversiveis
from retidas103 import RETIDAS, VIGIAS
import teia1020
import teia1030

SHA = hashlib.sha256(Path(teia1030.__file__).read_bytes()).hexdigest()
FAMILIAS = {f.__name__: f for f in RETIDAS}
N = 30
TREINOS = (120, 30)


class NGrama:
    def __init__(self, treino):
        self.m = Caracteres(treino)

    def responder(self, x):
        return self.m.aceita(x) if self.m.estrutura else None


def contar(modelo, pos, neg):
    """Frações [acerto, erro silencioso, não sei] sobre todos os textos."""
    r = [(modelo.responder(x), True) for x in pos] + [(modelo.responder(x), False) for x in neg]
    certo = sum(a is v for a, v in r) / len(r)
    vazio = sum(a is None for a, _ in r) / len(r)
    return [certo, 1 - certo - vazio, vazio]


def instancia(caso):
    familia, i, n = caso
    inst = FAMILIAS[familia](f'{SHA}:{i}', n)
    pos, neg = inst.teste()
    m = teia1030.Aprendiz(inst.treino)
    motivos = Counter(f'{"válido" if v else "inválido"}: {r}, {q}' for v, textos in ((1, pos), (0, neg))
                      for r, q in map(m.explicar, textos))
    metodos = {'candidato': contar(m, pos, neg), 'v102': contar(teia1020.Aprendiz(inst.treino), pos, neg),
               'ngrama_caracteres': contar(NGrama(inst.treino), pos, neg)}
    return dict(familia=familia, i=i, treino=n, metodos=metodos, motivos=dict(sorted(motivos.items())))


def custos():
    treino, consulta, tamanho = [], [], []
    for f in RETIDAS:
        for i in range(N):
            inst = f(f'{SHA}:{i}')
            pos, neg = inst.teste()
            t = perf_counter()
            m = teia1030.Aprendiz(inst.treino)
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
    r = random.Random(103)
    boot = sorted(mean(mean(r.choices(v, k=len(v))) for v in d) for _ in range(10000))
    return [mean(map(mean, d)), boot[250], boot[9749]]


def principal():
    custo = custos()
    with Pool() as p:
        todas = p.map(instancia, [(f, i, n) for n in TREINOS for f in FAMILIAS for i in range(N)], chunksize=4)
    acerto, erro = (lambda v: v[0]), (lambda v: v[1])
    utilidade = lambda v: v[0] - v[1]
    resumo = {}
    for n in TREINOS:
        linhas = [l for l in todas if l['treino'] == n]
        por_familia = {f: {m: [mean(l['metodos'][m][j] for l in linhas if l['familia'] == f) for j in range(3)]
                           for m in linhas[0]['metodos']} for f in FAMILIAS}
        media = {m: [mean(por_familia[f][m][j] for f in FAMILIAS) for j in range(3)] for m in linhas[0]['metodos']}
        resumo[n] = dict(media=media, por_familia=por_familia,
                         ganho_acerto=diferenca(linhas, acerto, 'candidato', 'v102'),
                         conversao=(media['candidato'][0] - media['v102'][0]) / media['v102'][2],
                         utilidade_contra_v102=diferenca(linhas, utilidade, 'candidato', 'v102'),
                         utilidade_contra_ngrama=diferenca(linhas, utilidade, 'candidato', 'ngrama_caracteres'),
                         acerto_na_vigia=diferenca(linhas, acerto, 'candidato', 'v102', VIGIAS))
    controle = mean(teia1030.Aprendiz(Aleatoria(f'{SHA}:{i}').treino).estrutura for i in range(N))
    falhas = total = 0
    for f in RETIDAS:
        inst = f(f'{SHA}:0')
        m = teia1030.Aprendiz(inst.treino)
        for b in textos_reversiveis(SHA) + [x.encode() for x in inst.treino + inst.teste()[0]]:
            total += 1
            falhas += m.decodificar(m.codificar(b)) != b
    r, q = resumo[120], resumo[30]
    portoes = {
        '1_conversao': r['conversao'] >= .5 and r['ganho_acerto'][1] > 0,
        '2_erro_silencioso': r['media']['candidato'][1] <= .03,
        '3_trinta_textos': q['utilidade_contra_v102'][1] > 0 and q['utilidade_contra_ngrama'][1] > 0,
        '4_vigia': r['acerto_na_vigia'][0] >= -.05,
        '5_controle': controle <= .10,
        '6_custo': (custo['bytes_modelo_mediana'] <= 8192 and custo['treino_ms_p95'] <= 1000
                    and custo['consulta_us_p95'] <= 1000),
        'reversibilidade': falhas == 0}
    json.dump(dict(candidato_sha256=SHA, instancias=N, ordem=['acerto', 'erro silencioso', 'não sei'],
                   portoes=portoes, resumo=resumo, controle_falsa_estrutura=controle,
                   reversiveis=dict(textos=total, falhas=falhas), custos=custo,
                   ambiente=dict(python=platform.python_version(), sistema=platform.system()), linhas=todas),
              sys.stdout, ensure_ascii=False, separators=(',', ':'))
    print()


if __name__ == '__main__':
    principal()
