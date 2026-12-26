"""Prova final da v118: uso simulado em português e em espanhol, com sementes do hash do candidato.

Em teia/: python -B auditoria118/avaliar.py > auditoria118/bruto.json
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
import fluxo as F  # noqa: E402

SHA = hashlib.sha256((AQUI.parent / 'teia1180.py').read_bytes()).hexdigest()
N = 8
IDIOMAS = ('pt-PT', 'es-ES')
MODOS = {'completo': ('completo', 0.0, 0.0), 'na_hora': ('na_hora', 0.0, 0.0), 'parado': ('parado', 0.0, 0.0),
         'teto': ('teto', 0.0, 0.0), 'metade_calada': ('completo', 0.0, .5), 'corrige_errado': ('completo', .2, 0.0)}


def rodar(t):
    i, idioma, nome = t
    return F.simular(f'{SHA}:{i}', idioma, *MODOS[nome])


def custo():
    _, inicio, fluxo, _ = F.montar(f'{SHA}:custo', 'pt-PT')
    a, tempos = F.A.Aprendiz(inicio), []
    for f, y in fluxo:
        if a.usar(f) != y:
            t = perf_counter()
            a.corrigir(f, y)
            tempos.append((perf_counter() - t) * 1e3)
    t = perf_counter()
    a.consolidar()
    return dict(correcao_ms_p50=median(tempos), correcao_ms_p95=quantiles(tempos, n=20)[-1],
                consolidar_s=perf_counter() - t, pesos=a.modelo.tamanho())


def intervalo(v, semente=118):
    r = random.Random(semente)
    b = sorted(mean(r.choices(v, k=len(v))) for _ in range(10000))
    return [mean(v), b[250], b[9749]]


def principal():
    c = custo()
    tarefas = [(i, idioma, nome) for nome in MODOS for idioma in IDIOMAS for i in range(N)]
    with Pool() as p:
        saida = dict(zip(tarefas, p.map(rodar, tarefas, 1)))
    resumo, portoes = {}, {}
    for idioma in IDIOMAS:
        def serie(nome, k, campo='prova'):
            return [saida[(i, idioma, nome)][campo][k] for i in range(N)]

        def dif(a, b, k=0):
            return intervalo([x - y for x, y in zip(serie(a, k), serie(b, k))])
        r = dict(prova={n: [mean(serie(n, k)) for k in range(3)] for n in MODOS},
                 blocos=[mean(serie('completo', k, 'blocos')) for k in range(5)],
                 correcoes=mean(saida[(i, idioma, 'completo')]['correcoes'] for i in range(N)),
                 trocas=[sum(saida[(i, idioma, n)][x] for i in range(N)) for n in ('completo', 'corrige_errado')
                         for x in ('trocas', 'consolidacoes')],
                 ganho=dif('completo', 'parado'), falta_para_o_teto=dif('completo', 'teto'),
                 sobre_na_hora=dif('completo', 'na_hora'), antigas=dif('completo', 'parado', 1),
                 novas=intervalo(serie('completo', 2)),
                 metade_calada=dif('metade_calada', 'parado'), corrige_errado=dif('corrige_errado', 'parado'))
        resumo[idioma] = r
        portoes[idioma] = {'1_aprende': r['ganho'][1] >= .20, '2_perto_do_teto': r['falta_para_o_teto'][1] > -.04,
                           '3_nao_esquece': r['antigas'][1] > 0, '4_intencoes_novas': r['novas'][1] >= .65,
                           '5_consolidar_ajuda': r['sobre_na_hora'][1] > 0,
                           '6_pessoa_real': r['metade_calada'][1] >= .15 and r['corrige_errado'][1] >= .15}
    portoes['7_custo'] = c['correcao_ms_p95'] <= 5 and c['consolidar_s'] <= 60
    json.dump(dict(candidato_sha256=SHA, simulacoes=N, ordem=['todas', 'antigas', 'novas'], portoes=portoes,
                   resumo=resumo, custo=c, ambiente=dict(python=platform.python_version(), sistema=platform.system()),
                   linhas=[dict(i=i, idioma=d, modo=n, **s) for (i, d, n), s in saida.items()]),
              sys.stdout, ensure_ascii=False, separators=(',', ':'))
    print()


if __name__ == '__main__':
    principal()
