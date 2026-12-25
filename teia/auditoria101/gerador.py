"""Famílias sintéticas da v101 e oráculo de pertinência. Não importa o candidato.

Cada instância sorteia alfabeto, léxicos e separadores próprios. O aprendiz recebe só
`treino`. `membro` decide pela definição da família, sem consultar quem gerou o texto.
"""
import random
import unicodedata

ALFABETOS = {
    'latim': 'abcdefghijklmnopqrstuvwxyz',
    'acentos_nfc': 'áâãàéêíóôõúçabcdefgilmnorstu',
    'grego': 'αβγδεζηθικλμνξοπρστυφχψω',
    'cirilico': 'абвгдежзиклмнопрстуфхцчшщэюя',
    'cjk': '水火山川日月木金土人口手目耳心石田力大小中上下天雨風花草虫魚鳥馬',
    'simbolos': '∀∃∈∉⊂⊃∪∩∧∨¬⇒⇔∑∏√∞∂∇≤≥≠≈±×÷',
    'emoji': '🐶🐱🐭🐹🐰🦊🐻🐼🐨🐯🦁🐮🐷🐸🐵🐔🐧🐦🐤🦆🦅🦉',
}
SEPARADORES = ' ,;:|/-_=+*#@~.!?&%$'
INEDITOS = '𐌰𐌱𐌲𐌳𐌴𐌵𐌶𐌷𐌸𐌹𐌺𐌻𐌼𐌽𐌾𐌿𐍀ԱԲԳԴԵԶԷԸԹԺԻԼԽԾԿՀՁՂՃՄ'


def _alfabeto(r):
    nome = r.choice(sorted(ALFABETOS))
    letras = list(ALFABETOS[nome])
    if nome == 'acentos_nfc' and r.random() < .5:
        nome, letras = 'acentos_nfd', [unicodedata.normalize('NFD', c) for c in letras]
    return nome, letras


def _palavras(r, letras, n, usadas, menor=2, maior=5):
    saida = []
    while len(saida) < n:
        p = ''.join(r.choice(letras) for _ in range(r.randint(menor, maior)))
        if p not in usadas:
            usadas.add(p)
            saida.append(p)
    return saida


class Familia:
    """Subclasses definem `montar`, `gerar(teste)`, `alterar(texto)` e `membro`."""
    n_treino = 120

    def __init__(self, semente, n_treino=None):
        self.r = random.Random(f'{type(self).__name__}:{semente}')
        self.alfabeto, self.letras = _alfabeto(self.r)
        self.sep = self.r.sample(SEPARADORES, 6)
        self.usadas = set()
        self.montar()
        self.treino = [self.gerar(False) for _ in range(n_treino or self.n_treino)]
        assert all(map(self.membro, self.treino))

    def lexico(self, n):
        return _palavras(self.r, self.letras, n, self.usadas)

    def aberta(self, inedita=False):
        letras = list(INEDITOS) if inedita else self.letras
        return ''.join(self.r.choice(letras) for _ in range(self.r.randint(3, 6)))

    def teste(self, n=40):
        """n positivos ausentes do treino e n negativos reprovados pelo oráculo."""
        vistos, positivos, negativos = set(self.treino), [], []
        for alvo, criar, valido in ((positivos, lambda: self.gerar(True), True),
                                    (negativos, lambda: self.alterar(self.gerar(True)), False)):
            for _ in range(20000):
                if len(alvo) == n:
                    break
                x = criar()
                if x not in vistos and self.membro(x) is valido:
                    vistos.add(x)
                    alvo.append(x)
            assert len(alvo) == n, type(self).__name__
        return positivos, negativos

    def trocar_letra(self, x):
        """Troca um caractere por outro já presente no próprio texto (sem pista de novidade)."""
        i = self.r.randrange(len(x))
        return x[:i] + self.r.choice(x) + x[i + 1:]


# --- desenvolvimento -------------------------------------------------------------------

class Molde(Familia):
    """A s B t C, três léxicos fechados."""
    def montar(self):
        self.classes = [self.lexico(8) for _ in range(3)]

    def juntar(self, partes):
        return partes[0] + self.sep[0] + partes[1] + self.sep[1] + partes[2]

    def gerar(self, teste):
        return self.juntar([self.r.choice(c) for c in self.classes])

    def alterar(self, x):
        partes = [self.r.choice(c) for c in self.classes]
        if self.r.random() < .5:
            i, j = self.r.sample(range(3), 2)
            partes[i] = self.r.choice(self.classes[j])
            return self.juntar(partes)
        return self.trocar_letra(x)

    def membro(self, x):
        return any(x == self.juntar([a, b, c]) for a in self.classes[0]
                   for b in self.classes[1] for c in self.classes[2])


class Copia(Familia):
    """w s w, w livre; metade dos testes usa caracteres nunca vistos."""
    def montar(self):
        pass

    def gerar(self, teste):
        w = self.aberta(teste and self.r.random() < .5)
        return w + self.sep[0] + w

    def alterar(self, x):
        w = x.split(self.sep[0])[0]
        letras = list(w)
        i = self.r.randrange(len(w))
        letras[i] = self.r.choice(w)
        return w + self.sep[0] + ''.join(letras)

    def membro(self, x):
        partes = x.split(self.sep[0])
        return len(partes) == 2 and partes[0] == partes[1] and bool(partes[0])


class Lista(Familia):
    """item (s item)*: 1 a 4 no treino, 5 a 7 no teste."""
    def montar(self):
        self.itens = self.lexico(12)

    def gerar(self, teste):
        n = self.r.randint(5, 7) if teste else self.r.randint(1, 4)
        return self.sep[0].join(self.r.choice(self.itens) for _ in range(n))

    def alterar(self, x):
        partes = x.split(self.sep[0])
        i = self.r.randrange(len(partes))
        modo = self.r.randrange(3)
        if modo == 0:
            return self.trocar_letra(x)
        if modo == 1:
            partes[i] += partes[i - 1]
        else:
            partes[i] = ''
        return self.sep[0].join(partes)

    def membro(self, x):
        return all(p in self.itens for p in x.split(self.sep[0]))


class Colado(Familia):
    """A B sem separador."""
    def montar(self):
        self.classes = [self.lexico(14) for _ in range(2)]

    def gerar(self, teste):
        return ''.join(self.r.choice(c) for c in self.classes)

    def alterar(self, x):
        a, b = (self.r.choice(c) for c in self.classes)
        a2 = self.r.choice(self.classes[0])
        return self.r.choice([b + a, a + a2, a, self.trocar_letra(x)])

    def membro(self, x):
        return any(x == a + b for a in self.classes[0] for b in self.classes[1])


# --- retidas ---------------------------------------------------------------------------

class Concordancia(Familia):
    """abre_i B s C fecha_i: a última parte depende da primeira, à distância."""
    def montar(self):
        self.abre, self.fecha = self.lexico(4), self.lexico(4)
        self.b, self.c = self.lexico(6), self.lexico(6)

    def juntar(self, i, b, c, j):
        s, t, u = self.sep[:3]
        return self.abre[i] + s + b + t + c + u + self.fecha[j]

    def gerar(self, teste):
        i = self.r.randrange(4)
        return self.juntar(i, self.r.choice(self.b), self.r.choice(self.c), i)

    def alterar(self, x):
        if self.r.random() < .5:
            return self.trocar_letra(x)
        i, j = self.r.sample(range(4), 2)
        return self.juntar(i, self.r.choice(self.b), self.r.choice(self.c), j)

    def membro(self, x):
        return any(x == self.juntar(i, b, c, i) for i in range(4) for b in self.b for c in self.c)


class Espelho(Familia):
    """w s inverso(w), w livre."""
    def montar(self):
        pass

    def gerar(self, teste):
        w = self.aberta(teste and self.r.random() < .5)
        return w + self.sep[0] + w[::-1]

    def alterar(self, x):
        w = x.split(self.sep[0])[0]
        if self.r.random() < .5:
            return w + self.sep[0] + w
        v = list(w[::-1])
        v[self.r.randrange(len(v))] = self.r.choice(w)
        return w + self.sep[0] + ''.join(v)

    def membro(self, x):
        partes = x.split(self.sep[0])
        return len(partes) == 2 and partes[0] == partes[1][::-1] and bool(partes[0])


class Opcional(Familia):
    """A B? C sem separador."""
    def montar(self):
        self.a, self.b, self.c = self.lexico(8), self.lexico(4), self.lexico(8)

    def gerar(self, teste):
        meio = self.r.choice(self.b) if self.r.random() < .5 else ''
        return self.r.choice(self.a) + meio + self.r.choice(self.c)

    def alterar(self, x):
        a, b, c = self.r.choice(self.a), self.r.choice(self.b), self.r.choice(self.c)
        return self.r.choice([a + b + self.r.choice(self.b) + c, a + b, c + b + a, self.trocar_letra(x)])

    def membro(self, x):
        return any(x == a + b + c for a in self.a for b in [''] + self.b for c in self.c)


class Retomada(Familia):
    """w s V s w: w livre repetido à distância, V de léxico fechado."""
    def montar(self):
        self.v = self.lexico(8)

    def gerar(self, teste):
        w = self.aberta(teste and self.r.random() < .5)
        return self.sep[0].join([w, self.r.choice(self.v), w])

    def alterar(self, x):
        w, v, _ = x.split(self.sep[0])
        if self.r.random() < .5:
            u = list(w)
            u[self.r.randrange(len(u))] = self.r.choice(w)
            return self.sep[0].join([w, v, ''.join(u)])
        return self.sep[0].join([w, w, w])

    def membro(self, x):
        partes = x.split(self.sep[0])
        return len(partes) == 3 and partes[0] == partes[2] and bool(partes[0]) and partes[1] in self.v


class Aninhada(Familia):
    """S -> P | P ( S ): profundidade 0 a 2 no treino, 3 e 4 no teste. Livre de contexto."""
    def montar(self):
        self.p = self.lexico(10)

    def gerar(self, teste):
        n = self.r.randint(3, 4) if teste else self.r.randint(0, 2)
        a, f = self.sep[:2]
        return a.join(self.r.choice(self.p) for _ in range(n + 1)) + f * n

    def alterar(self, x):
        f = self.sep[1]
        return self.r.choice([x + f, x[:-1], self.trocar_letra(x)])

    def membro(self, x):
        a, f = self.sep[:2]
        corpo = x.rstrip(f)
        partes = corpo.split(a)
        return len(partes) - 1 == len(x) - len(corpo) and all(p in self.p for p in partes)


class DoisMoldes(Familia):
    """A s B ou B t C t A: a ordem depende do separador."""
    def montar(self):
        self.a, self.b, self.c = (self.lexico(7) for _ in range(3))

    def gerar(self, teste):
        a, b, c = self.r.choice(self.a), self.r.choice(self.b), self.r.choice(self.c)
        s, t = self.sep[:2]
        return a + s + b if self.r.random() < .3 else t.join([b, c, a])

    def alterar(self, x):
        a, b, c = self.r.choice(self.a), self.r.choice(self.b), self.r.choice(self.c)
        s, t = self.sep[:2]
        return self.r.choice([b + s + a, a + t + b, t.join([a, c, b]), t.join([b, c]), self.trocar_letra(x)])

    def membro(self, x):
        s, t = self.sep[:2]
        p, q = x.split(s), x.split(t)
        return (len(p) == 2 and p[0] in self.a and p[1] in self.b) or (
            len(q) == 3 and q[0] in self.b and q[1] in self.c and q[2] in self.a)


# --- controle --------------------------------------------------------------------------

class Aleatoria(Familia):
    """Caracteres independentes: não há estrutura a descobrir além de alfabeto e tamanho."""
    def montar(self):
        self.letras = self.letras + self.sep[:3]

    def gerar(self, teste):
        return ''.join(self.r.choice(self.letras) for _ in range(self.r.randint(6, 16)))

    def membro(self, x):
        return True


DESENVOLVIMENTO = (Molde, Copia, Lista, Colado)
RETIDAS = (Concordancia, Espelho, Opcional, Retomada, Aninhada, DoisMoldes)


def textos_reversiveis(semente, n=400):
    """Casos de codificação: Unicode misto, NFC/NFD, ZWJ, BOM, nulo e bytes inválidos."""
    r = random.Random(f'reversivel:{semente}')
    pecas = ['é', 'e\u0301', '👩\u200d🔬', '🇧🇷', '\ufeff', '\0', '\r\n', '\u202e', 'ﬁ', '한', '각', '𝒜', ' ', '\ud7ff']
    saida = [b'', b'\xff', b'\xc3', b'\xed\xa0\x80', b'\xf4\x90\x80\x80', bytes(range(256))]
    for i in range(n):
        if i % 4 == 0:
            saida.append(bytes(r.randrange(256) for _ in range(r.randint(1, 40))))
        else:
            letras = r.choice(sorted(ALFABETOS.values()))
            saida.append(''.join(r.choice(pecas) if r.random() < .3 else r.choice(letras)
                                 for _ in range(r.randint(1, 30))).encode())
    return saida
