"""Linha de base da v107 no desenvolvimento. Em teia/: python -B auditoria107/linha_de_base.py

- copia: devolve o texto da resposta do treino de forma mais parecida (pedaços de quatro letras);
- troca: pega a resposta do treino mais parecida com a mesma forma de fora e troca os números,
  na ordem, pelos números da resposta pedida.
"""
from collections import Counter
from multiprocessing import Pool
from pathlib import Path
from statistics import mean
import math
import sys

AQUI = Path(__file__).resolve().parent
sys.path[0:1] = [str(AQUI), str(AQUI.parent)]
from respostas import Instancia

FORMAS = ('valor', 'com', 'falta')


def _pedacos(t):
    t = f' {t} '
    return Counter(t[i:i + 4] for i in range(len(t) - 3))


def _numeros(t, sep):
    """Números de um texto (formal: separados por ; e parênteses; português: por espaço)."""
    for c in '();' if sep == 'formal' else ' .':
        t = t.replace(c, ' ')
    return [x for x in t.split() if x[0].isdigit() and all(c.isdigit() or c == ',' for c in x)]


class Copia:
    nome = 'copia'

    def __init__(self, treino):
        self.inteiras = [(f, t, _pedacos(f)) for f, t in treino if f.split('(')[0] in FORMAS]

    def parecida(self, forma, mesma_forma=False):
        q = _pedacos(forma)
        cands = [x for x in self.inteiras if not mesma_forma or x[0].split('(')[0] == forma.split('(')[0]]
        if not cands:
            return None
        return max(cands, key=lambda x: sum(min(q[g], x[2][g]) for g in q) / math.sqrt(sum(q.values()) * sum(x[2].values())))

    def escrever(self, forma):
        x = self.parecida(forma)
        return x[1][:1].upper() + x[1][1:] if x else None


class Troca(Copia):
    nome = 'troca'

    def escrever(self, forma):
        x = self.parecida(forma, True)
        if x is None:
            return None
        novos, velhos = _numeros(forma, 'formal'), _numeros(x[0], 'formal')
        if len(novos) != len(velhos):
            return None
        texto, i = x[1], 0
        for v, n in zip(velhos, novos):
            j = texto.find(v, i)
            if j < 0:
                return None
            texto = texto[:j] + n + texto[j + len(v):]
            i = j + len(n)
        return texto[:1].upper() + texto[1:]


COMPARADORES = (Copia, Troca)


def contar(m, teste):
    """{forma: [acerto, erro calado, não sei]} (o teste vem em blocos de 12 por forma)."""
    r = {f: [0, 0, 0] for f in FORMAS}
    n = len(teste) // len(FORMAS)
    for k, (forma, certo) in enumerate(teste):
        a = m.escrever(forma)
        r[FORMAS[k // n]][0 if a == certo else (2 if a is None else 1)] += 1
    return {f: [x / sum(v) for x in v] for f, v in r.items()}


def medir(semente):
    inst = Instancia(semente)
    teste = inst.teste()
    return [contar(c(inst.treino), teste) for c in COMPARADORES]


def texto(v):
    return '/'.join(f'{100 * x:.1f}' for x in v)


if __name__ == '__main__':
    with Pool() as p:
        r = p.map(medir, range(24))
    print('acerto/erro calado/não sei, em %; 24 instâncias de desenvolvimento, 12 respostas por forma')
    print('forma', *(c.nome for c in COMPARADORES), sep=' | ')
    for f in FORMAS:
        print(f, *(texto([mean(x[k][f][j] for x in r) for j in range(3)]) for k in range(len(COMPARADORES))), sep=' | ')
