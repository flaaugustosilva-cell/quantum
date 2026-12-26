"""v128 — a TEIA separa o assunto do pedido das palavras soltas em volta dele.

Parte da v127 (`teia1270.py`) e muda três coisas:
- oração: o assunto fica na oração que tem mais palavras de moldura do comando; "Olha," e "por gentileza,"
  são orações sem moldura e ficam de fora. Só se não sobrar nada ali a TEIA procura na oração vizinha;
- pontas: a TEIA aprendeu, em textos anotados por pessoas, a classe de cada palavra (nome, verbo, advérbio...).
  Advérbios, pronomes, preposições e verbos que ficam na ponta do assunto saem ("logo vulcões ativos" vira
  "vulcões ativos"), e também os fins de frase que servem para tudo ("agora", "pra mim");
- a resposta da v121 passa pela mesma limpeza.
"""
from collections import Counter, defaultdict
import math

from teia1110 import CONVERSA, Interprete, palavras
from teia1210 import Cuidadoso
import teia1270
from teia1270 import marca, tipo

LIMITE = -2.5      # nota mínima do leitor novo; escolhida nas frases de desenvolvimento
VETO = -7.0        # abaixo desta nota, a resposta da v121 também é recusada
CERTA = 0.6        # parte dos usos em que a palavra precisa ter classe solta
SOLTAS = {'ADV', 'PRON', 'ADP', 'DET', 'INTJ', 'SCONJ', 'CCONJ', 'AUX', 'VERB'}
SOLTAS_FIM = {'ADV', 'PRON', 'ADP', 'DET', 'INTJ', 'SCONJ', 'CCONJ'}


def aprender_classes(anotadas):
    """`anotadas`: pares (palavra, classe). Guarda só as palavras quase sempre soltas."""
    conta = defaultdict(Counter)
    for p, c in anotadas:
        conta[p.lower()][c] += 1
    saida = {}
    for p, c in conta.items():
        soltas = {k: n for k, n in c.items() if k in SOLTAS}
        n = sum(soltas.values())
        if n >= 2 and n >= CERTA * sum(c.values()):
            saida[p] = min(soltas, key=lambda k: (-soltas[k], k))
    return saida


class Leitor(teia1270.Leitor):
    def __init__(self, pares, conversa, classes):
        self.classes_de_palavra = classes
        super().__init__(pares, conversa)

    def _sinais(self, frase):
        """Orações sem nenhuma palavra de pedido ("Olha,", "beleza?") não contam. A forma do que veio junto
        (endereço, arquivo ou código) também é pista do comando."""
        ps = palavras(frase)
        uteis = [o for o in self._oracoes(ps) if any(marca(p) in self.vocab or tipo(p) for p, _ in ps[o[0]:o[1]])]
        if uteis:
            ps = [p for i, j in uteis for p in ps[i:j]]
            frase = ' '.join(p for p, _ in ps)
        return sorted({*super()._sinais(frase), *(t for p, _ in ps if (t := tipo(p)))})

    def _oracoes(self, ps):
        """Trechos (i, j) entre pontuações."""
        saida, i = [], 0
        for k, (_, fim) in enumerate(ps):
            if fim or k == len(ps) - 1:
                saida.append((i, k + 1))
                i = k + 1
        return saida

    def _argumento(self, comando, ps):
        esperado = self.tipos[comando].most_common(1)[0][0]
        if esperado is not None:
            return super()._argumento(comando, ps)
        mold, antes = self.moldura[comando], self.antes[comando]

        def moldura(o):
            """Palavras próprias do comando valem mais que as gerais; a que anuncia o assunto ("sobre") vale em dobro."""
            ms = {marca(p) for p, _ in ps[o[0]:o[1]]}
            return (sum(mold[m] / (mold[m] + self.gerais[m]) for m in ms if mold[m])
                    + max((antes[m] / sum(antes.values()) for m in ms), default=0) * 2)
        ordem = sorted(self._oracoes(ps), key=lambda o: (-moldura(o), o))
        for i, j in ordem[:2]:
            while i < j:
                t = super()._argumento(comando, ps[i:j])
                if t is None:
                    break
                a, b = i + t[0], i + t[1]
                if b - a > 1 and a > i and self._classe(ps, a - 1) == 'ADP' and not antes[marca(ps[a - 1][0])]:
                    a += 1      # "pra gente redes neurais": a preposição não é a que anuncia o assunto
                while b + 1 < j and self._classe(ps, b) == 'ADP' and self._proprio(ps, b + 1) and not mold[marca(ps[b + 1][0])]:
                    b += 2      # "trilhas" + "na Chapada"
                a, b = self._aparar(ps, a, b)
                if any(self.nome(p) for p, _ in ps[a:b]) and not all(mold[marca(p)] for p, _ in ps[a:b]):
                    return a, b
                i += t[1]   # só havia palavra solta ali: procura no resto da oração
        return None

    def nome(self, palavra):
        """Palavra que pode ser assunto: não é de classe solta."""
        return palavra.lower() not in self.classes_de_palavra

    def _proprio(self, ps, i):
        """Maiúscula no meio da frase é nome próprio."""
        return i > 0 and ps[i][0] != ps[i][0].lower()

    def _classe(self, ps, i):
        return None if self._proprio(ps, i) else self.classes_de_palavra.get(ps[i][0].lower())

    def _solta(self, ps, i, classes):
        return self._classe(ps, i) in classes

    def _aparar(self, ps, i, j):
        antes = None
        for k in range(i + 1, j):   # "quando puder", "se der": daí em diante só há palavras soltas
            if self._classe(ps, k) in ('SCONJ', 'ADV') and all(self._solta(ps, x, SOLTAS) for x in range(k, j)):
                j = k
                break
        while j - i > 1:
            for n in (3, 2, 1):
                if j - i > n and ' '.join(p.lower() for p, _ in ps[j - n:j]) in self.caudas:
                    j -= n
                    antes = None
                    break
            else:
                if self._solta(ps, j - 1, SOLTAS_FIM):
                    j -= 1
                    continue
                break
        while j - i > 1:
            p = ps[i][0].lower()
            # "Quero ver Fulana": o infinitivo só sai depois de outro verbo que já saiu.
            if self._solta(ps, i, SOLTAS) and not (p.endswith('r') and self.classes_de_palavra[p] == 'VERB' and antes != 'VERB'):
                antes = self.classes_de_palavra[p]
                i += 1
            else:
                break
        return i, j


class Dupla:
    """A v121 responde primeiro; quando ela não sabe, o leitor novo tenta. Ele também limpa e pode recusar."""

    def __init__(self, pares, conversa, fundo, classes):
        self.primeiro = Cuidadoso(pares, fundo)
        self.segundo = Leitor(pares, conversa, classes)

    def interpretar(self, frase):
        r, s = self.primeiro.interpretar(frase), self.segundo
        comando, arg, nota = s.ler(frase)
        if r is None or r == CONVERSA:
            return f'{comando} {arg}'.strip() if nota > LIMITE else None
        if nota <= VETO:
            return None
        nome, dito = Interprete._separar(r, s.nomes)
        if not dito or tipo(dito):
            return r
        if nome == comando and arg:
            return f'{comando} {arg}'
        ps = palavras(dito)
        i, j = s._aparar(ps, 0, len(ps))
        return f"{nome} {' '.join(p for p, _ in ps[i:j])}"
