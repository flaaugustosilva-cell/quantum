"""v121 — a TEIA só sugere um comando quando a frase fala mesmo dele, e não numa conversa comum.

O leitor da v114 aprendeu com 200 pedidos ao QUANTUM; em conversa de verdade ele se agarra a palavras
soltas ("agora" virava `status`). Aqui cada sugestão da v114 recebe uma nota, comparando a frase com o
português comum, aprendido em textos públicos:
- palavra que a TEIA já viu nesse comando soma, mais quanto mais rara for no português comum
  ("firewall" prova muito; "agora" prova quase nada);
- palavra que esse comando nunca usou ("foto") desconta, mais quanto mais rara for.
Nota abaixo do limite vira "não sei". Este módulo só recusa: nunca troca o comando que a v114 leu.
"""
from collections import Counter, defaultdict
import math
import unicodedata

from teia1110 import CONVERSA, _baixo, palavras
from teia1140 import Leitor

RAIZ = 5        # letras que bastam para reconhecer a mesma palavra ("propõe" e "propõem")
BANAL = 4.0     # raridade (em dobros) que não pesa contra
ESTRANHA = 0.3  # peso das palavras que o comando nunca usou
LIMITE = 19.0   # nota mínima para sugerir; escolhida nas frases de desenvolvimento


def raiz(palavra):
    p = unicodedata.normalize('NFD', _baixo(palavra))
    return ''.join(c for c in p if not unicodedata.combining(c))[:RAIZ]


class Fundo:
    """Quanto cada palavra é rara no português comum."""

    def __init__(self, conta, total):
        self.conta, self.total = conta, total

    @classmethod
    def ler(cls, frases, minimo=1):
        """`minimo`: palavras vistas menos vezes que isso não são guardadas (tabela menor)."""
        conta = Counter(raiz(p) for f in frases for p, _ in palavras(f))
        return cls({r: n for r, n in conta.items() if n >= minimo}, sum(conta.values()))

    def raridade(self, r):
        """Em dobros: 10 quer dizer uma vez em cada mil palavras."""
        return -math.log2((self.conta.get(r, 0) + 0.5) / (self.total + 1))


class Cuidadoso:
    def __init__(self, pares, fundo, limite=LIMITE):
        self.leitor, self.fundo, self.limite = Leitor(pares), fundo, limite
        self.nomes = self.leitor._nomes(pares)
        self.gerais = {raiz(p) for p in self.leitor.gerais}
        self.frases, self.usos = Counter(), defaultdict(Counter)
        for frase, alvo in pares:
            comando, arg = self.leitor._separar(alvo, self.nomes)
            self.frases[comando] += 1
            self.usos[comando].update(self._fora(frase, arg))

    def _fora(self, frase, arg):
        """As raízes das palavras que não fazem parte do argumento."""
        ps = palavras(frase)
        i = self.leitor._achar(ps, arg) if arg else None
        n = len(palavras(arg)) if i is not None else 0
        return {raiz(p) for k, (p, _) in enumerate(ps) if not (i is not None and i <= k < i + n)}

    def nota(self, frase, comando, arg):
        usos, n, soma = self.usos[comando], self.frases[comando], 0.0
        for r in sorted(self._fora(frase, arg)):
            raro = self.fundo.raridade(r)
            if usos[r]:
                soma += max(0.0, raro + math.log2(usos[r] / n))
            elif r not in self.gerais:
                soma -= ESTRANHA * max(0.0, raro - BANAL)
        return soma

    def interpretar(self, frase):
        """O comando pedido, 'conversa', ou None ("não sei")."""
        r = self.leitor.interpretar(frase)
        if r is None or r == CONVERSA:
            return r
        return r if self.nota(frase, *self.leitor._separar(r, self.nomes)) >= self.limite else None
