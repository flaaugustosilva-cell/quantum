"""Comparadores com abstenção e contagem de respostas da v102. Resposta: True, False ou None (não sei)."""
from pathlib import Path
import sys

AQUI = Path(__file__).resolve().parent
sys.path[1:1] = [str(AQUI.parent), str(AQUI.parent / 'auditoria101')]
from comparadores import Caracteres
from teia1010 import Aprendiz


class V101:
    nome = 'v101'

    def __init__(self, treino):
        self.m = Aprendiz(treino)
        self.preparar(treino)

    def preparar(self, treino):
        pass

    def responder(self, x):
        return self.m.aceita(x) if self.m.estrutura else None


class Exigente(V101):
    """Só responde se a nota interna da v101 for quase perfeita."""
    nome = 'nota_minima_95'

    def responder(self, x):
        return self.m.aceita(x) if self.m.nota >= .95 else None


class Faixa(V101):
    """Não responde a texto mais curto ou mais longo que os do treino."""
    nome = 'faixa_de_tamanho'

    def preparar(self, treino):
        self.menor, self.maior = min(map(len, treino)), max(map(len, treino))

    def responder(self, x):
        return super().responder(x) if self.menor <= len(x) <= self.maior else None


class Concordam(V101):
    """Só responde quando a v101 e os n-gramas de caracteres concordam."""
    nome = 'concordancia_com_ngrama'

    def preparar(self, treino):
        self.n = Caracteres(treino)

    def responder(self, x):
        r = super().responder(x)
        return r if r is not None and r == self.n.aceita(x) else None


SIMPLES = (Exigente, Faixa, Concordam)


def contar(modelo, pos, neg):
    """Frações [acerto, erro silencioso, não sei] sobre todos os textos."""
    r = [(modelo.responder(x), True) for x in pos] + [(modelo.responder(x), False) for x in neg]
    n = len(r)
    certo = sum(a is v for a, v in r) / n
    vazio = sum(a is None for a, _ in r) / n
    return [certo, 1 - certo - vazio, vazio]
