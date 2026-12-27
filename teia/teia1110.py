"""v111 — a TEIA lê um pedido em português e diz qual comando do QUANTUM ele pede.

Treinada só com pares (frase, comando) — por exemplo ("Busca artigos sobre grafeno.",
"artigos grafeno") —, a TEIA aprende sozinha:
- o comando: cada palavra conhecida reparte um voto entre os comandos em que apareceu, pelo número
  de frases diferentes do treino (palavra de um comando só vale mais); a decisão é conferida pelos
  pedaços próprios de quatro letras do classificador da v106, e se os dois discordam a resposta é
  "não sei". Os dois aprendem com o argumento trocado por '#', para que um tema do treino não vire
  pista de comando;
- onde fica o argumento: a palavra que vem logo antes dele em cada comando ("sobre", "link",
  "arquivo"...), as palavras da moldura de cada comando e a forma dos argumentos (só letras, ou
  letras e algarismos);
- quando não responder: se o comando não tem apoio próprio claro, se o argumento não aparece num
  lugar aprendido ou se a releitura sem o argumento muda de ideia, a resposta é "não sei" (None).
Uma frase de conversa (sem comando) tem a sua própria classe, aprendida de exemplos, e a resposta
é o texto 'conversa'. Operadores embutidos: separar palavras por espaço, tirar pontuação da
borda, igualdade de palavras e contagem. Nenhuma palavra de comando foi escrita à mão.
A TEIA só sugere; quem executa é sempre o QUANTUM, com o portão de autorização dele.
"""
from collections import Counter, defaultdict

from teia1060 import Classificador, _pedacos

CONVERSA = 'conversa'
BORDA = '.,;:!?'
MINIMO_PROPRIOS = 2
MARGEM = 2
MARGEM_PALAVRAS = 0.5
MINIMO_CONHECIDO = 0.6


def palavras(frase):
    """Palavras da frase: (texto sem pontuação de borda, se a palavra termina uma oração)."""
    saida = []
    for bruto in frase.split():
        limpo = bruto.strip(BORDA)
        if limpo:
            saida.append((limpo, bruto[-1] in BORDA))
    return saida


def forma(palavra):
    """As classes presentes na palavra: 'a' letra, '9' algarismo (os outros sinais não contam)."""
    return ''.join(sorted({'a' if c.isalpha() else '9' for c in palavra if c.isalpha() or c in '0123456789'}))


def _baixo(p):
    return p.lower()


class Interprete:
    """Mapa aprendido de pedidos em português para comandos do QUANTUM."""

    def __init__(self, pares):
        self.classificador = Classificador()
        self.moldura = defaultdict(set)      # palavras fora do argumento, por comando
        self.antes = defaultdict(set)        # palavra logo antes do argumento, por comando
        self.formas = defaultdict(set)       # formas das palavras do argumento, por comando
        self.tamanho = Counter()             # maior argumento visto (em palavras), por comando
        self.com_argumento = set()
        self.donos = defaultdict(lambda: defaultdict(set))  # palavra -> comando -> frases (sem argumento)
        nomes = self._nomes(pares)
        for frase, alvo in pares:
            comando, arg = self._separar(alvo, nomes)
            ps = palavras(frase)
            inicio = self._achar(ps, arg) if arg else None
            if arg and inicio is None:
                continue  # argumento que não aparece inteiro na frase: par ignorado
            n = len(palavras(arg)) if arg else 0
            mascarada = frase
            if arg:
                self.com_argumento.add(comando)
                self.tamanho[comando] = max(self.tamanho[comando], n)
                if inicio > 0:
                    self.antes[comando].add(_baixo(ps[inicio - 1][0]))
                self.formas[comando].update(forma(p) for p, _ in ps[inicio:inicio + n])
                mascarada = frase.replace(arg, '#', 1)
            self.moldura[comando].update(_baixo(p) for k, (p, _) in enumerate(ps)
                                         if not (arg and inicio <= k < inicio + n))
            self.classificador.aprender(mascarada, comando)
            for p, _ in palavras(mascarada):
                self.donos[_baixo(p)][comando].add(mascarada.lower())

    @staticmethod
    def _nomes(pares):
        """Nomes de comando: o começo de alvo seguido pelo maior número de continuações diferentes
        (ex.: 'criar nota' em 'criar nota compras' e 'criar nota viagem'); empate fica com o mais longo."""
        alvos = sorted({a for _, a in pares})
        nomes = set()
        for a in alvos:
            p = a.split(' ')
            melhor, quantos = a, 1
            for k in range(1, len(p)):
                inicio = ' '.join(p[:k])
                n = sum(1 for b in alvos if b.startswith(inicio + ' '))
                if n > 1 and n >= quantos:
                    melhor, quantos = inicio, n
            nomes.add(melhor)
        return nomes

    @staticmethod
    def _separar(alvo, nomes):
        if alvo in nomes:
            return alvo, ''
        melhor = max((n for n in nomes if alvo.startswith(n + ' ')), key=len, default=None)
        if melhor is None:
            return alvo, ''
        return melhor, alvo[len(melhor) + 1:]

    @staticmethod
    def _achar(ps, arg):
        alvo = [p for p, _ in palavras(arg)]
        for i in range(len(ps) - len(alvo) + 1):
            if [p for p, _ in ps[i:i + len(alvo)]] == alvo:
                return i
        return None

    def _pelas_palavras(self, frase):
        """Cada palavra conhecida reparte um voto entre os comandos em que apareceu, na proporção
        das frases diferentes do treino; vence quem somar mais, com folga de MARGEM_PALAVRAS."""
        votos = Counter()
        for p, _ in palavras(frase):
            donos = self.donos.get(_baixo(p), {})
            total = sum(len(f) for f in donos.values())
            for comando, frases in donos.items():
                votos[comando] += len(frases) ** 2 / total
        topo = votos.most_common(2)
        segundo = topo[1][1] if len(topo) > 1 else 0
        if not topo or topo[0][1] - segundo < MARGEM_PALAVRAS:
            return None
        return topo[0][0]

    def _pelos_pedacos(self, frase):
        cont = self.classificador.contagem
        classes = list(self.classificador.classes)
        proprios = Counter()
        for g in _pedacos(frase):
            donos = [r for r in classes if cont[r][g]]
            if len(donos) == 1:
                proprios[donos[0]] += 1
        topo = proprios.most_common(2)
        segundo = topo[1][1] if len(topo) > 1 else 0
        if not topo or topo[0][1] < MINIMO_PROPRIOS or topo[0][1] - segundo < MARGEM:
            return None
        return topo[0][0]

    def _decidir(self, frase):
        """Decide pelas palavras e confere pelos pedaços: se os dois decidem e discordam, não sei."""
        a, b = self._pelas_palavras(frase), self._pelos_pedacos(frase)
        if a is not None and b is not None and a != b:
            return None
        return a if a is not None else b

    def _argumento(self, comando, ps):
        """O trecho logo depois de uma palavra aprendida, feito de palavras com forma aprendida."""
        achados = []
        for i in range(1, len(ps)):
            if _baixo(ps[i - 1][0]) not in self.antes[comando]:
                continue
            j = i
            while (j < len(ps) and forma(ps[j][0]) in self.formas[comando]
                   and _baixo(ps[j][0]) not in self.moldura[comando]):
                j += 1
                if ps[j - 1][1]:
                    break
            if j > i:
                achados.append((i, j))
        if len(achados) != 1:
            return None
        i, j = achados[0]
        if j - i > self.tamanho[comando]:
            return None
        return i, j

    def interpretar(self, frase):
        """O comando pedido ('artigos grafeno', 'status' ou 'conversa'), ou None ("não sei").

        Cada leitura possível é conferida: a frase inteira (comando sem argumento) e, para cada
        comando com argumento, a frase com o trecho do argumento trocado por '#'. Só vale a
        leitura em que o classificador confirma o próprio comando; se sobrar mais de uma
        resposta diferente, ou nenhuma, a resposta é "não sei"."""
        ps = palavras(frase)
        respostas = set()
        inteira = self._decidir(frase)
        if (inteira is not None and inteira not in self.com_argumento
                and self.classificador.conhecido(frase) >= MINIMO_CONHECIDO):
            respostas.add(inteira)
        for comando in sorted(self.com_argumento):
            trecho = self._argumento(comando, ps)
            if trecho is None:
                continue
            i, j = trecho
            arg = ' '.join(p for p, _ in ps[i:j])
            if self._decidir(frase.replace(arg, '#', 1)) == comando:
                respostas.add(f'{comando} {arg}')
        return respostas.pop() if len(respostas) == 1 else None

    def bytes_modelo(self):
        c = self.classificador
        texto = sum(len(g) + 4 for cont in c.contagem.values() for g in cont)
        palavras_ = sum(len(p) + 2 * len(d) for p, d in self.donos.items())
        return texto + palavras_ + sum(len(p) for s in (*self.moldura.values(), *self.antes.values()) for p in s)
