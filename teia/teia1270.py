"""v127 — a TEIA aprende a separar pedidos ao QUANTUM de conversa comum, lendo os dois.

A v114 aprendeu só com pedidos, e a v121 pôs uma nota de corte por cima. Aqui um leitor único aprende
com os poucos pedidos ao QUANTUM e com milhares de frases de pessoas que não pedem nada a ele:
- o comando: soma de pesos das palavras (cinco primeiras letras, sem acento) e dos pares vizinhos,
  aprendidos por correção de erros (regressão logística, um passo por frase). "Conversa" é uma das
  classes, com as frases públicas. Só ganham peso as palavras que aparecem em pedidos; as outras
  contam apenas como "palavra desconhecida";
- o argumento: o trecho que melhor se explica como texto qualquer, com o resto da frase explicado
  pelas palavras de moldura daquele comando. No treino ele é trocado por trechos sorteados dos textos
  públicos, para que nenhum tema vire pista de comando;
- "não sei": quando o comando ganha pouco da conversa ou de outro comando, ou falta o argumento.
Quem responde primeiro é a v121; este leitor só entra quando ela não sabe.
A TEIA só sugere; quem executa é o QUANTUM, com a autorização dele.
"""
from collections import Counter, defaultdict
import math
import random

from teia1110 import CONVERSA, Interprete, forma, palavras
from teia1210 import Cuidadoso, raiz

LIMITE = -2.5     # nota mínima do segundo leitor; escolhida nas frases de desenvolvimento
ENTRE_COMANDOS = 1.5  # peso da folga sobre o segundo comando mais provável
COMUM = 8.0       # raridade (em dobros) abaixo da qual a palavra sai do começo do argumento
PASSADAS = 12
GERAL = 5         # palavra de tantos comandos diferentes é moldura de todos
CAUDA = 8         # um fim de frase é geral quando vem depois de tantas palavras diferentes
VETO = -8.5       # abaixo desta nota, a resposta da v121 também é recusada
VARIACOES = 6     # cópias de cada pedido com argumento, com argumentos sorteados
PESO = 4.0        # quanto um pedido pesa mais que uma frase de conversa
FREIO = 2e-5


def tipo(palavra):
    """Endereço, arquivo e código têm forma própria: letras com ponto, barra ou algarismos no meio."""
    miolo = palavra[1:-1]
    if '://' in palavra:
        return '<endereco>'
    if '.' in miolo:
        return '<arquivo>'
    if '-' in miolo and forma(palavra) == '9a':
        return '<codigo>'
    return None


def marca(palavra):
    return tipo(palavra) or raiz(palavra)


class Leitor:
    def __init__(self, pares, conversa, semente=127):
        self.sorteio = random.Random(semente)
        self.nomes = Interprete._nomes(pares)
        self.com_argumento, self.sem_argumento = set(), set()
        self.tipos = defaultdict(Counter)       # comando -> tipos do argumento
        self.moldura = defaultdict(Counter)     # comando -> palavras fora do argumento
        self.antes = defaultdict(Counter)       # comando -> palavra logo antes do argumento
        self.tamanho = Counter()
        self.fundo = Counter(marca(p) for f in conversa for p, _ in palavras(f))
        self.total = sum(self.fundo.values())
        trechos = self._trechos(conversa)
        exemplos = []
        for frase, alvo in pares:
            comando, arg = Interprete._separar(alvo, self.nomes)
            ps = palavras(frase)
            if not arg:
                self.sem_argumento.add(comando)
                exemplos.append((frase, comando))
                self.moldura[comando].update(marca(p) for p, _ in ps)
                continue
            i, n = Interprete._achar(ps, arg), len(palavras(arg))
            if i is None:
                continue
            self.com_argumento.add(comando)
            self.tamanho[comando] = max(self.tamanho[comando], n)
            self.tipos[comando][tipo(ps[i][0])] += 1
            self.moldura[comando].update(marca(p) for k, (p, _) in enumerate(ps) if not i <= k < i + n)
            self.antes[comando][marca(ps[i - 1][0]) if i else '^'] += 1
            exemplos.append((frase, comando))
            if tipo(ps[i][0]) is None:
                exemplos += [(frase.replace(arg, self.sorteio.choice(trechos), 1), comando) for _ in range(VARIACOES)]
        self.sem_argumento -= self.com_argumento
        donos = Counter(m for c in self.moldura if c != CONVERSA for m in self.moldura[c])
        self.gerais = Counter({m: n for m, n in donos.items() if n >= GERAL})
        self.caudas = self._caudas(conversa)
        self.vocab = {m for c in self.moldura if c != CONVERSA for m in self.moldura[c]}
        self.classes = sorted({c for _, c in exemplos} | {CONVERSA})
        self._treinar(exemplos + [(f, CONVERSA) for f in conversa])

    def _trechos(self, conversa):
        saida = []
        for f in conversa:
            ps = [p for p, _ in palavras(f)]
            if len(ps) >= 3:
                n = self.sorteio.randint(1, min(4, len(ps) - 1))
                i = self.sorteio.randrange(len(ps) - n + 1)
                saida.append(' '.join(ps[i:i + n]))
        return saida

    def _caudas(self, conversa):
        """Fins de frase que servem para qualquer assunto ("de novo", "pra mim", "agora")."""
        antes, vezes = defaultdict(set), Counter()
        for f in conversa:
            ps = [p.lower() for p, _ in palavras(f)]
            for n in (1, 2, 3):
                if len(ps) > n + 1:
                    antes[' '.join(ps[-n:])].add(ps[-n - 1])
                vezes.update(' '.join(ps[i:i + n]) for i in range(len(ps) - n + 1))
        return {t for t, a in antes.items() if len(a) >= CAUDA and len(a) >= .2 * vezes[t]
                and all(self._raro(p) < 10 for p in t.split())}

    def _sinais(self, frase):
        ms = [marca(p) for p, _ in palavras(frase)]
        conhecidas = [m if m in self.vocab else '?' for m in ms]
        sinais = set(conhecidas) - {'?'}
        sinais.update(f'{a} {b}' for a, b in zip(conhecidas, conhecidas[1:]) if a != '?' and b != '?')
        sinais.add(f'?{min(conhecidas.count("?"), 6)}')
        sinais.add('^' + conhecidas[0] if conhecidas else '^')
        return sorted(sinais)

    def _chances(self, sinais):
        soma = [0.0] * len(self.classes)
        for s in sinais:
            for k, v in self.pesos.get(s, {}).items():
                soma[k] += v
        topo = max(soma)
        e = [math.exp(x - topo) for x in soma]
        z = sum(e)
        return [x / z for x in e]

    def _treinar(self, exemplos):
        onde = {c: k for k, c in enumerate(self.classes)}
        self.pesos = {}
        dados = [(self._sinais(f), onde[c], 1.0 if c == CONVERSA else PESO) for f, c in exemplos]
        passo = 0
        for volta in range(PASSADAS):
            self.sorteio.shuffle(dados)
            for sinais, certo, peso in dados:
                passo += 1
                ritmo = 0.3 / (1 + passo / 40000)
                for k, p in enumerate(self._chances(sinais)):
                    erro = (k == certo) - p
                    if abs(erro) < 1e-3:
                        continue
                    for s in sinais:
                        linha = self.pesos.setdefault(s, {})
                        v = linha.get(k, 0.0)
                        linha[k] = v + ritmo * min(peso, 4) * erro / len(sinais) ** .5 - FREIO * v
        self.pesos = {s: {k: round(v, 2) for k, v in d.items() if abs(v) >= .05} for s, d in self.pesos.items()}
        self.pesos = {s: d for s, d in self.pesos.items() if d}

    def _argumento(self, comando, ps):
        """O trecho (i, j) mais provável, ou None."""
        ms = [marca(p) for p, _ in ps]
        esperado = self.tipos[comando].most_common(1)[0][0]
        if esperado is not None:
            achados = [i for i, (p, _) in enumerate(ps) if tipo(p) == esperado]
            return (achados[0], achados[0] + 1) if len(achados) == 1 else None
        mold, n_mold = self.moldura[comando], sum(self.moldura[comando].values())
        n_geral = sum(self.gerais.values())
        # Depois da palavra que anuncia o argumento ("sobre"), só a moldura deste comando pesa contra.
        fora = [math.log(.8 * mold[m] / n_mold + .1 * self.gerais[m] / n_geral + .1 * (self.fundo[m] + .1) / (self.total + 1e4))
                for m in ms]
        dentro = [math.log((self.fundo[m] + .5) / (self.total + 1e4)) for m in ms]
        antes, n_antes = self.antes[comando], sum(self.antes[comando].values())
        melhor, nota = None, -math.inf
        for i in range(len(ps)):
            s = math.log((antes[ms[i - 1] if i else '^'] + .05) / (n_antes + 1))
            for j in range(i + 1, min(len(ps), i + 7) + 1):
                s += dentro[j - 1] - fora[j - 1] - .3
                if tipo(ps[j - 1][0]):
                    break
                if s > nota:
                    melhor, nota = (i, j), s
                if ps[j - 1][1]:
                    break   # o argumento não atravessa pontuação
        return melhor

    def _raro(self, palavra):
        """Raridade em dobros: 10 quer dizer uma vez em cada mil palavras."""
        return -math.log2((self.fundo[marca(palavra)] + .5) / (self.total + 1))

    def _aparar(self, ps, i, j):
        """Tira as palavras comuns do começo ("com") e os fins de frase que servem para tudo ("de novo")."""
        while j - i > 1 and self._raro(ps[i][0]) < COMUM:
            i += 1
        for n in (3, 2, 1):
            if j - i > n and ' '.join(p.lower() for p, _ in ps[j - n:j]) in self.caudas:
                j -= n
        return i, j

    def ler(self, frase):
        """(comando, argumento, nota): o comando mais provável e quanto ele ganha da conversa."""
        soma = [0.0] * len(self.classes)
        for s in self._sinais(frase):
            for k, v in self.pesos.get(s, {}).items():
                soma[k] += v
        conversa = self.classes.index(CONVERSA)
        ordem = sorted((k for k in range(len(soma)) if k != conversa), key=lambda k: (-soma[k], k))
        um, dois = ordem[0], ordem[1]
        comando, arg = self.classes[um], ''
        nota = min(soma[um] - soma[conversa], ENTRE_COMANDOS * (soma[um] - soma[dois]) - 3)
        if comando in self.com_argumento:
            ps = palavras(frase)
            t = self._argumento(comando, ps)
            if t is None:
                return comando, '', -math.inf
            i, j = self._aparar(ps, *t)
            arg = ' '.join(p for p, _ in ps[i:j])
        return comando, arg, nota

    def interpretar(self, frase):
        """O comando pedido ou None ("não sei")."""
        comando, arg, nota = self.ler(frase)
        return f'{comando} {arg}'.strip() if nota > LIMITE else None


class Dupla:
    """O leitor cuidadoso da v121 responde primeiro; quando ele não sabe, este tenta. E este recusa o
    que a v121 disser de uma frase que é conversa quase certa."""

    def __init__(self, pares, conversa, fundo):
        self.primeiro = Cuidadoso(pares, fundo)
        self.segundo = Leitor(pares, conversa)

    def interpretar(self, frase):
        r = self.primeiro.interpretar(frase)
        if r is None or r == CONVERSA:
            return self.segundo.interpretar(frase)
        return r if self.segundo.ler(frase)[2] > VETO else None
