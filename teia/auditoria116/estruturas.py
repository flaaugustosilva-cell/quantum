"""As estruturas comparadas na v116. Todas sem tokens, em Python puro e com o mesmo treino.

Cada função recebe [(frase, intenção)] e devolve uma função frase -> intenção (ou None).
Em teia/: python -B auditoria116/estruturas.py   (compara na validação, nunca no teste)
"""
from collections import Counter, defaultdict
import math
from multiprocessing import Pool
from pathlib import Path
import random
import sys
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import teia1110  # noqa: E402
import teia1160 as T  # noqa: E402

TRACOS = dict(T.RECEITA, pares=True, pedacos=[4])


def ler(f):
    return T.tracos(f, TRACOS)


def teia_atual(pares):
    """Quem decide o comando na v111 e na v114: votos de palavras conferidos por pedaços próprios."""
    return teia1110.Interprete(pares)._decidir


def bayes(pares):
    """Bayes complementar: pontua o quanto a frase não parece com as outras intenções."""
    conta, soma, classes = defaultdict(Counter), Counter(), sorted({y for _, y in pares})
    for f, y in pares:
        for g in ler(f):
            conta[g][y] += 1
            soma[y] += 1
    tudo = {g: sum(c.values()) for g, c in conta.items()}
    total, v = sum(soma.values()), len(conta)

    def decidir(f):
        x = [g for g in ler(f) if g in conta]
        return min(classes, key=lambda y: sum(math.log((tudo[g] - conta[g][y] + 1) / (total - soma[y] + v)) for g in x))
    return decidir


def vizinhas(pares, k=10):
    """As k frases do treino mais parecidas votam (índice invertido, peso por raridade)."""
    xs = [ler(f) for f, _ in pares]
    em = Counter(g for x in xs for g in x)
    raro = {g: math.log(len(xs) / n) + 1 for g, n in em.items()}
    norma = [math.sqrt(sum(raro[g] ** 2 for g in x)) or 1 for x in xs]
    indice = defaultdict(list)
    for i, x in enumerate(xs):
        for g in x:
            indice[g].append(i)

    def decidir(f):
        notas, votos = defaultdict(float), defaultdict(float)
        for g in ler(f):
            for i in indice.get(g, ()):
                notas[i] += raro[g] ** 2
        for i, s in sorted(notas.items(), key=lambda z: (-z[1] / norma[z[0]], z[0]))[:k]:
            votos[pares[i][1]] += (s / norma[i]) ** 3
        return max(votos, key=lambda c: (votos[c], c), default=None)
    return decidir


def hiperdimensional(pares, bits=8192):
    """Cada traço é um sorteio fixo de 8.192 bits; frases e intenções são a maioria bit a bit."""
    guardados = {}

    def sorteio(g):
        if g not in guardados:
            guardados[g] = random.Random(g).getrandbits(bits)
        return guardados[g]

    def maioria(vetores):
        planos = []  # contador vertical: cada plano guarda um dígito binário das 8.192 contagens
        for v in vetores:
            i = 0
            while v:
                if i == len(planos):
                    planos.append(v)
                    break
                planos[i], v = planos[i] ^ v, planos[i] & v
                i += 1
        metade, maior, igual = len(vetores) // 2, 0, (1 << bits) - 1
        for i in range(len(planos) - 1, -1, -1):
            if metade >> i & 1:
                igual &= planos[i]
            else:
                maior |= igual & planos[i]
                igual &= ~planos[i]
        return maior

    por = defaultdict(list)
    for f, y in pares:
        por[y].append(maioria([sorteio(g) for g in ler(f)]))
    prototipos = {y: maioria(v) for y, v in sorted(por.items())}

    def decidir(f):
        h = maioria([sorteio(g) for g in ler(f)])
        return min(prototipos, key=lambda y: ((h ^ prototipos[y]).bit_count(), y))
    return decidir


def rede_pequena(pares, dim=24, voltas=8):
    """Rede no estilo do fastText: média de vetores de palavras e pares, e uma camada de saída."""
    receita = dict(TRACOS, pedacos=[])
    r, classes = random.Random(0), sorted({y for _, y in pares})
    xs = [T.tracos(f, receita) for f, _ in pares]
    vetor = {}
    for x in xs:
        for g in x:
            if g not in vetor:
                vetor[g] = [r.uniform(-1 / dim, 1 / dim) for _ in range(dim)]
    saida, ordem, passo = [[0.0] * dim for _ in classes], list(range(len(xs))), 0

    def notas(vs):
        h = [sum(c) / len(vs) for c in zip(*vs)]
        return h, [sum(map(float.__mul__, o, h)) for o in saida]
    for _ in range(voltas):
        r.shuffle(ordem)
        for i in ordem:
            taxa = .5 * (1 - passo / (voltas * len(xs)))
            passo += 1
            x = xs[i]
            if not x:
                continue
            h, z = notas([vetor[g] for g in x])
            alto = max(z)
            z = [math.exp(a - alto) for a in z]
            s, volta = sum(z), [0.0] * dim
            for k, o in enumerate(saida):
                d = (classes[k] == pares[i][1]) - z[k] / s
                if abs(d) >= 1e-3:
                    volta = [a + d * b for a, b in zip(volta, o)]
                    saida[k] = [b + taxa * d * a for a, b in zip(h, o)]
            for g in x:
                vetor[g] = [a + taxa * b / math.sqrt(len(x)) for a, b in zip(vetor[g], volta)]

    def decidir(f):
        vs = [vetor[g] for g in T.tracos(f, receita) if g in vetor]
        if not vs:
            return None
        _, z = notas(vs)
        return classes[z.index(max(z))]
    return decidir


TODAS = {'teia_atual': teia_atual, 'bayes': bayes, 'vizinhas': vizinhas,
         'hiperdimensional': hiperdimensional, 'rede_pequena': rede_pequena}


def _comparar(nome):
    dev = T.ler_abertos('dev')
    t = perf_counter()
    m = TODAS[nome](T.ler_abertos('train')) if nome in TODAS else T.Modelo(T.ler_abertos('train'), TRACOS)
    treino = perf_counter() - t
    decidir = m if callable(m) else (lambda f: m.decidir(f)[0])
    t = perf_counter()
    certas = sum(decidir(f) == y for f, y in dev)
    return f'{nome:18s} acerto {100 * certas / len(dev):5.1f}%  treino {treino:5.1f} s  resposta {(perf_counter() - t) / len(dev) * 1e3:.2f} ms'


if __name__ == '__main__':
    with Pool() as p:
        print(*p.map(_comparar, ['pesos_com_folga', *TODAS], 1), sep='\n')
