"""Prova final da v119 (segundo candidato): francês e italiano decidem; português e espanhol são relatados.

Em teia/: python -B auditoria119/avaliar.py > bruto.json (guardado comprimido em bruto.json.gz, com notas arredondadas)
"""
import hashlib
import json
from multiprocessing import Pool
from pathlib import Path
import platform
import random
from statistics import quantiles
import sys
import tracemalloc
from time import perf_counter

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import medidas as M  # noqa: E402

DECIDEM = ('fr-FR', 'it-IT')
IDIOMAS = DECIDEM + ('pt-PT', 'es-ES')


def custo(_):
    treino = M.S.ler_anotados('train')
    t = perf_counter()
    e = M.E.Escritor(treino)
    segundos, tempos = perf_counter() - t, []
    pedidos = [(it, M.E.molde(ps, ms)[1]) for ps, ms, it in M.S.ler_anotados('dev')]
    for it, d in pedidos:  # primeira passada: calcula e guarda os moldes centrais
        e.escrever(it, d)
    for it, d in pedidos:
        t = perf_counter()
        e.escrever(it, d)
        tempos.append((perf_counter() - t) * 1e3)
    tracemalloc.start()
    e = M.E.Escritor(treino)
    memoria = tracemalloc.get_traced_memory()[0]
    tracemalloc.stop()
    return dict(treino_s=segundos, escrever_ms_p95=quantiles(tempos, n=20)[-1], memoria_bytes=memoria)


def _tarefa(t):
    return custo(0) if t == 'custo' else M.medir(t, 'test')


def intervalo(v, semente=119, vezes=2000):
    r = random.Random(semente)
    b = sorted(sum(r.choices(v, k=len(v))) / len(v) for _ in range(vezes))
    return [sum(v) / len(v), b[int(.025 * vezes)], b[int(.975 * vezes) - 1]]


def principal():
    with Pool() as p:
        *linhas, c = p.map(_tarefa, [*IDIOMAS, 'custo'], 1)
    resumo, portoes = {}, {}
    for idioma, ls in zip(IDIOMAS, linhas):
        comum = [l for l in ls if 'sorteio' in l['notas'] and 'v119' in l['notas']]
        ditas = [l for l in ls if l['jeito']]
        montadas = [l for l in ls if l['jeito'] == 'montada']

        def dif(a, b, k, onde):
            return intervalo([l['notas'][a][k] - l['notas'][b][k] for l in onde])

        def medias(onde, quem):
            return {n: [sum(l['notas'][n][k] for l in onde) / max(1, len(onde)) for k in range(4)] for n in quem}
        r = dict(pedidos=len(ls), escreveu=len(ditas) / len(ls), montadas=len(montadas),
                 fiel=sum(l['fiel'] for l in ditas) / len(ditas),
                 com_molde=medias(comum, ('pessoa', 'v119', 'sorteio', 'mais_comum')),
                 so_montadas=medias(montadas, ('pessoa', 'v119')),
                 parecida_sobre_sorteio=dif('v119', 'sorteio', 0, comum),
                 parecida_sobre_mais_comum=dif('v119', 'mais_comum', 0, comum),
                 entendida_sobre_pessoa=dif('v119', 'pessoa', 1, ditas),
                 entendida_sobre_sorteio=dif('v119', 'sorteio', 1, comum),
                 montada_entendida_sobre_pessoa=dif('v119', 'pessoa', 1, montadas),
                 fluencia_sobre_sorteio=dif('v119', 'sorteio', 2, comum))
        resumo[idioma] = r
        r['inventa_menos_que_mais_comum'] = dif('mais_comum', 'v119', 3, comum)
        portoes[idioma] = {
            '1_parecida_com_gente': r['parecida_sobre_sorteio'][1] >= .03 and r['parecida_sobre_mais_comum'][1] > 0,
            '2_entendida': r['entendida_sobre_pessoa'][1] > -.02,
            '3_fiel_e_cobre': r['fiel'] == 1 and r['escreveu'] >= .97,
            '4_montadas_entendidas': r['montada_entendida_sobre_pessoa'][1] > -.10,
            '5_fluente': r['fluencia_sobre_sorteio'][1] > 0,
            '7_inventa_pouco': r['com_molde']['v119'][3] <= .25 and r['inventa_menos_que_mais_comum'][1] > 0}
    portoes = {**portoes, 'aprovada': all(all(portoes[i].values()) for i in DECIDEM)}
    portoes['6_hardware_fraco'] = (c['treino_s'] <= 300 and c['escrever_ms_p95'] <= 50
                                   and c['memoria_bytes'] <= 128 * 2 ** 20)
    portoes['aprovada'] = portoes['aprovada'] and portoes['6_hardware_fraco']
    sha = hashlib.sha256((AQUI.parent / 'teia1190.py').read_bytes()).hexdigest()
    json.dump(dict(candidato_sha256=sha, portoes=portoes, resumo=resumo, custo=c,
                   ordem=['parecida com a da pessoa (chrF2)', 'intenção entendida pelo juiz', 'fluência (log por palavra)',
                          'tem palavra particular que ninguém pediu'],
                   ambiente=dict(python=platform.python_version(), sistema=platform.system()),
                   linhas={i: [[l['jeito'], l['fiel'], l['frases'], l['notas']] for l in ls] for i, ls in zip(IDIOMAS, linhas)}), sys.stdout, ensure_ascii=False, separators=(',', ':'))
    print()


if __name__ == '__main__':
    principal()
