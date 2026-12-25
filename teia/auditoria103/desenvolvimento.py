"""Seis famílias novas de desenvolvimento da v103.

Foram escritas como retidas, mas a primeira linha de base mediu a v102 nelas por engano (o nome
`retidas` colidiu com o da v102). Por isso viraram desenvolvimento, e `retidas103.py` traz outras seis.
"""
from pathlib import Path
import sys

sys.path.insert(1, str(Path(__file__).resolve().parent.parent / 'auditoria101'))
from gerador import Familia


class Dobro(Familia):
    """w s ww, w livre."""
    def montar(self):
        pass

    def gerar(self, teste):
        w = self.aberta(teste and self.r.random() < .5)
        return w + self.sep[0] + w + w

    def alterar(self, x):
        w = x.split(self.sep[0])[0]
        return self.r.choice([w + self.sep[0] + w, w + self.sep[0] + w + w + w,
                              w + self.sep[0] + w + w[::-1], self.trocar_letra(x)])

    def membro(self, x):
        p = x.split(self.sep[0])
        return len(p) == 2 and bool(p[0]) and p[1] == p[0] * 2


class Palindromo(Familia):
    """w seguido de w invertido, sem separador."""
    def montar(self):
        pass

    def gerar(self, teste):
        w = self.aberta(teste and self.r.random() < .5)
        return w + w[::-1]

    def alterar(self, x):
        w = x[:len(x) // 2]
        return self.r.choice([w + w, self.trocar_letra(x), w + w[::-1][1:]])

    def membro(self, x):
        return len(x) % 2 == 0 and bool(x) and x == x[::-1]


class TresContagens(Familia):
    """n itens de A, s, n de B, t, n de C: 1 a 3 no treino, 4 e 5 no teste."""
    def montar(self):
        self.classes = [self.lexico(5) for _ in range(3)]

    def juntar(self, ns):
        s, t = self.sep[:2]
        return t.join(''.join(self.r.choice(c) for _ in range(n)) for c, n in zip(self.classes, ns))

    def gerar(self, teste):
        n = self.r.randint(4, 5) if teste else self.r.randint(1, 3)
        return self.juntar([n, n, n])

    def alterar(self, x):
        n = self.r.randint(2, 5)
        ns = [n, n, n]
        ns[self.r.randrange(3)] += self.r.choice([-1, 1])
        return self.juntar(ns)

    @staticmethod
    def quantos(texto, itens):
        """Conjunto de quantidades de itens que formam o texto exatamente."""
        formas = [set() for _ in range(len(texto) + 1)]
        formas[0].add(0)
        for i in range(len(texto)):
            for n in formas[i]:
                for item in itens:
                    if texto.startswith(item, i):
                        formas[i + len(item)].add(n + 1)
        return formas[-1] - {0}

    def membro(self, x):
        partes = x.split(self.sep[1])
        if len(partes) != 3:
            return False
        comuns = set.intersection(*(self.quantos(p, c) for p, c in zip(partes, self.classes)))
        return bool(comuns)


class DoisParenteses(Familia):
    """Palavras com dois tipos de abre e fecha, aninhados corretamente; profundidade 1 a 2 no treino, 3 a 4 no teste."""
    def montar(self):
        self.p = self.lexico(8)
        self.pares = [(self.sep[0], self.sep[1]), (self.sep[2], self.sep[3])]

    def arvore(self, n):
        if n == 0:
            return self.r.choice(self.p)
        a, f = self.r.choice(self.pares)
        return self.r.choice(self.p) + a + self.arvore(n - 1) + f

    def gerar(self, teste):
        return self.arvore(self.r.randint(3, 4) if teste else self.r.randint(1, 2))

    def alterar(self, x):
        fechos = [i for i, c in enumerate(x) if c in (self.sep[1], self.sep[3])]
        i = self.r.choice(fechos)
        troca = self.sep[3] if x[i] == self.sep[1] else self.sep[1]
        return self.r.choice([x[:i] + troca + x[i + 1:], x[:i] + x[i + 1:], self.trocar_letra(x)])

    def membro(self, x):
        """S -> P | P abre S fecha, com o fecha do mesmo par do abre."""
        for p in self.p:
            if x == p:
                return True
            for a, f in self.pares:
                if x.startswith(p + a) and x.endswith(f) and self.membro(x[len(p) + 1:-1]):
                    return True
        return False


class SemRepetir(Familia):
    """Três itens do mesmo léxico, todos diferentes."""
    def montar(self):
        self.itens = self.lexico(10)

    def gerar(self, teste):
        return self.sep[0].join(self.r.sample(self.itens, 3))

    def alterar(self, x):
        a, b = self.r.sample(self.itens, 2)
        return self.r.choice([self.sep[0].join([a, b, a]), self.sep[0].join([a, a, b]), self.trocar_letra(x)])

    def membro(self, x):
        p = x.split(self.sep[0])
        return len(p) == 3 and len(set(p)) == 3 and all(i in self.itens for i in p)


class Rotulo(Familia):
    """chave s w: vigia de excesso de cautela, com trecho livre."""
    def montar(self):
        self.k = self.lexico(6)

    def gerar(self, teste):
        return self.r.choice(self.k) + self.sep[0] + self.aberta(teste and self.r.random() < .5)

    def alterar(self, x):
        k, w = x.split(self.sep[0])
        return self.r.choice([w + self.sep[0] + k, k + self.sep[0] + w + self.sep[0] + w, self.trocar_letra(k) + self.sep[0] + w])

    def membro(self, x):
        p = x.split(self.sep[0])
        return len(p) == 2 and p[0] in self.k and bool(p[1])


NOVAS = (Dobro, Palindromo, TresContagens, DoisParenteses, SemRepetir, Rotulo)
