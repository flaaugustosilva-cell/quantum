"""Famílias retidas da v103, com oráculo próprio. Só passaram pela checagem do oráculo."""
from pathlib import Path
import sys

sys.path.insert(1, str(Path(__file__).resolve().parent.parent / 'auditoria101'))
from gerador import Familia


class Cruzada(Familia):
    """a_i s b_j s m s n s c_i s d_j: duas concordâncias cruzadas, com dois itens livres no meio."""
    def montar(self):
        self.a, self.b, self.c, self.d = (self.lexico(3) for _ in range(4))
        self.m, self.n = self.lexico(8), self.lexico(8)

    def juntar(self, i, j, k, l, meio=None):
        meio = meio or (self.r.choice(self.m), self.r.choice(self.n))
        return self.sep[0].join([self.a[i], self.b[j], *meio, self.c[k], self.d[l]])

    def gerar(self, teste):
        i, j = self.r.randrange(3), self.r.randrange(3)
        return self.juntar(i, j, i, j)

    def alterar(self, x):
        i, j = self.r.randrange(3), self.r.randrange(3)
        k, l = self.r.choice([((i + 1) % 3, j), (i, (j + 1) % 3), (j, i)])
        return self.r.choice([self.juntar(i, j, k, l), self.trocar_letra(x)])

    def membro(self, x):
        p = x.split(self.sep[0])
        return (len(p) == 6 and p[2] in self.m and p[3] in self.n and
                any(p[:2] + p[4:] == [self.a[i], self.b[j], self.c[i], self.d[j]] for i in range(3) for j in range(3)))


class Dobrada(Familia):
    """n itens de A, s, 2n itens de B: n de 1 a 2 no treino, 3 a 4 no teste."""
    def montar(self):
        self.a, self.b = self.lexico(5), self.lexico(5)

    def juntar(self, n, m):
        return ''.join(self.r.choice(self.a) for _ in range(n)) + self.sep[0] + ''.join(
            self.r.choice(self.b) for _ in range(m))

    def gerar(self, teste):
        n = self.r.randint(3, 4) if teste else self.r.randint(1, 2)
        return self.juntar(n, 2 * n)

    def alterar(self, x):
        n = self.r.randint(2, 4)
        return self.r.choice([self.juntar(n, 2 * n - 1), self.juntar(n, 2 * n + 1), self.juntar(n, n)])

    @staticmethod
    def quantos(texto, itens):
        formas = [set() for _ in range(len(texto) + 1)]
        formas[0].add(0)
        for i in range(len(texto)):
            for n in formas[i]:
                for item in itens:
                    if texto.startswith(item, i):
                        formas[i + len(item)].add(n + 1)
        return formas[-1] - {0}

    def membro(self, x):
        p = x.split(self.sep[0])
        return len(p) == 2 and any(2 * n in self.quantos(p[1], self.b) for n in self.quantos(p[0], self.a))


class IdaEVolta(Familia):
    """w s inverso(w) s w, w livre."""
    def montar(self):
        pass

    def gerar(self, teste):
        w = self.aberta(teste and self.r.random() < .5)
        return self.sep[0].join([w, w[::-1], w])

    def alterar(self, x):
        w = x.split(self.sep[0])[0]
        return self.r.choice([self.sep[0].join([w, w, w]), self.sep[0].join([w, w[::-1], w[::-1]]),
                              self.sep[0].join([w, w[::-1]]), self.trocar_letra(x)])

    def membro(self, x):
        p = x.split(self.sep[0])
        return len(p) == 3 and bool(p[0]) and p[1] == p[0][::-1] and p[2] == p[0]


class ListaAninhada(Familia):
    """Listas com abre, fecha e vírgula: L -> abre E (s E)* fecha; E -> item | L. Profundidade 1 a 2 no treino, 3 no teste."""
    def montar(self):
        self.itens = self.lexico(6)
        self.abre, self.fecha, self.virgula = self.sep[:3]

    def lista(self, n):
        elementos = [self.lista(n - 1) if n > 1 and k == 0 else self.r.choice(self.itens)
                     for k in range(self.r.randint(1, 3))]
        self.r.shuffle(elementos)
        return self.abre + self.virgula.join(elementos) + self.fecha

    def gerar(self, teste):
        return self.lista(3 if teste else self.r.randint(1, 2))

    def alterar(self, x):
        i = self.r.choice([k for k, c in enumerate(x) if c in (self.abre, self.fecha)])
        return self.r.choice([x[:i] + x[i + 1:], x + self.fecha, x.replace(self.virgula, self.virgula * 2, 1),
                              self.trocar_letra(x)])

    def membro(self, x):
        def elemento(i):
            if x.startswith(self.abre, i):
                return lista(i)
            return [i + len(t) for t in self.itens if x.startswith(t, i)]

        def lista(i):
            if not x.startswith(self.abre, i):
                return []
            fins, pos = set(), elemento(i + 1)
            while pos:
                novos = []
                for j in pos:
                    if x.startswith(self.fecha, j):
                        fins.add(j + 1)
                    if x.startswith(self.virgula, j):
                        novos.extend(elemento(j + 1))
                pos = [j for j in set(novos)]
            return sorted(fins)

        return len(x) in lista(0)


class TodosDiferentes(Familia):
    """De 2 a 4 itens do mesmo léxico, sem repetir nenhum."""
    def montar(self):
        self.itens = self.lexico(12)

    def gerar(self, teste):
        return self.sep[0].join(self.r.sample(self.itens, self.r.randint(2, 4)))

    def alterar(self, x):
        p = x.split(self.sep[0])
        i, j = self.r.sample(range(len(p)), 2)
        p[i] = p[j]
        return self.r.choice([self.sep[0].join(p), self.trocar_letra(x)])

    def membro(self, x):
        p = x.split(self.sep[0])
        return 2 <= len(p) <= 4 and len(set(p)) == len(p) and all(i in self.itens for i in p)


class Medida(Familia):
    """numero s unidade, de léxicos fechados: vigia de excesso de cautela."""
    def montar(self):
        self.n, self.u = self.lexico(20), self.lexico(8)

    def gerar(self, teste):
        return self.r.choice(self.n) + self.sep[0] + self.r.choice(self.u)

    def alterar(self, x):
        n, u = x.split(self.sep[0])
        return self.r.choice([u + self.sep[0] + n, n + self.sep[0] + n, self.trocar_letra(x)])

    def membro(self, x):
        p = x.split(self.sep[0])
        return len(p) == 2 and p[0] in self.n and p[1] in self.u


RETIDAS = (Cruzada, Dobrada, IdaEVolta, ListaAninhada, TodosDiferentes, Medida)
VIGIAS = ('Medida',)
