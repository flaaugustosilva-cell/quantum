"""v115 — a TEIA entende mais pedidos: menos "não sei", com os mesmos cuidados contra erro.

A partir do leitor da v114, a TEIA aprende mais quatro coisas dos mesmos pares (frase, comando):
- palavras NEUTRAS: quando duas frases do treino pedem o mesmo e uma é a outra com um trecho a mais
  ("Mostra a versão." e "Mostra a versão de novo."), esse trecho não muda o pedido. Ele sai da frase,
  menos quando vem depois de uma palavra que liga partes de um argumento ("notícias de hoje");
- a FORMA do argumento: se o argumento de um comando sempre tem sinais que nunca aparecem fora dele
  (um link, um CVE, um nome de arquivo), ele é achado pela forma, em qualquer lugar da frase;
- a MARCA do comando: uma palavra que está em todas as frases de um comando e em nenhuma outra
  ("Wikipédia"). Se a frase tem a marca de um comando, nenhum outro é sugerido; e um comando que tem
  marca não é sugerido sem ela. Também não vale um comando sem palavra só dele quando a frase traz
  palavra só de outro;
- o argumento NOVO: sem palavra aprendida antes dele, vale o único trecho de palavras nunca vistas
  fora de argumento, se ele terminar a oração e vier depois de uma palavra comum a vários comandos.
Também corrige um defeito da v114, que via dois argumentos em "Abre a Wikipédia sobre grafeno"
("grafeno" e "sobre grafeno") e desistia. Nenhuma palavra em português foi escrita à mão no código.
"""
from collections import defaultdict

from teia1110 import CONVERSA, _baixo, forma, palavras
from teia1140 import MINIMO_CONHECIDO, Leitor as LeitorV114

MINIMO_MARCA = 3  # frases diferentes de um comando para uma palavra virar marca dele
COMUM = 3  # comandos diferentes em que a palavra antes de um argumento novo precisa ter aparecido


def sinais(palavra):
    """Os sinais da palavra: 'a' para letra, '9' para algarismo e cada outro caractere como é."""
    return frozenset('a' if c.isalpha() else '9' if c in '0123456789' else c for c in palavra)


def acrescimo(menor, maior):
    """O trecho contínuo que `maior` tem a mais que `menor` (tuplas de palavras), ou None."""
    n = len(maior) - len(menor)
    if n <= 0:
        return None
    k = 0
    while k < len(menor) and menor[k] == maior[k]:
        k += 1
    return maior[k:k + n] if menor[k:] == maior[k + n:] else None


class Leitor(LeitorV114):
    def __init__(self, pares):
        super().__init__(pares)
        self.neutras = self._aprender_neutras(pares)
        self.ligacoes, fora, nucleo = set(), set(), {}
        nomes = self._nomes(pares)
        for frase, alvo in pares:
            comando, arg = self._separar(alvo, nomes)
            ps = palavras(frase)
            i = self._achar(ps, arg) if arg else None
            if arg and i is None:
                continue
            n = len(palavras(arg)) if arg else 0
            for k, (p, _) in enumerate(ps):
                if not (arg and i <= k < i + n):
                    fora.add(sinais(p))
                elif i < k < i + n - 1 and _baixo(p) in self.gerais:
                    self.ligacoes.add(_baixo(p))
            if arg:
                s = sinais(ps[i][0]) if n == 1 else frozenset()
                nucleo[comando] = nucleo.get(comando, s) & s
        self.nucleo = {c: s for c, s in nucleo.items() if s - {'a'} and not any(s <= f for f in fora)}
        frases = defaultdict(set)
        for donos in self.donos.values():
            for comando, fs in donos.items():
                frases[comando] |= fs
        self.marcas = {}
        for p, donos in self.donos.items():
            if len(donos) == 1:
                (comando, fs), = donos.items()
                if len(fs) >= MINIMO_MARCA and fs == frases[comando] and p != '#':
                    self.marcas[p] = comando

    @staticmethod
    def _aprender_neutras(pares):
        """{trecho neutro: se ele já apareceu fora do começo da frase}."""
        por_alvo = defaultdict(set)
        for frase, alvo in pares:
            por_alvo[alvo].add(tuple(_baixo(p) for p, _ in palavras(frase)))
        neutras = {}
        for alvo, frases in por_alvo.items():
            for a in frases:
                for b in frases:
                    t = acrescimo(a, b)
                    if t and alvo != CONVERSA:
                        neutras[t] = neutras.get(t, False) or b[:len(t)] != t
        return neutras

    def _sem_neutras(self, ps):
        """A frase sem os trechos neutros; o fim de oração passa para a palavra anterior."""
        maior = max(map(len, self.neutras), default=0)
        saida, k = [], 0
        while k < len(ps):
            for n in range(min(maior, len(ps) - k), 0, -1):
                t = tuple(_baixo(p) for p, _ in ps[k:k + n])
                if t in self.neutras and (self.neutras[t] or not saida) and not (
                        saida and not saida[-1][1] and _baixo(saida[-1][0]) in self.ligacoes):
                    if saida and ps[k + n - 1][1]:
                        saida[-1] = (saida[-1][0], True)
                    k += n
                    break
            else:
                saida.append(ps[k])
                k += 1
        return saida

    def _trecho(self, comando, ps, j):
        """O trecho com forma aprendida a partir de j, sem palavra geral nas pontas."""
        inicio = fim = j
        while (j < len(ps) and forma(ps[j][0]) in self.formas[comando]
               and (_baixo(ps[j][0]) not in self.moldura[comando] or _baixo(ps[j][0]) in self.gerais)):
            j += 1
            if _baixo(ps[j - 1][0]) not in self.gerais:
                fim = j
            if ps[j - 1][1]:
                break
        return (inicio, fim) if fim > inicio else None

    def _argumento(self, comando, ps):
        if comando in self.nucleo:
            achados = {(k, k + 1) for k, (p, _) in enumerate(ps) if self.nucleo[comando] <= sinais(p)}
        else:
            achados = set()
            for i in range(1, len(ps)):
                if _baixo(ps[i - 1][0]) in self.antes[comando]:
                    j = i
                    while j < len(ps) and _baixo(ps[j][0]) in self.gerais:
                        j += 1
                    achados.add(self._trecho(comando, ps, j))
            achados.discard(None)
            if not achados:
                achados = self._novo(comando, ps)
        if len(achados) != 1:
            return None
        i, j = achados.pop()
        return (i, j) if j - i <= self.tamanho[comando] else None

    def _novo(self, comando, ps):
        achados, k = set(), 1
        while k < len(ps):
            t = self._trecho(comando, ps, k) if _baixo(ps[k][0]) not in self.donos else None
            if t:
                achados.add(t)
            k = t[1] if t else k + 1
        return {(i, j) for i, j in achados if (j == len(ps) or ps[j - 1][1])
                and len(self.donos.get(_baixo(ps[i - 1][0]), ())) >= COMUM} if len(achados) == 1 else set()

    def interpretar(self, frase):
        """O comando pedido ('artigos grafeno', 'status' ou 'conversa'), ou None ("não sei")."""
        try:
            return self._ler(self._sem_neutras(palavras(frase)))
        except ValueError:  # "1,2,3": a leitura de números da v106 não aceita, então não sei
            return None

    def _sem_rival(self, comando, fora, marcado):
        """A marca não contradiz o comando, e nenhuma palavra só de outro comando fica sem resposta:
        se houver uma, o comando também precisa de uma palavra só dele."""
        if marcado != (comando if comando in self.marcas.values() else None):
            return False
        donos = {next(iter(d)) for d in (self.donos.get(_baixo(p), ()) for p, _ in fora) if len(d) == 1}
        return not donos or comando in donos

    def _ler(self, ps):
        limpa = self._limpar(ps)
        if not limpa:
            return None
        marcados = {self.marcas[_baixo(p)] for p, _ in ps if _baixo(p) in self.marcas}
        marcado = marcados.pop() if len(marcados) == 1 else None
        respostas = set()
        inteira = self.decisor._decidir(limpa)
        if (inteira is not None and inteira not in self.com_argumento and self._sem_rival(inteira, ps, marcado)
                and self.decisor.classificador.conhecido(limpa) >= MINIMO_CONHECIDO):
            respostas.add(inteira)
        for comando in sorted(self.com_argumento):
            trecho = self._argumento(comando, ps)
            if trecho is None:
                continue
            i, j = trecho
            if not self._sem_rival(comando, ps[:i] + ps[j:], marcado):
                continue
            resto = self._limpar(ps[:i]) + ' # ' + self._limpar(ps[j:])
            if marcado == comando or self.decisor._decidir(resto.strip()) == comando:
                respostas.add(f'{comando} ' + ' '.join(p for p, _ in ps[i:j]))
        return respostas.pop() if len(respostas) == 1 else None

    def bytes_modelo(self):
        return (super().bytes_modelo() + sum(len(p) for t in self.neutras for p in t)
                + sum(len(p) for s in (self.ligacoes, self.marcas) for p in s) + sum(map(len, self.nucleo.values())))
