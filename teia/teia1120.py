"""v112 — a TEIA responde perguntas sobre o próprio QUANTUM.

Treinada com pares (pergunta, (tipo, comando)) e com o manual de comandos, a TEIA descobre de qual
comando a pergunta fala, ou que nenhum comando faz aquilo:
- se a pergunta traz o nome de um comando do manual (um só), é ele;
- se não, o leitor da v111, com o voto de cada palavra medido dentro da classe, decide pelas palavras
  e é conferido pelos pedaços de quatro letras; as descrições do manual entram como frases de treino.
A resposta é uma só para "como faço" e "o que faz": o que digitar e o que o comando faz, copiados do
manual. A TEIA nunca escreve um comando que não está no manual. Sem apoio claro, "não sei" (None).
Nenhuma palavra de comando escrita à mão.
"""
from collections import Counter

from teia1110 import Interprete, _baixo, palavras

MINIMO_CONHECIDO = 0.4
MINIMO_VOTO = 0.3
MARGEM_VOTO = 0.15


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
        votos = Counter()
        for p, _ in palavras(frase):
            donos = self.donos.get(_baixo(p), {})
            fracoes = {c: len(f) / self.frases_da_classe[c] for c, f in donos.items()}
            total = sum(fracoes.values())
            for comando, x in fracoes.items():
                votos[comando] += x * x / total
        topo = votos.most_common(2)
        segundo = topo[1][1] if len(topo) > 1 else 0
        if not topo or topo[0][1] < MINIMO_VOTO or topo[0][1] - segundo < MARGEM_VOTO:
            return None
        return topo[0][0]

    def interpretar(self, frase):
        """A classe da pergunta inteira (aqui não há argumento), ou None. Decidem as palavras; os
        pedaços de quatro letras só conferem (se discordam, não sei) e não decidem sozinhos."""
        if self.classificador.conhecido(frase) < MINIMO_CONHECIDO:
            return None
        a = self._pelas_palavras(frase)
        b = self._pelos_pedacos(frase) if a is not None else None
        return a if b is None or b == a else None


class Assistente:
    def __init__(self, pares, manual, nenhum, sem_comando):
        self.manual, self.nenhum, self.sem_comando = manual, nenhum, sem_comando
        # O manual também ensina: cada descrição é mais uma frase do seu comando.
        # Os parênteses do manual viram espaço: a leitura da v111 só tira pontuação da borda.
        descricoes = [(d.replace('(', ' ').replace(')', ' '), c) for c, (_, d) in sorted(manual.items())]
        self.comando = Leitor([(f, c) for f, (_, c) in pares] + descricoes)
        self.nomes = sorted(manual, key=len, reverse=True)

    def entender(self, pergunta):
        """O comando de que a pergunta fala, o valor `nenhum` (nenhum comando faz aquilo) ou None."""
        c = self._nomeado(pergunta)
        if c is None:
            c = self.comando.interpretar(pergunta)
        return c if c == self.nenhum or c in self.manual else None

    def _nomeado(self, pergunta):
        """O comando cujo nome do manual aparece inteiro na pergunta (um só), ou None."""
        ps = [_baixo(p) for p, _ in palavras(pergunta)]
        achados = []
        for nome in self.nomes:
            n = nome.split(' ')
            if any(ps[i:i + len(n)] == n for i in range(len(ps) - len(n) + 1)):
                if not any(nome in outro for outro in achados):
                    achados.append(nome)
        return achados[0] if len(achados) == 1 else None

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
