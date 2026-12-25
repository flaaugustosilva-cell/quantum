"""Famílias retidas da v102, com oráculo próprio. As dez famílias da v101 agora são desenvolvimento."""
from pathlib import Path
import sys

sys.path.insert(1, str(Path(__file__).resolve().parent.parent / 'auditoria101'))
from gerador import Familia


class Rotacao(Familia):
    """w s w girado uma posição, w livre: dependência que o aprendiz não tem como expressar."""
    def montar(self):
        pass

    def gerar(self, teste):
        w = self.aberta(teste and self.r.random() < .5)
        return w + self.sep[0] + w[1:] + w[0]

    def alterar(self, x):
        w = x.split(self.sep[0])[0]
        if self.r.random() < .5:
            return w + self.sep[0] + w
        v = list(w[1:] + w[0])
        v[self.r.randrange(len(v))] = self.r.choice(w)
        return w + self.sep[0] + ''.join(v)

    def membro(self, x):
        p = x.split(self.sep[0])
        return len(p) == 2 and bool(p[0]) and p[1] == p[0][1:] + p[0][0]


class MesmoTamanho(Familia):
    """w s v, livres, com o mesmo número de letras."""
    def montar(self):
        self.letras = [c for c in self.letras if len(c) == 1] or [c[0] for c in self.letras]

    def par(self, igual, teste=False):
        w = self.aberta(teste and self.r.random() < .5)
        while True:
            v = self.aberta()
            if (len(v) == len(w)) is igual:
                return w + self.sep[0] + v

    def gerar(self, teste):
        return self.par(True, teste)

    def alterar(self, x):
        return self.par(False)

    def membro(self, x):
        p = x.split(self.sep[0])
        return len(p) == 2 and bool(p[0]) and len(p[0]) == len(p[1])


class MesmaContagem(Familia):
    """n itens, barra, n itens: 1 a 3 no treino, 4 e 5 no teste."""
    def montar(self):
        self.a, self.b = self.lexico(8), self.lexico(8)

    def juntar(self, n, m):
        s, t = self.sep[:2]
        return s.join(self.r.choice(self.a) for _ in range(n)) + t + s.join(self.r.choice(self.b) for _ in range(m))

    def gerar(self, teste):
        n = self.r.randint(4, 5) if teste else self.r.randint(1, 3)
        return self.juntar(n, n)

    def alterar(self, x):
        n = self.r.randint(2, 5)
        return self.r.choice([self.juntar(n, n - 1), self.juntar(n - 1, n), self.trocar_letra(x)])

    def membro(self, x):
        s, t = self.sep[:2]
        p = [q.split(s) for q in x.split(t)]
        return (len(p) == 2 and len(p[0]) == len(p[1]) and all(i in self.a for i in p[0])
                and all(i in self.b for i in p[1]))


class Diferentes(Familia):
    """x s y do mesmo léxico, com x diferente de y: uma proibição que só aparece pela ausência."""
    def montar(self):
        self.itens = self.lexico(14)

    def gerar(self, teste):
        return self.sep[0].join(self.r.sample(self.itens, 2))

    def alterar(self, x):
        i = self.r.choice(self.itens)
        return i + self.sep[0] + i if self.r.random() < .5 else self.trocar_letra(x)

    def membro(self, x):
        p = x.split(self.sep[0])
        return len(p) == 2 and p[0] != p[1] and all(i in self.itens for i in p)


class DuasOpcoes(Familia):
    """A (B)? C (D)? sem separador."""
    def montar(self):
        self.a, self.c = self.lexico(6), self.lexico(6)
        self.b, self.d = self.lexico(3), self.lexico(3)

    def gerar(self, teste):
        r = self.r
        return (r.choice(self.a) + (r.choice(self.b) if r.random() < .5 else '') +
                r.choice(self.c) + (r.choice(self.d) if r.random() < .5 else ''))

    def alterar(self, x):
        a, b, c, d = (self.r.choice(q) for q in (self.a, self.b, self.c, self.d))
        return self.r.choice([a + b + self.r.choice(self.b) + c, a + c + d + self.r.choice(self.d), a + b,
                              a + d + c, self.trocar_letra(x)])

    def membro(self, x):
        return any(x == a + b + c + d for a in self.a for b in [''] + self.b for c in self.c for d in [''] + self.d)


class Independentes(Familia):
    """w s V s u: dois trechos livres sem relação entre si. Vigia o excesso de cautela."""
    def montar(self):
        self.v = self.lexico(8)

    def gerar(self, teste):
        s = self.sep[0]
        return self.aberta(teste and self.r.random() < .5) + s + self.r.choice(self.v) + s + self.aberta()

    def alterar(self, x):
        s = self.sep[0]
        w, v, u = x.split(s)
        return self.r.choice([s.join([w, u, v]), s.join([w, u]), s.join([w, v, v, u]), s.join([w, u, u])])

    def membro(self, x):
        p = x.split(self.sep[0])
        return len(p) == 3 and all(p) and p[1] in self.v


class Registros(Familia):
    """chave s valor (t chave s valor)*: 1 a 3 pares no treino, 4 a 6 no teste. Vigia o excesso de cautela."""
    def montar(self):
        self.k, self.v = self.lexico(8), self.lexico(8)

    def gerar(self, teste):
        n = self.r.randint(4, 6) if teste else self.r.randint(1, 3)
        s, t = self.sep[:2]
        return t.join(self.r.choice(self.k) + s + self.r.choice(self.v) for _ in range(n))

    def alterar(self, x):
        s, t = self.sep[:2]
        p = x.split(t)
        i = self.r.randrange(len(p))
        k, v = p[i].split(s)
        p[i] = self.r.choice([v + s + k, k, k + s + v + s + v])
        return self.r.choice([t.join(p), self.trocar_letra(x)])

    def membro(self, x):
        s, t = self.sep[:2]
        p = [q.split(s) for q in x.split(t)]
        return all(len(q) == 2 and q[0] in self.k and q[1] in self.v for q in p)


class Etiqueta(Familia):
    """abre_i w fecha_i, w livre: o fim depende do começo, com conteúdo nunca visto no meio."""
    def montar(self):
        self.abre, self.fecha = self.lexico(4), self.lexico(4)

    def juntar(self, i, w, j):
        s = self.sep[0]
        return s.join([self.abre[i], w, self.fecha[j]])

    def gerar(self, teste):
        i = self.r.randrange(4)
        return self.juntar(i, self.aberta(teste and self.r.random() < .5), i)

    def alterar(self, x):
        i, j = self.r.sample(range(4), 2)
        w = x.split(self.sep[0])[1]
        return self.r.choice([self.juntar(i, w, j), self.sep[0].join([self.fecha[i], w, self.abre[i]])])

    def membro(self, x):
        p = x.split(self.sep[0])
        return len(p) == 3 and bool(p[1]) and any((p[0], p[2]) == q for q in zip(self.abre, self.fecha))


RETIDAS = (Rotacao, MesmoTamanho, MesmaContagem, Diferentes, DuasOpcoes, Independentes, Registros, Etiqueta)
VIGIAS = ('Independentes', 'Registros', 'Etiqueta')
