"""Avaliação final da v104. As sementes saem do hash do candidato.

Em teia/: python -B auditoria104/avaliar.py > auditoria104/bruto.json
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
from gerador import Aleatoria
from gramaticas import RETIDAS, VIGIAS, Instancia
import teia1030
import teia1040

SHA = hashlib.sha256(Path(teia1040.__file__).read_bytes()).hexdigest()
FAMILIAS = {f: f for f in RETIDAS}
N = 30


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


class V103:
    def __init__(self, treino):
        self.m = teia1030.Aprendiz(treino)

    def responder(self, x):
        return self.m.responder(x)


def instancia(caso):
    familia, i = caso
    inst = Instancia(familia, f'{SHA}:{i}')
    pos, neg = inst.teste()
    m = teia1040.Aprendiz(inst.treino, inst.contra)
    metodos = {'candidato': contar(m, pos, neg), 'v103': contar(V103(inst.treino), pos, neg),
               'ngrama_caracteres': contar(NGrama(inst.treino), pos, neg)}
    return dict(familia=familia, i=i, metodos=metodos, convergiu=m.gramatica.convergiu, estrutura=m.estrutura)


def custos():
    treino, consulta, tamanho = [], [], []
    for f in RETIDAS:
        for i in range(N):
            inst = Instancia(f, f'{SHA}:{i}')
            pos, neg = inst.teste()
            t = perf_counter()
            m = teia1040.Aprendiz(inst.treino, inst.contra)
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
    r = random.Random(104)
    boot = sorted(mean(mean(r.choices(v, k=len(v))) for v in d) for _ in range(10000))
    return [mean(map(mean, d)), boot[250], boot[9749]]


def principal():
    custo = custos()
    with Pool() as p:
        linhas = p.map(instancia, [(f, i) for f in FAMILIAS for i in range(N)], chunksize=2)
    acerto, erro = (lambda v: v[0]), (lambda v: v[1])
    utilidade = lambda v: v[0] - v[1]
    por_familia = {f: {m: [mean(l['metodos'][m][j] for l in linhas if l['familia'] == f) for j in range(3)]
                       for m in linhas[0]['metodos']} for f in FAMILIAS}
    media = {m: [mean(por_familia[f][m][j] for f in FAMILIAS) for j in range(3)] for m in linhas[0]['metodos']}
    d = dict(utilidade_contra_v103=diferenca(linhas, utilidade, 'candidato', 'v103'),
             utilidade_contra_ngrama=diferenca(linhas, utilidade, 'candidato', 'ngrama_caracteres'),
             acerto_na_vigia=diferenca(linhas, acerto, 'candidato', 'v103', VIGIAS))
    controle = []
    for i in range(N):
        a, b = Aleatoria(f'{SHA}:{i}'), Aleatoria(f'{SHA}:contra:{i}')
        controle.append(teia1040.Aprendiz(a.treino, b.treino[:60]).estrutura)
    controle = mean(controle)
    portoes = {
        '1_acerto_85': media['candidato'][0] >= .85,
        '2_erro_calado_5': media['candidato'][1] <= .05,
        '3_utilidade': d['utilidade_contra_v103'][1] > 0 and d['utilidade_contra_ngrama'][1] > 0,
        '4_vigia': d['acerto_na_vigia'][0] >= -.05,
        '5_controle': controle <= .10,
        '6_custo': (custo['bytes_modelo_mediana'] <= 65536 and custo['treino_ms_p95'] <= 2000
                    and custo['consulta_us_p95'] <= 5000)}
    json.dump(dict(candidato_sha256=SHA, instancias=N, ordem=['acerto', 'erro calado', 'não sei'],
                   portoes=portoes, media=media, diferencas=d, por_familia=por_familia,
                   controle_falsa_estrutura=controle, custos=custo,
                   convergiu={f: mean(l['convergiu'] for l in linhas if l['familia'] == f) for f in FAMILIAS},
                   ambiente=dict(python=platform.python_version(), sistema=platform.system()), linhas=linhas),
              sys.stdout, ensure_ascii=False, separators=(',', ':'))
    print()


if __name__ == '__main__':
    principal()
