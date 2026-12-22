"""v105 — ler a mesma conta em palavras, notação e Python.

A TEIA aprende, só com triplas alinhadas do treino, moldes de tradução entre linguagens: se o
trecho p de um texto em palavras corresponde ao trecho n da notação (porque os dois formam,
sozinhos, outra tripla do treino), trocar p e n por uma lacuna dá um molde, como
"a metade de #1" ↔ "(#1/2)". Moldes com uma ou duas lacunas se aplicam de forma recursiva, e
assim traduzem contas mais fundas que as do treino. Para decidir se duas contas são a mesma, as
duas são levadas à notação e calculadas por uma calculadora exata em pontos sorteados.

Operadores embutidos: igualdade de trechos, substituição em lacunas e a calculadora de notação
(números, variáveis, + − · / ² e parênteses). A calculadora é uma ferramenta exata, separada da
leitura, como pede o Plano Mestre (seção 15). Nenhum molde é escrito à mão.
"""
from collections import Counter
from fractions import Fraction
import random

ALVO = 'notacao'
DIGITOS = '0123456789'  # str.isdigit aceitaria '²'
MINIMO_SUPORTE = 2


def _ocorrencias(texto, trecho):
    i = texto.find(trecho)
    while i >= 0:
        yield i
        i = texto.find(trecho, i + 1)


class Tradutor:
    """Traduz textos de uma linguagem para a notação com moldes aprendidos."""

    def __init__(self, pares):
        self.dicionario = dict(pares)
        self.moldes = self._moldes(pares)

    def _moldes(self, pares):
        contagem, exemplos = Counter(), {}
        menores = sorted(pares, key=lambda p: len(p[0]))
        for origem, alvo in pares:
            dentro = [(o, a) for o, a in menores if o != origem and o in origem and a in alvo and len(o) < len(origem)]
            candidatos = []
            for o, a in dentro:
                io, ja = list(_ocorrencias(origem, o)), list(_ocorrencias(alvo, a))
                if len(io) == 1 and len(ja) == 1:  # trecho repetido não diz qual lado é qual
                    candidatos.append(((io[0], io[0] + len(o)), (ja[0], ja[0] + len(a)), o))
            for k, (po, pa, o1) in enumerate(candidatos):
                molde = (origem[:po[0]] + '#1' + origem[po[1]:], alvo[:pa[0]] + '#1' + alvo[pa[1]:])
                contagem[molde] += 1
                exemplos.setdefault(molde, set()).add(o1)
                for qo, qa, o2 in candidatos[k + 1:]:
                    if po[1] <= qo[0] and (pa[1] <= qa[0] or qa[1] <= pa[0]):
                        a1, a2 = (('#1', '#2') if pa[1] <= qa[0] else ('#2', '#1'))
                        mo = origem[:po[0]] + '#1' + origem[po[1]:qo[0]] + '#2' + origem[qo[1]:]
                        lo, hi = sorted([(pa, '#1'), (qa, '#2')])
                        ma = alvo[:lo[0][0]] + lo[1] + alvo[lo[0][1]:hi[0][0]] + hi[1] + alvo[hi[0][1]:]
                        molde = (mo, ma)
                        contagem[molde] += 1
                        exemplos.setdefault(molde, set()).add((o1, o2))
        # Fica o molde visto com recheios diferentes; o mais específico (mais letras fixas) vem antes.
        bons = [m for m, n in contagem.items() if n >= MINIMO_SUPORTE and len(exemplos[m]) >= MINIMO_SUPORTE]
        # Segunda passada: um molde de uma lacuna com um trecho conhecido fixo, como
        # "a soma de #1 e frequência" ↔ "(#1+f)", vira molde de duas lacunas quando dois moldes
        # diferentes levam ao mesmo resultado.
        derivados = {}
        for mo, ma in bons:
            if '#2' in mo:
                continue
            for o, a in menores:
                io, ja = list(_ocorrencias(mo, o)), list(_ocorrencias(ma, a))
                if len(io) != 1 or len(ja) != 1 or '#' in o or '#' in a:
                    continue
                i, j = io[0], ja[0]
                if mo.find('#1') in range(i - 1, i + len(o)) or ma.find('#1') in range(j - 1, j + len(a)):
                    continue
                novo_o = mo[:i] + '#X' + mo[i + len(o):]
                novo_a = ma[:j] + '#X' + ma[j + len(a):]
                primeiro = '#1' if novo_o.find('#1') < novo_o.find('#X') else '#X'
                troca = {primeiro: '#A', ('#X' if primeiro == '#1' else '#1'): '#B'}
                for velho, marca in troca.items():
                    novo_o, novo_a = novo_o.replace(velho, marca), novo_a.replace(velho, marca)
                molde = tuple(x.replace('#A', '#1').replace('#B', '#2') for x in (novo_o, novo_a))
                derivados.setdefault(molde, set()).add((mo, ma))
        bons += [m for m, origem in derivados.items() if len(origem) >= MINIMO_SUPORTE and m not in bons]
        return sorted(bons, key=lambda m: (-len(m[0].replace('#1', '').replace('#2', '')), m))

    def traduzir(self, texto, profundidade=0):
        if texto in self.dicionario:
            return self.dicionario[texto]
        if profundidade > 12:
            return None
        for origem, alvo in self.moldes:
            for recheio in self._casar(origem, texto):
                partes = [self.traduzir(r, profundidade + 1) for r in recheio]
                if all(p is not None for p in partes):
                    saida = alvo
                    for k, p in enumerate(partes, 1):
                        saida = saida.replace(f'#{k}', p)
                    return saida
        return None

    @staticmethod
    def _casar(molde, texto):
        """Recheios possíveis das lacunas #1 e #2 (na ordem em que aparecem no molde)."""
        pedacos, lacunas, resto = [], [], molde
        while True:
            k = min((resto.find(t), t) for t in ('#1', '#2') if t in resto) if '#' in resto else None
            if k is None:
                pedacos.append(resto)
                break
            pedacos.append(resto[:k[0]])
            lacunas.append(k[1])
            resto = resto[k[0] + 2:]
        if not texto.startswith(pedacos[0]) or not texto.endswith(pedacos[-1]):
            return
        def busca(pos, k, achados):
            if k == len(lacunas):
                if pos == len(texto):
                    yield achados
                return
            seguinte = pedacos[k + 1]
            fim = len(texto) - len(pedacos[-1]) if k + 1 == len(lacunas) else None
            posicoes = [fim] if fim is not None else list(_ocorrencias(texto, seguinte))
            for j in posicoes:
                if j is not None and j > pos and (fim is None or texto[j:].endswith(pedacos[-1])):
                    yield from busca(j + len(seguinte), k + 1, achados + [(lacunas[k], texto[pos:j])])
        for achados in busca(len(pedacos[0]), 0, []):
            yield [t for _, t in sorted(achados)]


class Calculadora:
    """Calcula notação exata: números, variáveis, + − · / ², parênteses. Erro de leitura devolve None."""
    OPS = {'+': lambda a, b: a + b, '−': lambda a, b: a - b, '·': lambda a, b: a * b, '/': lambda a, b: a / b}

    def __init__(self, variaveis):
        self.variaveis = sorted(variaveis, key=len, reverse=True)

    def valor(self, texto, pontos):
        self.t, self.i, self.p = texto, 0, pontos
        v = self._expr()
        return v if self.i == len(texto) else None

    def _expr(self):
        v = self._fator()
        while v is not None and self.i < len(self.t) and self.t[self.i] in self.OPS:
            op = self.t[self.i]
            self.i += 1
            w = self._fator()
            if w is None:
                return None
            v = self.OPS[op](v, w)
        return v

    def _fator(self):
        t = self.t
        if self.i < len(t) and t[self.i] == '(':
            self.i += 1
            v = self._expr()
            if v is None or self.i >= len(t) or t[self.i] != ')':
                return None
            self.i += 1
        elif self.i < len(t) and t[self.i] in DIGITOS:
            j = self.i
            while j < len(t) and t[j] in DIGITOS:
                j += 1
            v, self.i = Fraction(int(t[self.i:j])), j
        else:
            nome = next((n for n in self.variaveis if t.startswith(n, self.i)), None)
            if nome is None:
                return None
            v = self.p[nome]
            self.i += len(nome)
        while self.i < len(t) and t[self.i] == '²':
            v, self.i = v * v, self.i + 1
        return v


class Aprendiz:
    """`Aprendiz(triplas)`; `responder(a, b)` diz se as contas são iguais (True, False ou None)."""

    def __init__(self, triplas):
        if not triplas:
            raise ValueError('são necessárias triplas de treino')
        linguas = [l for l in triplas[0] if l != ALVO]
        self.tradutores = {l: Tradutor([(t[l], t[ALVO]) for t in triplas]) for l in linguas}
        # Variáveis: alvos de uma palavra só no treino que não são números.
        self.variaveis = sorted({t[ALVO] for t in triplas if not any(c in t[ALVO] for c in '()0123456789')})
        self.calculadora = Calculadora(self.variaveis)
        self.origem = {t[l]: l for t in triplas for l in t}

    def para_notacao(self, texto):
        try:
            if Calculadora(self.variaveis).valor(texto, {v: Fraction(7, 3) for v in self.variaveis}) is not None:
                return texto
        except ZeroDivisionError:
            return texto
        for tradutor in self.tradutores.values():
            n = tradutor.traduzir(texto)
            if n is not None:
                return n
        return None

    def responder(self, a, b):
        na, nb = self.para_notacao(a), self.para_notacao(b)
        if na is None or nb is None:
            return None
        r = random.Random(repr((na, nb)))
        for _ in range(8):
            pontos = {v: Fraction(r.randint(1, 97), r.randint(1, 13)) for v in self.variaveis}
            try:
                va, vb = self.calculadora.valor(na, pontos), self.calculadora.valor(nb, pontos)
            except ZeroDivisionError:
                continue
            if va is None or vb is None:
                return None
            if va != vb:
                return False
        return True

    def bytes_modelo(self):
        return sum(len((o + a).encode()) + 2 for t in self.tradutores.values() for o, a in t.moldes) + sum(
            len((o + a).encode()) + 2 for t in self.tradutores.values() for o, a in t.dicionario.items())
