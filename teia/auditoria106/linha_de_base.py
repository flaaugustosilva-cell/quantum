"""Linha de base da v106 no desenvolvimento. Em teia/: python -B auditoria106/linha_de_base.py

As duas configurações do Plano Mestre (seção 13) sem a TEIA:
- busca: copia a resposta do problema do treino mais parecido (pedaços de quatro letras);
- regras: um adaptador escrito à mão com as palavras dos modelos de desenvolvimento, que entrega
  os fatos ao mesmo raciocínio exato do gerador.
"""
from collections import Counter
from fractions import Fraction
from multiprocessing import Pool
from pathlib import Path
from statistics import mean
import math
import sys

AQUI = Path(__file__).resolve().parent
sys.path[0:1] = [str(AQUI), str(AQUI.parent)]
from aula import CONDICOES, Instancia, resolver


def _pedacos(texto):
    t = ' ' + texto.lower() + ' '
    return Counter(t[i:i + 4] for i in range(len(t) - 3))


class Busca:
    nome = 'busca'

    def __init__(self, treino):
        self.treino = [(_pedacos(' '.join(p['frases'])), p['resposta']) for p in treino]

    def responder(self, frases):
        q = _pedacos(' '.join(frases))
        def cos(a):
            return sum(min(q[g], a[g]) for g in q) / math.sqrt(sum(q.values()) * sum(a.values()))
        return max(self.treino, key=lambda x: cos(x[0]))[1]


UNIDADES = {'Hz': ('f', 1), 'kHz': ('f', 1000), 'm/s': ('v', 1), 'cm/s': ('v', Fraction(1, 100)),
            'm': ('λ', 1), 'cm': ('λ', Fraction(1, 100)), 's': ('T', 1), 'ms': ('T', Fraction(1, 1000))}
NOMES = (('comprimento', 'λ'), ('período', 'T'), ('frequência', 'f'), ('fonte', 'f'),
         ('velocidade', 'v'), ('meio', 'v'))


class Regras:
    nome = 'regras'

    def __init__(self, treino):
        pass

    @staticmethod
    def ler(frase):
        f = frase.lower()
        var = next((v for p, v in NOMES if p in f), None)
        palavras = frase.replace(', ', ' ').rstrip('.?').replace('. ', ' ').split()
        for k, p in enumerate(palavras[:-1]):
            if p[0].isdigit() and palavras[k + 1] in UNIDADES:
                u, fator = UNIDADES[palavras[k + 1]]
                estado = 'f' if any(x in f for x in ('final', 'passa a', 'outro meio')) else 'i'
                return ('dado', u, estado, Fraction(p.replace(',', '.')) * fator)
        if '?' in f or f.startswith('qual'):
            return ('pergunta', var)
        if 'pode mudar' in f or 'não sabemos' in f:
            return ('retira', var)
        if 'não muda' in f or 'é o mesmo' in f or 'é a mesma' in f:
            return ('constante', var)
        for p, k in (('dobra', 2), ('triplica', 3), ('metade', Fraction(1, 2))):
            if p in f:
                return ('muda', var, k)
        return ('nada',)

    def responder(self, frases):
        fatos = [self.ler(f) for f in frases]
        if not any(x[0] == 'pergunta' and x[1] for x in fatos):
            return None
        try:
            return resolver(fatos)
        except (KeyError, ZeroDivisionError, TypeError):
            return None


COMPARADORES = (Busca, Regras)


def contar(m, problemas):
    """{condição: [acerto, erro calado, não sei]} e a lista de conclusões obsoletas."""
    r = {c: [0, 0, 0] for c in CONDICOES}
    obsoletas = 0
    for p in problemas:
        a = m.responder(p['frases'])
        k = 0 if a == p['resposta'] else (2 if a is None else 1)
        r[p['condicao']][k] += 1
        if p['anterior'] is not None and a == p['anterior'] and a != p['resposta']:
            obsoletas += 1
    return {c: [x / sum(v) for x in v] for c, v in r.items()}, obsoletas


def medir(semente):
    inst = Instancia(semente)
    teste = inst.teste()
    return [contar(c(inst.treino), teste)[0] for c in COMPARADORES]


def texto(v):
    return '/'.join(f'{100 * x:.1f}' for x in v)


if __name__ == '__main__':
    with Pool() as p:
        r = p.map(medir, range(24))
    print('acerto/erro calado/não sei, em %; 24 instâncias de desenvolvimento, 12 problemas por condição')
    print('condição', *(c.nome for c in COMPARADORES), sep=' | ')
    for c in CONDICOES:
        print(c, *(texto([mean(x[k][c][j] for x in r) for j in range(3)]) for k in range(len(COMPARADORES))), sep=' | ')
