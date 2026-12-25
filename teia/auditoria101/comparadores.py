"""Comparadores convencionais da v101. Todos recebem os mesmos textos de treino.

Interface: classe(treino) -> objeto com `estrutura` (bool), `aceita(texto)` e `bytes_modelo()`.
A ordem n é escolhida só com o treino, pela mesma regra de contraste para todos.
"""
from collections import Counter
import random
import unicodedata
import zlib


def perturbar(x, r):
    """Contraste autogerado: troca, apaga, repete ou move um trecho do próprio texto."""
    if len(x) < 2:
        return x + x
    i = r.randrange(len(x))
    j = min(len(x), i + r.randint(1, 3))
    modo = r.randrange(4)
    if modo == 0:
        return x[:i] + r.choice(x) + x[i + 1:]
    if modo == 1:
        return x[:i] + x[j:]
    if modo == 2:
        return x[:j] + x[i:j] + x[j:]
    resto = x[:i] + x[j:]
    k = r.randrange(len(resto) + 1)
    return resto[:k] + x[i:j] + resto[k:]


def contraste(aceita, validacao, treino, semente=0, repeticoes=3):
    """(aceitação da validação, rejeição das perturbações que não estão no treino)."""
    r = random.Random(semente)
    conhecidos = set(treino) | set(validacao)
    falsos = [p for x in validacao for _ in range(repeticoes)
              if (p := perturbar(x, r)) not in conhecidos]
    sens = sum(map(aceita, validacao)) / max(1, len(validacao))
    esp = sum(not aceita(p) for p in falsos) / max(1, len(falsos))
    return sens, esp


def dividir(treino):
    unicos = list(dict.fromkeys(treino))
    random.Random(1).shuffle(unicos)
    corte = max(1, len(unicos) // 5)
    return unicos[corte:], unicos[:corte]


class Memorizacao:
    nome = 'memorizacao'
    estrutura = True

    def __init__(self, treino):
        self.vistos = set(treino)

    def aceita(self, x):
        return x in self.vistos

    def bytes_modelo(self):
        return sum(len(x.encode()) + 1 for x in self.vistos)


class NGrama:
    """Aceita se todo n-grama de unidades, com bordas, já foi visto."""
    ordens = (2, 3, 4, 5, 6)
    minimo = .65

    def preparar(self, treino):
        pass

    def __init__(self, treino):
        parte, validacao = dividir(treino)
        self.preparar(parte)
        notas = []
        for n in self.ordens:
            self.n, self.vistos = n, self.contar(parte, n)
            notas.append((sum(contraste(self.aceita, validacao, parte)) / 2, -n))
        self.nota, n = max(notas)
        self.estrutura = self.nota >= self.minimo
        self.n = -n
        self.preparar(treino)
        self.vistos = self.contar(treino, self.n)

    def gramas(self, x, n):
        u = ['^'] * (n - 1) + [('u', p) for p in self.unidades(x)] + ['$']
        return (tuple(u[i:i + n]) for i in range(len(u) - n + 1))

    def contar(self, textos, n):
        return {g for x in textos for g in self.gramas(x, n)}

    def aceita(self, x):
        return all(g in self.vistos for g in self.gramas(x, self.n))

    def bytes_modelo(self):
        return sum(len(p[1] if isinstance(p[1], bytes) else str(p[1]).encode()) + 1 if p not in ('^', '$') else 2
                   for g in self.vistos for p in g)


class Bytes(NGrama):
    nome = 'ngrama_bytes'
    ordens = (2, 3, 4, 5, 6, 8, 10, 12)

    def unidades(self, x):
        b = x.encode()
        return [b[i:i + 1] for i in range(len(b))]


class Caracteres(NGrama):
    nome = 'ngrama_caracteres'

    def unidades(self, x):
        return x


class Categorias(NGrama):
    """Segmentação simples fixa: separa sequências de pontuação/espaço do restante."""
    nome = 'segmentacao_categorias'
    ordens = (2, 3, 4)

    def unidades(self, x):
        saida, antes = [], None
        for c in x:
            tipo = unicodedata.category(c)[0] in 'PZ' or c in '|=+~$'
            if tipo or tipo != antes:
                saida.append(c)
            else:
                saida[-1] += c
            antes = tipo
        return saida


class Pares(NGrama):
    """Fusão gulosa de pares frequentes (BPE), 64 fusões no máximo."""
    nome = 'fusao_de_pares'
    ordens = (2, 3, 4)

    def preparar(self, treino):
        textos, self.fusoes = [list(x) for x in treino], []
        for _ in range(64):
            pares = Counter(p for t in textos for p in zip(t, t[1:]))
            if not pares:
                break
            par, n = max(pares.items(), key=lambda i: (i[1], i[0]))
            if n < 4:
                break
            self.fusoes.append(par)
            textos = [self.fundir(t, par) for t in textos]

    @staticmethod
    def fundir(t, par):
        saida, i = [], 0
        while i < len(t):
            if i + 1 < len(t) and (t[i], t[i + 1]) == par:
                saida.append(t[i] + t[i + 1])
                i += 2
            else:
                saida.append(t[i])
                i += 1
        return saida

    def unidades(self, x):
        t = list(x)
        for par in self.fusoes:
            t = self.fundir(t, par)
        return t

    def bytes_modelo(self):
        return super().bytes_modelo() + sum(len((a + b).encode()) + 2 for a, b in self.fusoes)


class Compressao:
    """Custo zlib do texto dado o treino; limiar no percentil 95 da validação."""
    nome = 'compressao_zlib'
    estrutura = True

    def __init__(self, treino):
        parte, validacao = dividir(treino)
        self.preparar(parte)
        custos = sorted(map(self.custo, validacao))
        self.limiar = custos[int(.95 * (len(custos) - 1))]
        self.preparar(treino)

    def preparar(self, treino):
        self.base = '\n'.join(treino).encode()[-32000:]
        self.motor = zlib.compressobj(9, zlib.DEFLATED, -15, 9, zlib.Z_DEFAULT_STRATEGY, self.base)

    def custo(self, x):
        m = self.motor.copy()
        b = x.encode()
        return len(m.compress(b) + m.flush()) / max(1, len(b))

    def aceita(self, x):
        return self.custo(x) <= self.limiar

    def bytes_modelo(self):
        return len(self.base)


COMPARADORES = (Memorizacao, Bytes, Caracteres, Categorias, Pares, Compressao)
