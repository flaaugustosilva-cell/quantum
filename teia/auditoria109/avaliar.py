"""Avaliação final da v109 (segundo candidato, frases RETIDAS4). As sementes saem do hash do candidato.

Em teia/: python -B auditoria109/avaliar.py > auditoria109/bruto.json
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
sys.path.insert(0, str(AQUI))
from linha_de_base import V106, Busca, Regras, contar  # auditoria109 (põe o caminho de busca)
from frases import CONDICOES, RETIDAS4, Instancia
import teia1090

SHA = hashlib.sha256(Path(teia1090.__file__).read_bytes()).hexdigest()
N = 30


def embaralhar(treino, semente):
    """Controle: os fatos anotados trocam de frase entre si."""
    r = random.Random(semente)
    fatos = [f for p in treino for f in p['fatos']]
    r.shuffle(fatos)
    resto = iter(fatos)
    return [dict(p, fatos=[next(resto) for _ in p['fatos']]) for p in treino]


def recusas(m, problemas):
    return sum(p['resposta'][0] == 'valor' and (m.responder(p['frases']) or ('',))[0] == 'falta' for p in problemas)


def instancia(i):
    inst = Instancia(f'{SHA}:{i}', modelos=RETIDAS4)
    teste = inst.teste()
    m = teia1090.Aprendiz(inst.treino)
    candidato, obsoletas = contar(m, teste)
    metodos = {'candidato': candidato, 'busca': contar(Busca(inst.treino), teste)[0],
               'regras': contar(Regras(inst.treino), teste)[0], 'v106': contar(V106(inst.treino), teste)[0]}
    controle = contar(teia1090.Aprendiz(embaralhar(inst.treino, f'{SHA}:{i}')), teste)[0]
    return dict(i=i, metodos=metodos, obsoletas=obsoletas, recusas_desnecessarias=recusas(m, teste),
                controle=controle)


def custos():
    treino, consulta, tamanho = [], [], []
    for i in range(N):
        inst = Instancia(f'{SHA}:{i}', modelos=RETIDAS4)
        teste = inst.teste()
        t = perf_counter()
        m = teia1090.Aprendiz(inst.treino)
        treino.append((perf_counter() - t) * 1e3)
        tamanho.append(m.bytes_modelo())
        for p in teste:
            t = perf_counter()
            m.responder(p['frases'])
            consulta.append((perf_counter() - t) * 1e6)
    return dict(treino_ms_p50=median(treino), treino_ms_p95=quantiles(treino, n=20)[-1],
                consulta_us_p50=median(consulta), consulta_us_p95=quantiles(consulta, n=20)[-1],
                bytes_modelo_mediana=median(tamanho), bytes_modelo_max=max(tamanho))


def utilidade(l, metodo):
    return mean(l['metodos'][metodo][c][0] - l['metodos'][metodo][c][1] for c in CONDICOES)


def diferenca(linhas, a, b):
    """Média de utilidade(a) - utilidade(b), com intervalo de 95% pareado por instância."""
    d = [utilidade(l, a) - utilidade(l, b) for l in linhas]
    r = random.Random(109)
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
    d = dict(utilidade_contra_busca=diferenca(linhas, 'candidato', 'busca'),
             utilidade_contra_regras=diferenca(linhas, 'candidato', 'regras'),
             utilidade_contra_v106=diferenca(linhas, 'candidato', 'v106'))
    portoes = {
        '1_acerto_11_de_12': all(por_condicao['candidato'][c][0] >= 11 / 12 for c in CONDICOES),
        '2_erro_calado_3': media['candidato'][1] <= .03,
        '3_sem_obsoleta': obsoletas == 0,
        '4_utilidade': (d['utilidade_contra_busca'][1] > 0 and d['utilidade_contra_v106'][1] > 0
                        and d['utilidade_contra_regras'][1] > -.05),
        '5_controle': controle[0] <= .20 and controle[1] <= .10,
        '6_custo': (custo['bytes_modelo_mediana'] <= 65536 and custo['treino_ms_p95'] <= 2000
                    and custo['consulta_us_p95'] <= 20000)}
    json.dump(dict(candidato_sha256=SHA, instancias=N, ordem=['acerto', 'erro calado', 'não sei'],
                   portoes=portoes, por_condicao=por_condicao, media=media, diferencas=d, controle=controle,
                   conclusoes_obsoletas=obsoletas,
                   recusas_desnecessarias=sum(l['recusas_desnecessarias'] for l in linhas), custos=custo,
                   ambiente=dict(python=platform.python_version(), sistema=platform.system()), linhas=linhas),
              sys.stdout, ensure_ascii=False, separators=(',', ':'))
    print()


if __name__ == '__main__':
    principal()
