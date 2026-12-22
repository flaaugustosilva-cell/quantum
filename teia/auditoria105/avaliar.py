"""Avaliação final da v105. As sementes saem do hash do candidato.

Em teia/: python -B auditoria105/avaliar.py > auditoria105/bruto.json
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

AQUI = Path(__file__).resolve().parent
sys.path[0:1] = [str(AQUI), str(AQUI.parent)]
from contas import RETIDAS, Instancia
from linha_de_base import Memoria, Superficie, contar
import teia1050

SHA = hashlib.sha256(Path(teia1050.__file__).read_bytes()).hexdigest()
DOMINIOS = dict(RETIDAS)
ONDAS = ('ondas', ('soma', 'diferenca', 'produto', 'razao', 'metade', 'dobro'))
N = 30


def embaralhar(treino, semente):
    """Controle: a notação das triplas compostas é trocada entre elas; os átomos ficam alinhados."""
    novo = [dict(t) for t in treino]
    compostas = [k for k, t in enumerate(novo) if '(' in t['notacao']]
    alvos = [novo[k]['notacao'] for k in compostas]
    random.Random(semente).shuffle(alvos)
    for k, a in zip(compostas, alvos):
        novo[k]['notacao'] = a
    return novo


def instancia(caso):
    dominio, i = caso
    inst = Instancia(dominio, DOMINIOS[dominio], f'{SHA}:{i}')
    pos, neg = inst.teste()
    m = teia1050.Aprendiz(inst.treino)
    metodos = {'candidato': contar(m, pos, neg), 'memoria': contar(Memoria(inst.treino), pos, neg),
               'superficie': contar(Superficie(inst.treino), pos, neg)}
    controle = contar(teia1050.Aprendiz(embaralhar(inst.treino, f'{SHA}:{i}')), pos, neg)
    par = None
    if dominio == 'geometria':
        par = (m.responder('a metade de o raio', '(2/r)') is False
               and m.responder('a metade de o raio', '(raio / 2)') is True)
    return dict(dominio=dominio, i=i, metodos=metodos, controle=controle, par_analogo=par)


def par_plano_mestre(i):
    inst = Instancia(*ONDAS, f'{SHA}:{i}')
    pos, neg = inst.teste()
    m = teia1050.Aprendiz(inst.treino)
    return m.responder(*neg[0]) is False and m.responder(*pos[0]) is True


def custos():
    treino, consulta, tamanho = [], [], []
    for d in DOMINIOS:
        for i in range(N):
            inst = Instancia(d, DOMINIOS[d], f'{SHA}:{i}')
            pos, neg = inst.teste()
            t = perf_counter()
            m = teia1050.Aprendiz(inst.treino)
            treino.append((perf_counter() - t) * 1e3)
            tamanho.append(m.bytes_modelo())
            for x in pos + neg:
                t = perf_counter()
                m.responder(*x)
                consulta.append((perf_counter() - t) * 1e6)
    return dict(treino_ms_p50=median(treino), treino_ms_p95=quantiles(treino, n=20)[-1],
                consulta_us_p50=median(consulta), consulta_us_p95=quantiles(consulta, n=20)[-1],
                bytes_modelo_mediana=median(tamanho), bytes_modelo_max=max(tamanho))


def diferenca(linhas, medida, a, b):
    """Média por domínio de medida(a) - medida(b), com intervalo de 95% pareado por instância."""
    d = [[medida(l['metodos'][a]) - medida(l['metodos'][b]) for l in linhas if l['dominio'] == f] for f in DOMINIOS]
    r = random.Random(105)
    boot = sorted(mean(mean(r.choices(v, k=len(v))) for v in d) for _ in range(10000))
    return [mean(map(mean, d)), boot[250], boot[9749]]


def principal():
    custo = custos()
    with Pool() as p:
        linhas = p.map(instancia, [(d, i) for d in DOMINIOS for i in range(N)], chunksize=2)
        plano_mestre = p.map(par_plano_mestre, range(N))
    utilidade = lambda v: v[0] - v[1]
    por_dominio = {f: {m: [mean(l['metodos'][m][j] for l in linhas if l['dominio'] == f) for j in range(3)]
                       for m in linhas[0]['metodos']} for f in DOMINIOS}
    media = {m: [mean(por_dominio[f][m][j] for f in DOMINIOS) for j in range(3)] for m in linhas[0]['metodos']}
    controle = [mean(l['controle'][j] for l in linhas) for j in range(3)]
    analogo = [l['par_analogo'] for l in linhas if l['dominio'] == 'geometria']
    d = dict(utilidade_contra_memoria=diferenca(linhas, utilidade, 'candidato', 'memoria'),
             utilidade_contra_superficie=diferenca(linhas, utilidade, 'candidato', 'superficie'))
    portoes = {
        '1_acerto_95': media['candidato'][0] >= .95,
        '2_erro_calado_3': media['candidato'][1] <= .03,
        '3_plano_mestre': all(plano_mestre) and all(analogo),
        '4_utilidade': d['utilidade_contra_memoria'][1] > 0 and d['utilidade_contra_superficie'][1] > 0,
        '5_controle': controle[0] <= .20 and controle[1] <= .10,
        '6_custo': (custo['bytes_modelo_mediana'] <= 65536 and custo['treino_ms_p95'] <= 2000
                    and custo['consulta_us_p95'] <= 20000)}
    json.dump(dict(candidato_sha256=SHA, instancias=N, ordem=['acerto', 'erro calado', 'não sei'],
                   portoes=portoes, media=media, diferencas=d, por_dominio=por_dominio, controle=controle,
                   plano_mestre_ondas=sum(plano_mestre), par_analogo_geometria=sum(analogo), custos=custo,
                   ambiente=dict(python=platform.python_version(), sistema=platform.system()), linhas=linhas),
              sys.stdout, ensure_ascii=False, separators=(',', ':'))
    print()


if __name__ == '__main__':
    principal()
