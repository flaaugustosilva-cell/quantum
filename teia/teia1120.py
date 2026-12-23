"""v112 — a TEIA responde perguntas sobre o próprio QUANTUM.

Treinada com pares (pergunta, (tipo, comando)) e com o manual de comandos, a TEIA descobre de qual
comando a pergunta fala, ou que nenhum comando faz aquilo:
o leitor da v111, com o voto de cada palavra medido dentro da classe, decide pelas palavras (uma
palavra sozinha só decide se for forte) e é conferido pelos pedaços de quatro letras, que só decidem
sozinhos com folga grande. Os nomes dos comandos são aprendidos como palavras do treino; as
descrições do manual entram como frases de treino.
A resposta é uma só para "como faço" e "o que faz": o que digitar e o que o comando faz, copiados do
manual. A TEIA nunca escreve um comando que não está no manual. Sem apoio claro, "não sei" (None).
Nenhuma palavra de comando escrita à mão.
"""
from collections import Counter

from teia1060 import _pedacos
from teia1110 import Interprete, _baixo, palavras

MINIMO_CONHECIDO = 0.4
MINIMO_VOTO = 0.3
MARGEM_VOTO = 0.15
VOTO_SOZINHO = 0.4
FOLGA_PEDACOS = 3


class Leitor(Interprete):
    """O leitor da v111 com o voto de cada palavra medido dentro da classe: a fração das frases do
    comando (ou do tipo) que têm a palavra, e não o número de frases. Assim uma classe com muitas
    frases no treino não ganha só por ser grande."""

    def __init__(self, pares):
        super().__init__(pares)
        self.frases_da_classe = Counter()
        vistos = set()
        for frase, alvo in pares:
            if (frase.lower(), alvo) not in vistos:
                vistos.add((frase.lower(), alvo))
                self.frases_da_classe[alvo] += 1

    def _pelas_palavras(self, frase):
        votos, apoios = Counter(), Counter()
        for p, _ in palavras(frase):
            donos = self.donos.get(_baixo(p), {})
            fracoes = {c: len(f) / self.frases_da_classe[c] for c, f in donos.items()}
            total = sum(fracoes.values())
            for comando, x in fracoes.items():
                votos[comando] += x * x / total
                apoios[comando] += x * x / total >= MINIMO_VOTO / 2
        topo = votos.most_common(2)
        segundo = topo[1][1] if len(topo) > 1 else 0
        if not topo or topo[0][1] < MINIMO_VOTO or topo[0][1] - segundo < MARGEM_VOTO:
            return None
        # Uma palavra sozinha só decide se for forte ("pedir" de "pedir melhorias" não basta).
        if apoios[topo[0][0]] < 2 and topo[0][1] < VOTO_SOZINHO:
            return None
        return topo[0][0]

    def _pedacos_fortes(self, frase):
        """Os pedaços de quatro letras decidem sozinhos só com folga grande (FOLGA_PEDACOS)."""
        cont = self.classificador.contagem
        proprios = Counter()
        for g in _pedacos(frase):
            donos = [r for r in self.classificador.classes if cont[r][g]]
            if len(donos) == 1:
                proprios[donos[0]] += 1
        topo = proprios.most_common(2)
        segundo = topo[1][1] if len(topo) > 1 else 0
        return topo[0][0] if topo and topo[0][1] - segundo >= FOLGA_PEDACOS else None

    def interpretar(self, frase):
        """A classe da pergunta inteira (aqui não há argumento), ou None. Decidem as palavras; os
        pedaços de quatro letras só conferem (se discordam, não sei) e não decidem sozinhos."""
        if self.classificador.conhecido(frase) < MINIMO_CONHECIDO:
            return None
        a = self._pelas_palavras(frase)
        if a is None:
            return self._pedacos_fortes(frase)
        b = self._pelos_pedacos(frase)
        return a if b is None or b == a else None


class Assistente:
    def __init__(self, pares, manual, nenhum, sem_comando):
        self.manual, self.nenhum, self.sem_comando = manual, nenhum, sem_comando
        # O manual também ensina: cada descrição é mais uma frase do seu comando.
        # Os parênteses do manual viram espaço: a leitura da v111 só tira pontuação da borda.
        descricoes = [(d.replace('(', ' ').replace(')', ' '), c) for c, (_, d) in sorted(manual.items())]
        self.comando = Leitor([(f, c) for f, (_, c) in pares] + descricoes)

    def entender(self, pergunta):
        """O comando de que a pergunta fala, o valor `nenhum` (nenhum comando faz aquilo) ou None."""
        c = self.comando.interpretar(pergunta)
        return c if c == self.nenhum or c in self.manual else None

    def responder(self, pergunta):
        """Uma resposta só, que serve para "como faço" e para "o que faz": o que digitar e o que o
        comando faz, copiados do manual; ou que não há comando; ou None ("não sei")."""
        c = self.entender(pergunta)
        if c is None:
            return None
        if c == self.nenhum:
            return self.sem_comando
        sintaxe, descricao = self.manual[c]
        return f'Digite: {sintaxe}. {descricao}'

    def bytes_modelo(self):
        return self.comando.bytes_modelo()
