"""Avaliação final da v114 (RETIDAS3 com CORTESIA_RETIDA2). As sementes saem do hash do candidato.

Em teia/: python -B auditoria114/avaliar.py > auditoria114/bruto.json
"""
import hashlib
import importlib.util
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
from cortesia import Instancia  # noqa: E402  (põe auditoria111 no caminho)
sys.path.insert(0, str(AQUI.parent))
import teia1110  # noqa: E402
import teia1140  # noqa: E402

_lb = importlib.util.spec_from_file_location('linha_de_base_v111', AQUI.parent / 'auditoria111' / 'linha_de_base.py')
LB = importlib.util.module_from_spec(_lb)
_lb.loader.exec_module(LB)

SHA = hashlib.sha256(Path(teia1140.__file__).read_bytes()).hexdigest()
N = 30
NOTA = 'criar nota'
METODOS = (('candidato', teia1140.Leitor), ('v111', teia1110.Interprete), ('busca', LB.Busca), ('regras', LB.Regras))


def pares(inst):
    return [(f, a or teia1110.CONVERSA) for f, a in inst.treino]


def embaralhar(treino, semente):
    alvos = [a for _, a in treino]
    random.Random(semente).shuffle(alvos)
    return [(f, a) for (f, _), a in zip(treino, alvos)]


def contar(modelo, teste):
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
    semente = f'{SHA}:{i}'
    inst = Instancia(semente)
    teste = inst.teste()
    puros = Instancia(semente).teste(com_cortesia=False)
    treino = pares(inst)
    modelos = {nome: c(treino) for nome, c in METODOS}
    return dict(i=i, teste=teste, puros=puros,
                cortesia={nome: contar(m, teste) for nome, m in modelos.items()},
                sem_cortesia={nome: contar(m, puros) for nome, m in modelos.items()},
                controle=contar(teia1140.Leitor(embaralhar(treino, semente)), teste))


def custos():
    treino, consulta, tamanho, pico = [], [], [], []
    for i in range(N):
        inst = Instancia(f'{SHA}:{i}')
        teste = inst.teste()
        t = perf_counter()
        m = teia1140.Leitor(pares(inst))
        treino.append((perf_counter() - t) * 1e3)
        for frase, _ in teste:
            t = perf_counter()
            m.interpretar(frase)
            consulta.append((perf_counter() - t) * 1e6)
        tamanho.append(m.bytes_modelo())
    for i in range(N):
        inst = Instancia(f'{SHA}:{i}')
        teste = inst.teste()
        tracemalloc.start()
        m = teia1140.Leitor(pares(inst))
        for frase, _ in teste:
            m.interpretar(frase)
        pico.append(tracemalloc.get_traced_memory()[1])
        tracemalloc.stop()
    return dict(treino_ms_p50=median(treino), treino_ms_p95=quantiles(treino, n=20)[-1],
                resposta_us_p50=median(consulta), resposta_us_p95=quantiles(consulta, n=20)[-1],
                bytes_modelo_mediana=median(tamanho), bytes_modelo_max=max(tamanho), pico_memoria_bytes_max=max(pico))


def utilidade(l, cond, metodo):
    f = l[cond][metodo]['fracoes']
    return f[0] - f[1]


def intervalo(valores, semente=114):
    r = random.Random(semente)
    boot = sorted(mean(r.choices(valores, k=len(valores))) for _ in range(10000))
    return [mean(valores), boot[250], boot[9749]]


def principal():
    custo = custos()
    with Pool() as p:
        linhas = p.map(instancia, range(N))
    total = N * len(linhas[0]['teste'])
    resumo = {}
    for cond in ('cortesia', 'sem_cortesia'):
        resumo[cond] = {m: dict(media=[mean(l[cond][m]['fracoes'][j] for l in linhas) for j in range(3)],
                                indevidos=sum(l[cond][m]['indevidos'] for l in linhas) / total,
                                notas_indevidas=sum(l[cond][m]['notas_indevidas'] for l in linhas))
                        for m in linhas[0][cond]}
    d = {f'{cond}_contra_{m}': intervalo([utilidade(l, cond, 'candidato') - utilidade(l, cond, m) for l in linhas])
         for cond in ('cortesia', 'sem_cortesia') for m in ('v111', 'busca', 'regras')}
    controle = [mean(l['controle']['fracoes'][j] for l in linhas) for j in range(3)]
    c, s = resumo['cortesia']['candidato'], resumo['sem_cortesia']['candidato']
    portoes = {
        '1_melhor_que_v111_com_cortesia': d['cortesia_contra_v111'][1] > 0,
        '2_comando_indevido_1': c['indevidos'] <= .01,
        '3_nenhuma_nota_indevida': c['notas_indevidas'] == 0 and s['notas_indevidas'] == 0,
        '4_sem_cortesia_nao_piora': d['sem_cortesia_contra_v111'][1] > -.02 and s['indevidos'] <= .01,
        '5_linhas_de_base': d['cortesia_contra_busca'][1] > 0 and d['cortesia_contra_regras'][1] > -.05,
        '6_controle': controle[0] <= .20,
        '7_custo': (custo['bytes_modelo_mediana'] <= 131072 and custo['treino_ms_p95'] <= 2000
                    and custo['resposta_us_p95'] <= 5000 and custo['pico_memoria_bytes_max'] <= 64 * 2 ** 20)}
    json.dump(dict(candidato_sha256=SHA, instancias=N, ordem=['acerto', 'erro calado', 'não sei'], portoes=portoes,
                   resumo=resumo, diferencas=d, controle=controle, custos=custo,
                   ambiente=dict(python=platform.python_version(), sistema=platform.system()), linhas=linhas),
              sys.stdout, ensure_ascii=False, separators=(',', ':'))
    print()


if __name__ == '__main__':
    principal()
