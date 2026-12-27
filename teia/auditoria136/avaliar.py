"""Prova da v136. Uso: python avaliar.py dev|prova saida.json"""
from collections import defaultdict
import json, math, random, sys, time
from multiprocessing import Pool
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from teia1160 import Modelo as Antiga, RECEITA, ler_abertos
from teia1360 import Lexico, Modelo

SORTEIOS, INTENCOES, EXEMPLOS = 32, 12, 8
INICIO = {'dev': 300, 'prova': 500}
por = defaultdict(list)
for f, y in ler_abertos('train'):
    por[y].append(f)
nomes = sorted(c for c in por if len(por[c]) >= 70)
random.Random(136).shuffle(nomes)
METADE = {'dev': sorted(nomes[:26]), 'prova': sorted(nomes[26:])}  # a prova usa intenções que o desenvolvimento não viu

cheio, so_frequencia, trocado = Lexico(), Lexico(parecidas=False), Lexico()
chaves = sorted(trocado.parecidas)
outras = chaves[:]
random.Random(7).shuffle(outras)
trocado.parecidas = {a: cheio.parecidas[b] for a, b in zip(chaves, outras)}


def sortear(tarefa):
    parte, semente = tarefa
    r = random.Random(semente)
    cs = r.sample(METADE[parte], INTENCOES)
    fora = [f for c in METADE[parte] if c not in cs for f in por[c][:60]]
    r.shuffle(fora)
    treino, pedidos = [(f, 'conversa') for f in fora[:60]], []
    for c in cs:
        l = por[c][:]
        r.shuffle(l)
        treino += [(f, c) for f in l[:EXEMPLOS]]
        pedidos += [(f, c) for f in l[EXEMPLOS:EXEMPLOS + 40]]
    vistas = {f for f, _ in treino}
    pedidos, fora = [(f, c) for f, c in pedidos if f not in vistas], [f for f in fora[60:660] if f not in vistas]
    linha = dict(semente=semente, intencoes=cs, pedidos=len(pedidos), fora=len(fora))
    for nome, m in (('v116', Antiga(treino, dict(RECEITA, inicio=5))), ('frequencia', Modelo(treino, so_frequencia)),
                    ('trocada', Modelo(treino, trocado)), ('v136', Modelo(treino, cheio))):
        ditos = [(m.decidir(f), c) for f, c in pedidos]
        erros = sorted((n for y, n in map(m.decidir, fora) if y not in (None, 'conversa')), reverse=True)
        corte = len(fora) // 20  # 5% de sugestões erradas
        limite = erros[corte] if len(erros) > corte else 0.0
        linha[nome] = [100 * sum(y == c for (y, _), c in ditos) / len(ditos),
                       100 * sum(y == c and n > limite for (y, n), c in ditos) / len(ditos)]
    return linha


def intervalo(ds):
    r = random.Random(0)
    medias = sorted(sum(r.choices(ds, k=len(ds))) / len(ds) for _ in range(5000))
    return sum(ds) / len(ds), medias[125], medias[-126]


if __name__ == '__main__':
    parte, saida = sys.argv[1:3]
    with Pool(4) as p:
        linhas = p.map(sortear, [(parte, INICIO[parte] + i) for i in range(SORTEIOS)])
    m = Modelo([(f, c) for c in METADE[parte][:12] for f in por[c][:8]], cheio)
    t = time.perf_counter()
    for c in METADE[parte]:
        for f in por[c][:40]:
            m.decidir(f)
    ms = 1000 * (time.perf_counter() - t) / (40 * len(METADE[parte]))
    json.dump(linhas, open(saida, 'w'), indent=1, ensure_ascii=False)
    for nome in ('v116', 'frequencia', 'trocada', 'v136'):
        print(nome, *('%.1f' % (sum(l[nome][k] for l in linhas) / len(linhas)) for k in (0, 1)))
    for rival in ('v116', 'frequencia', 'trocada'):
        for k, medida in enumerate(('acerto', 'com 5% de sugestões erradas')):
            print('v136 -', rival, medida, '%+.1f (%+.1f a %+.1f)' % intervalo([l['v136'][k] - l[rival][k] for l in linhas]))
    print('pior sorteio contra a v116: %+.1f' % min(l['v136'][0] - l['v116'][0] for l in linhas), '| %.2f ms por frase' % ms)
