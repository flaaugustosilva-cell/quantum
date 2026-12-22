"""Respostas da aula de ondas, da relação ao português, para a v107, com o texto certo do gerador.

Cada resposta é uma árvore escrita como texto formal, por exemplo
  com(v;valor(λ;igual(div(q(20;m/s);q(10;Hz));q(2;m))))
e o português certo é
  "Com a velocidade constante, o comprimento de onda final é 20 m/s ÷ 10 Hz = 2 m."
O treino traz respostas inteiras e as partes de cada uma (como um banco de frases alinhadas).
O teste traz respostas inteiras com combinações que o treino não tem: grandeza pedida, premissa
ou grandeza que falta diferentes (RETIDAS) e números novos.
"""
from fractions import Fraction
import random

NOMES = {'f': 'a frequência', 'v': 'a velocidade', 'λ': 'o comprimento de onda', 'T': 'o período'}
UNIDADES = {'f': 'Hz', 'v': 'm/s', 'λ': 'm', 'T': 's'}
# alvo -> relações (tipo, operandos)
RELACOES = {'λ': (('div', ('v', 'f')), ('vezes', ('v', 'T'))), 'T': (('inv', ('f',)), ('div', ('λ', 'v'))),
            'f': (('div', ('v', 'λ')), ('inv', ('T',))), 'v': (('vezes', ('λ', 'f')), ('div', ('λ', 'T')))}
DESENVOLVIMENTO = dict(alvos=('λ', 'T'), premissas=('v',), faltas=('v',))
RETIDAS = dict(alvos=('f', 'v'), premissas=('f', 'λ', 'T'), faltas=('f', 'λ', 'T'))


def numero(x):
    """Fração em decimal com vírgula (até 3 casas)."""
    x = Fraction(x)
    if x.denominator == 1:
        return str(x.numerator)
    return f'{float(x):.3f}'.rstrip('0').replace('.', ',')


def render(no):
    """O português certo de um nó (sem maiúscula inicial)."""
    tipo = no[0]
    if tipo == 'var':
        return NOMES[no[1]]
    if tipo == 'num':
        return numero(no[1])
    if tipo == 'uni':
        return no[1]
    if tipo == 'q':
        return f'{render(no[1])} {render(no[2])}'
    if tipo == 'div':
        return f'{render(no[1])} ÷ {render(no[2])}'
    if tipo == 'vezes':
        return f'{render(no[1])} × {render(no[2])}'
    if tipo == 'inv':
        return f'1 ÷ {render(no[1])}'
    if tipo == 'igual':
        return f'{render(no[1])} = {render(no[2])}'
    if tipo == 'valor':
        return f'{render(no[1])} final é {render(no[2])}.'
    if tipo == 'com':
        return f'com {render(no[1])} constante, {render(no[2])}'
    if tipo == 'cond':
        return f'supondo que não mude, {render(no[1])} final será {render(no[2])}.'
    if tipo == 'falta':
        return f'falta saber {render(no[1])} final. {maiuscula(render(no[2]))}'
    raise ValueError(tipo)


def formal(no):
    tipo = no[0]
    if tipo in ('var', 'uni'):
        return no[1]
    if tipo == 'num':
        return numero(no[1])
    return f'{tipo}({";".join(formal(x) for x in no[1:])})'


def maiuscula(t):
    return t[:1].upper() + t[1:]


def partes(no):
    yield no
    if no[0] not in ('var', 'num', 'uni'):
        for x in no[1:]:
            yield from partes(x)


class Instancia:
    def __init__(self, semente, n_treino=60, grupo=DESENVOLVIMENTO):
        self.r = random.Random(f'resp:{semente}')
        self.grupo = grupo
        treino = [self.resposta(self.r.choice(('valor', 'com', 'falta')), DESENVOLVIMENTO) for _ in range(n_treino)]
        vistos = {}
        for a in treino:
            for p in partes(a):
                vistos.setdefault(formal(p), render(p))
        # Todos os nomes e unidades aparecem sozinhos no treino (o léxico).
        for v in NOMES:
            vistos.setdefault(v, render(('var', v)))
            vistos.setdefault(UNIDADES[v], UNIDADES[v])
        self.treino = sorted(vistos.items())

    def q(self, var, valor):
        return ('q', ('num', valor), ('uni', UNIDADES[var]))

    def conta(self, alvo):
        """(nó da conta igual(...), resultado) com valores sorteados."""
        r = self.r
        tipo, ops = r.choice(RELACOES[alvo])
        while True:
            vals = [Fraction(r.choice([2, 4, 5, 8, 10, 20, 25, 40, 50, 100]), r.choice([1, 1, 1, 2, 10])) for _ in ops]
            res = (vals[0] / vals[1] if tipo == 'div' else vals[0] * vals[1] if tipo == 'vezes' else 1 / vals[0])
            if (res * 1000).denominator == 1:
                break
        no = (tipo, *(self.q(o, v) for o, v in zip(ops, vals)))
        return ('igual', no, self.q(alvo, res)), ops

    def resposta(self, forma, grupo):
        r = self.r
        if forma == 'falta':
            x = r.choice(grupo['faltas'])
            alvo = r.choice([a for a in RELACOES if any(x in ops for _, ops in RELACOES[a]) and a != x])
            while True:
                conta, ops = self.conta(alvo)
                if x in ops:
                    break
            return ('falta', ('var', x), ('cond', ('var', alvo), conta[2]))
        alvo = r.choice(grupo['alvos'])
        conta, ops = self.conta(alvo)
        no = ('valor', ('var', alvo), conta)
        if forma == 'com':
            escolhas = [p for p in grupo['premissas'] if p != alvo]
            no = ('com', ('var', r.choice(escolhas)), no)
        return no

    def teste(self, n=12):
        """n respostas de cada forma: valor sem premissa, com premissa e falta."""
        return [(formal(a), maiuscula(render(a))) for forma in ('valor', 'com', 'falta')
                for a in (self.resposta(forma, self.grupo) for _ in range(n))]
