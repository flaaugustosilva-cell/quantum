"""v107 — responder em português a partir da relação, sem prever palavra por palavra.

A resposta chega como uma árvore formal (a relação usada, os valores, a premissa ou o dado que
falta) e sai como frase em português. A TEIA aprende, de um banco de respostas alinhadas e das suas
partes, moldes de escrita com lacunas, do mesmo jeito que a v105 aprende moldes de tradução, só
que no sentido contrário: da forma para o português. Uma resposta nova é escrita encaixando moldes
uns dentro dos outros. Nenhuma palavra é escolhida por probabilidade; se falta um molde, a resposta
é "não sei" (None).

Operadores embutidos: os da v105 (igualdade de trechos e substituição em lacunas), copiar números
como estão e pôr maiúscula na primeira letra.
"""
from teia1050 import Tradutor

DIGITOS = '0123456789'


def _e_numero(t):
    return bool(t) and t[0] in DIGITOS and all(c in DIGITOS + ',' for c in t)


def _posicoes(texto, trecho):
    i = texto.find(trecho)
    while i >= 0:
        yield i
        i = texto.find(trecho, i + 1)


class Escritor(Tradutor):
    """Tradutor da forma para o português que copia números novos."""

    def __init__(self, pares):
        super().__init__(pares)
        self._feitos = {}
        self.moldes += [m for m in self._generalizar() if m not in self.moldes]
        # Um número é inteiro: lacuna colada a algarismo ou vírgula partiria um número ao meio.
        self.moldes = [m for m in self.moldes if not any(
            c in DIGITOS + ',' for k in ('#1', '#2') for i in _posicoes(m[0], k)
            for c in m[0][max(0, i - 1):i] + m[0][i + 2:i + 3])]

    def _generalizar(self):
        """Um item do léxico fixo dentro de um molde de uma lacuna vira a segunda lacuna.

        Ex.: "com(v;#1)" ↔ "com a velocidade constante, #1" vira "com(#1;#2)" ↔
        "com #1 constante, #2". Só vale para itens inteiros do léxico (separados por ( ; ) na
        forma e por espaço no português), num molde já apoiado por recheios diferentes."""
        lexico = [(o, a) for o, a in self.dicionario.items() if '(' not in o and not _e_numero(o)]
        novos = []
        for mo, ma in self.moldes:
            if '#2' in mo:
                continue
            for o, a in lexico:
                io = [i for i in _posicoes(mo, o) if mo[i - 1:i] in ('(', ';') and mo[i + len(o):i + len(o) + 1] in (';', ')')]
                ja = [j for j in _posicoes(ma, a) if not ma[j - 1:j].isalnum() and not ma[j + len(a):j + len(a) + 1].isalnum()]
                if len(io) != 1 or len(ja) != 1:
                    continue
                novo_o = mo[:io[0]] + '#X' + mo[io[0] + len(o):]
                novo_a = ma[:ja[0]] + '#X' + ma[ja[0] + len(a):]
                if novo_o.find('#X') < novo_o.find('#1'):
                    novo_o = novo_o.replace('#1', '#B').replace('#X', '#1').replace('#B', '#2')
                    novo_a = novo_a.replace('#1', '#B').replace('#X', '#1').replace('#B', '#2')
                else:
                    novo_o, novo_a = novo_o.replace('#X', '#2'), novo_a.replace('#X', '#2')
                if (novo_o, novo_a) not in novos:
                    novos.append((novo_o, novo_a))
        return novos

    def traduzir(self, texto, profundidade=0):
        if _e_numero(texto):
            return texto
        # Lembra o que já tentou: a mesma parte aparece em muitas divisões possíveis.
        if texto not in self._feitos:
            self._feitos[texto] = None
            self._feitos[texto] = super().traduzir(texto, profundidade)
        return self._feitos[texto]


class Aprendiz:
    """`Aprendiz(pares)` com pares (forma, português); `escrever(forma)` devolve a frase ou None."""

    def __init__(self, pares):
        if not pares:
            raise ValueError('são necessários pares de treino')
        self.escritor = Escritor(list(pares))

    def escrever(self, forma):
        self.escritor._feitos = {}
        texto = self.escritor.traduzir(forma)
        return texto[:1].upper() + texto[1:] if texto else None

    def bytes_modelo(self):
        return sum(len((o + a).encode()) + 2 for o, a in self.escritor.moldes) + sum(
            len((o + a).encode()) + 2 for o, a in self.escritor.dicionario.items())
