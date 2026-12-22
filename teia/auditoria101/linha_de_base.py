"""Linha de base da v101, só com as famílias de desenvolvimento e o controle.

Em teia/: python -B auditoria101/linha_de_base.py > auditoria101/linha-de-base.json
As famílias retidas não são medidas aqui. Não existe candidato nesta etapa.
"""
import hashlib
import json
from pathlib import Path
import platform
import random
import resource
from statistics import mean, median, quantiles
import sys
from time import perf_counter

from comparadores import COMPARADORES
from gerador import DESENVOLVIMENTO, Aleatoria

INSTANCIAS = 24


def medir(classe, instancias, testes, ruido=0.0):
    sens, esp, afirma, bytes_, treino_ms, consulta_us = [], [], [], [], [], []
    for k, (inst, (pos, neg)) in enumerate(zip(instancias, testes)):
        treino = list(inst.treino)
        if ruido:
            r = random.Random(k)
            treino = [inst.trocar_letra(x) if r.random() < ruido else x for x in treino]
        t = perf_counter()
        modelo = classe(treino)
        treino_ms.append((perf_counter() - t) * 1e3)
        respostas = []
        for x in pos + neg:
            t = perf_counter()
            respostas.append(modelo.aceita(x))
            consulta_us.append((perf_counter() - t) * 1e6)
        sens.append(mean(respostas[:len(pos)]))
        esp.append(1 - mean(respostas[len(pos):]))
        afirma.append(modelo.estrutura)
        bytes_.append(modelo.bytes_modelo())
    forcado = [(a + b) / 2 for a, b in zip(sens, esp)]
    return dict(
        acerto_sem_abstencao=round(mean(forcado), 4),
        acerto_abstencao_conta_erro=round(mean(f * a for f, a in zip(forcado, afirma)), 4),
        aceita_validos=round(mean(sens), 4), rejeita_invalidos=round(mean(esp), 4),
        afirma_estrutura=round(mean(afirma), 4), bytes_modelo_mediana=median(bytes_),
        treino_ms_p50=round(median(treino_ms), 3), treino_ms_p95=round(quantiles(treino_ms, n=20)[-1], 3),
        consulta_us_p50=round(median(consulta_us), 2), consulta_us_p95=round(quantiles(consulta_us, n=20)[-1], 2))


def principal():
    saida = {'instancias_por_familia': INSTANCIAS, 'consultas_por_instancia': 80, 'resultados': {}}
    for condicao, n, ruido in (('principal', 120, 0), ('treino_30', 30, 0), ('treino_60', 60, 0),
                               ('ruido_5', 120, .05)):
        quadro = saida['resultados'][condicao] = {}
        for familia in DESENVOLVIMENTO:
            inst = [familia(s, n) for s in range(INSTANCIAS)]
            testes = [i.teste() for i in inst]
            quadro[familia.__name__] = {c.nome: medir(c, inst, testes, ruido) for c in COMPARADORES}
    controle = [Aleatoria(s) for s in range(INSTANCIAS)]
    saida['controle_falsa_estrutura'] = {
        c.nome: mean(c(i.treino).estrutura for i in controle)
        for c in COMPARADORES if c.nome not in ('memorizacao', 'compressao_zlib')}
    pasta = Path(__file__).parent
    saida['ambiente'] = dict(python=platform.python_version(), sistema=platform.system(), maquina=platform.machine(),
                             pico_rss_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1))
    saida['sha256'] = {a: hashlib.sha256((pasta / a).read_bytes()).hexdigest()
                       for a in ('gerador.py', 'comparadores.py', 'linha_de_base.py')}
    json.dump(saida, sys.stdout, ensure_ascii=False, indent=1)
    print()


if __name__ == '__main__':
    principal()
