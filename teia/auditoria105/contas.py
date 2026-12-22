"""Contas em três linguagens (palavras, notação e Python) para a v105, com oráculo próprio.

Cada instância sorteia expressões (árvores) e as escreve nas três linguagens. O treino traz
triplas alinhadas de profundidade até 2. O teste traz pares de linguagens diferentes, mais fundos
(profundidade 3), que são equivalentes ou não. O oráculo compara as árvores por valor exato em
pontos sorteados; não usa nenhum candidato.
"""
from fractions import Fraction
import random

NUMEROS = {2: 'dois', 3: 'três', 4: 'quatro', 5: 'cinco', 6: 'seis', 7: 'sete', 8: 'oito', 9: 'nove',
           10: 'dez', 11: 'onze', 12: 'doze'}
DOMINIOS = {
    'ondas': {'lambda um': ('λ₁', 'lambda_1'), 'velocidade': ('v', 'v'), 'frequência': ('f', 'f'),
              'período': ('T', 'T')},
    'circuito': {'tensão': ('U', 'U'), 'corrente': ('i', 'i'), 'resistência': ('R', 'R'),
                 'potência': ('P', 'P')},
    'geometria': {'o lado': ('ℓ', 'lado'), 'o raio': ('r', 'raio'), 'a altura': ('h', 'h'),
                  'a base': ('b', 'base')},
    'gases': {'pressão': ('p', 'p'), 'volume': ('V', 'V'), 'temperatura': ('Θ', 'theta'),
              'quantidade': ('n', 'n')},
}
# Operações: nome -> (aridade, palavras, notação, Python, função)
OPERACOES = {
    'soma': (2, 'a soma de {} e {}', '({}+{})', '({} + {})', lambda a, b: a + b),
    'diferenca': (2, 'a diferença entre {} e {}', '({}−{})', '({} - {})', lambda a, b: a - b),
    'produto': (2, 'o produto de {} e {}', '({}·{})', '({} * {})', lambda a, b: a * b),
    'razao': (2, 'a razão entre {} e {}', '({}/{})', '({} / {})', lambda a, b: a / b),
    'metade': (1, 'a metade de {}', '({}/2)', '({} / 2)', lambda a: a / 2),
    'dobro': (1, 'o dobro de {}', '(2·{})', '(2 * {})', lambda a: 2 * a),
    # só nas retidas
    'triplo': (1, 'o triplo de {}', '(3·{})', '(3 * {})', lambda a: 3 * a),
    'quadrado': (1, 'o quadrado de {}', '({}²)', '({} ** 2)', lambda a: a * a),
    'inverso': (1, 'o inverso de {}', '(1/{})', '(1 / {})', lambda a: 1 / a),
}
DESENVOLVIMENTO = (('ondas', ('soma', 'diferenca', 'produto', 'razao', 'metade', 'dobro')),
                   ('circuito', ('soma', 'diferenca', 'produto', 'razao', 'metade', 'dobro')))
RETIDAS = (('geometria', ('soma', 'diferenca', 'produto', 'razao', 'metade', 'triplo', 'quadrado')),
           ('gases', ('soma', 'produto', 'razao', 'dobro', 'inverso', 'quadrado')))
LINGUAS = ('palavras', 'notacao', 'python')


class Instancia:
    def __init__(self, dominio, operacoes, semente, n_treino=120):
        self.r = random.Random(f'{dominio}:{semente}')
        self.variaveis = DOMINIOS[dominio]
        self.operacoes = operacoes
        self.numeros = sorted(self.r.sample(sorted(NUMEROS), 7))
        vistos, self.treino = set(), []
        # Todos os átomos aparecem sozinhos no treino; depois, expressões de profundidade 1 e 2.
        for a in [('var', v) for v in self.variaveis] + [('num', n) for n in self.numeros]:
            self.treino.append(self.escrever(a))
            vistos.add(a)
        for _ in range(20000):
            if len(self.treino) == n_treino:
                break
            e = self.arvore(self.r.randint(1, 2))
            if e not in vistos:
                vistos.add(e)
                self.treino.append(self.escrever(e))
        self._vistos = vistos

    def arvore(self, profundidade):
        if profundidade == 0:
            if self.r.random() < .6:
                return 'var', self.r.choice(sorted(self.variaveis))
            return 'num', self.r.choice(self.numeros)
        op = self.r.choice(self.operacoes)
        filhos = [self.arvore(profundidade - 1 if k == 0 else self.r.randint(0, profundidade - 1))
                  for k in range(OPERACOES[op][0])]
        self.r.shuffle(filhos)
        return (op, *filhos)

    def escrever(self, e):
        """{'palavras': ..., 'notacao': ..., 'python': ...}"""
        if e[0] == 'var':
            p, (n, py) = e[1], self.variaveis[e[1]]
            return {'palavras': p, 'notacao': n, 'python': py}
        if e[0] == 'num':
            return {'palavras': NUMEROS[e[1]], 'notacao': str(e[1]), 'python': str(e[1])}
        _, pal, nota, py, _ = OPERACOES[e[0]]
        filhos = [self.escrever(f) for f in e[1:]]
        return {'palavras': pal.format(*(f['palavras'] for f in filhos)),
                'notacao': nota.format(*(f['notacao'] for f in filhos)),
                'python': py.format(*(f['python'] for f in filhos))}

    def valor(self, e, pontos):
        if e[0] == 'var':
            return pontos[e[1]]
        if e[0] == 'num':
            return Fraction(e[1])
        args = [self.valor(f, pontos) for f in e[1:]]
        return OPERACOES[e[0]][4](*args)

    def equivalentes(self, a, b):
        """Oráculo: valores iguais em 8 pontos racionais sorteados (sem zero)."""
        r = random.Random(repr((a, b)))
        for _ in range(8):
            pontos = {v: Fraction(r.randint(1, 97), r.randint(1, 13)) for v in self.variaveis}
            try:
                if self.valor(a, pontos) != self.valor(b, pontos):
                    return False
            except ZeroDivisionError:
                continue
        return True

    def mexer(self, e):
        """Uma mudança pequena: inverter a ordem de uma operação, trocar operação, número ou variável."""
        r = self.r
        if e[0] in ('var', 'num') or r.random() < .3:
            if e[0] == 'var' or (e[0] not in ('num',) and r.random() < .5):
                return 'var', r.choice(sorted(self.variaveis))
            return 'num', r.choice(self.numeros)
        if len(e) == 3 and r.random() < .4:
            return (e[0], e[2], e[1])
        if r.random() < .4:
            mesma = [o for o in self.operacoes if OPERACOES[o][0] == len(e) - 1 and o != e[0]]
            if mesma:
                return (r.choice(mesma), *e[1:])
        k = r.randrange(1, len(e))
        return e[:k] + (self.mexer(e[k]),) + e[k + 1:]

    def teste(self, n=40):
        """n pares equivalentes e n não equivalentes, em linguagens diferentes, de profundidade 3."""
        pos, neg = [], []
        pares = [('palavras', 'notacao'), ('palavras', 'python'), ('python', 'notacao')]
        for _ in range(20000):
            if len(pos) == n and len(neg) == n:
                break
            a = self.arvore(3)
            la, lb = self.r.choice(pares)
            if len(pos) < n:
                b = a if self.r.random() < .7 or a[0] not in ('soma', 'produto') else (a[0], a[2], a[1])
                pos.append((self.escrever(a)[la], self.escrever(b)[lb]))
            if len(neg) < n:
                b = self.mexer(a)
                if not self.equivalentes(a, b):
                    neg.append((self.escrever(a)[la], self.escrever(b)[lb]))
        # O par do Plano Mestre, quando a instância tem metade e uma variável λ.
        if 'metade' in self.operacoes and 'lambda um' in self.variaveis:
            neg[0] = ('a metade de lambda um', '(2/λ₁)')
            pos[0] = ('a metade de lambda um', '(lambda_1 / 2)')
        assert len(pos) == n and len(neg) == n
        return pos, neg


def instancias(grupo, semente):
    return [Instancia(d, ops, f'{semente}') for d, ops in grupo]
