"""v118 — a TEIA aprende usando: corrige na hora, consolida depois e não esquece o que já sabia.

- `usar(frase)`: responde e lembra o que respondeu.
- `corrigir(frase, certa)`: na hora, os pesos dos traços da frase andam um passo pequeno na direção da
  intenção certa e para longe da que venceu. Serve também para uma intenção que ainda não existia.
- `consolidar()`: de vez em quando, treina de novo com o que já sabia, com as correções e com as
  respostas de que tinha certeza e que ninguém corrigiu. Sem essas últimas, ela estudaria só os casos
  difíceis e pioraria nos comuns. Um em cada SEPARAR usos nunca é estudado: com a parte reservada do
  treino original, forma a conferência. O modelo novo só entra se não acertar menos nela.

A estrutura é a da v116. Tudo fica só na memória do objeto: guardar em disco é decisão de quem usa.
"""
import math

from teia1160 import RECEITA as RECEITA_V116, Modelo, tracos

RECEITA = dict(RECEITA_V116, inicio=5)
TAXA = 0.3
FOLGA = 1.0
CERTEZA = 0.5
SEPARAR = 10


class Aprendiz:
    def __init__(self, treino, receita=RECEITA):
        """treino: [(frase, intenção)]. Uma em cada SEPARAR fica fora do treino, para a conferência."""
        self.receita = receita
        self.base = [p for k, p in enumerate(treino) if k % SEPARAR]
        self.reserva = [p for k, p in enumerate(treino) if not k % SEPARAR]
        self.usos = []  # [frase, intenção, certeza, corrigida]
        self.ultimo = {}  # frase -> posição do último uso
        self.modelo = Modelo(self.base, receita)

    def usar(self, frase):
        """A intenção, ou None quando a frase não tem nada conhecido."""
        intencao, certeza = self.modelo.decidir(frase)
        self.ultimo[frase] = len(self.usos)
        self.usos.append([frase, intencao, certeza, False])
        return intencao

    def corrigir(self, frase, certa):
        """Aprende na hora com a correção de um uso. Devolve True se os pesos mudaram."""
        if frase not in self.ultimo:
            self.usar(frase)
        k = self.ultimo[frase]
        self.usos[k][1], self.usos[k][3] = certa, True
        x = tracos(frase, self.receita)
        if not x or not k % SEPARAR:
            return False  # sem traços, ou separada para a conferência
        escala = 1 / math.sqrt(len(x))
        notas = self.modelo._notas(x, self.modelo.pesos)
        nota = notas.pop(certa, 0.0)
        rival = max(notas, key=lambda c: (notas[c], c), default=None)
        if (nota - notas.get(rival, 0.0)) * escala >= FOLGA:
            return False
        for classe, d in ((certa, TAXA * escala), (rival, -TAXA * escala)):
            if classe is not None:
                for g in x:
                    p = self.modelo.pesos.setdefault(g, {})
                    p[classe] = p.get(classe, 0.0) + d
        return True

    def _confiaveis(self, conferir):
        """Usos com resposta em que dá para confiar: corrigidos, ou certos o bastante e não corrigidos."""
        return [(f, y) for k, (f, y, certeza, corrigida) in enumerate(self.usos)
                if (not k % SEPARAR) == conferir and y is not None and (corrigida or certeza > CERTEZA)]

    def consolidar(self):
        """Treina de novo com tudo e troca só se não piorar na conferência. Devolve True se trocou."""
        novo = Modelo(self.base + self._confiaveis(False), self.receita)
        prova = self.reserva + self._confiaveis(True)
        antes, depois = (sum(m.decidir(f)[0] == y for f, y in prova) for m in (self.modelo, novo))
        if depois < antes:
            return False
        self.modelo = novo
        return True
