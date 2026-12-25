"""Controle separado da candidata v68 f9d9f9b.

Da raiz do repositório:
    gcc -O3 -fopenmp -shared -fPIC paralelo260.c -o build/paralelo260.so
    PYTHONPATH=. python -B -S auditoria68/revisao_separada.py
"""
import random
from concurrent.futures import ThreadPoolExecutor
from teia680 import LoteRelacional


def oracle(n, edges, start, rounds):
    values = list(start)
    for _ in range(rounds):
        total = [v-1 for v in values]
        for a,b,weight in edges:
            total[b] += values[a]*weight
        values = [min(3,max(0,v)) for v in total]
    return bytes(sum(v << (2*j) for j,v in enumerate(values[i:i+4])) for i in range(0,n,4))


rng = random.Random(6841301)
comparisons = 0
for n in (1,2,3,4,5,7,8,9,16,17,29,63,65):
    for density in (0,.05,.25,.75):
        edges = [(a,b,w) for a in range(n) for b in range(n) for w in (-1,1)
                 if rng.random() < density]
        rng.shuffle(edges)
        vectors = [[rng.randrange(4) if rng.random()<p else 0 for _ in range(n)]
                   for p in (0,.125,.5,1) for _ in range(4)]
        for native in (None,'build/paralelo260.so'):
            model = LoteRelacional(n, edges, biblioteca=native)
            states = tuple(model.estado(dict(enumerate(v))) for v in vectors)
            for rounds in (1,2,4,8):
                expected = tuple(oracle(n,edges,v,rounds) for v in vectors)
                combinations = [(strategy,k) for strategy in ('csr','esparsa','adaptativa')
                                for k in ((1,4) if native else (1,))]
                def call(pair):
                    strategy,k = pair
                    return model.propagar(states[:: -1 if k==4 else 1], rounds,
                                          estrategia=strategy,trabalhadores=k)
                with ThreadPoolExecutor(3) as ex:
                    for (_,k),got in zip(combinations,ex.map(call,combinations)):
                        assert got == expected[:: -1 if k==4 else 1], (n,density,native,rounds,k)
                        comparisons += len(got)
print(comparisons,'comparações de estados com oráculo')
