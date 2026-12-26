"""TEIA v122: estudante. Lê textos, treina sozinha e responde perguntas de uma aula.

Não usa tokens nem modelo pronto. Três partes, em Python puro:
1. sentido das palavras: cada raiz guarda com quais outras aparece (soma de marcas fixas);
2. memória do que leu: busca as frases que mais apoiam cada alternativa;
3. autotreino: tira perguntas dos próprios textos ("qual frase vem depois desta?") e
   aprende sozinha o peso de cada pista e quando a dúvida é grande ("não sei").
"""
import math
import random
import re
import unicodedata
import zlib
from collections import Counter, defaultdict

DIM = 192
MARCAS = 6
JANELA = 6
PISTAS = ('apoio', 'apoio_novo', 'sentido', 'sentido_lido', 'repete', 'especifico', 'junto')


def raizes(texto):
    texto = unicodedata.normalize('NFD', texto.lower())
    texto = ''.join(c for c in texto if not unicodedata.combining(c))
    return [p[:6] if len(p) > 6 else p.rstrip('s') or p for p in re.findall(r'[a-z]+|\d+', texto)]


def frases(texto):
    """Divide um texto corrido em frases aproveitáveis (4 a 60 palavras, quase só letras)."""
    texto = re.sub(r'-\n\s*', '', texto.replace('\u00ad', '').replace('**', ''))
    saida = []
    for bloco in re.split(r'\n\s*\n', texto):
        bloco = re.sub(r'\s+', ' ', bloco).strip()
        for f in re.split(r'(?<=[.!?])\s+(?=[A-ZÀ-Ú"“])', bloco):
            n = len(f.split())
            letras = sum(c.isalpha() or c == ' ' for c in f)
            if 4 <= n <= 60 and letras >= .85 * len(f) and 'http' not in f:
                saida.append(f)
    return saida


def _marcas(raiz):
    s = zlib.crc32(raiz.encode())
    saida = []
    for _ in range(MARCAS):
        s = (s * 1103515245 + 12345) & 0x7fffffff
        saida.append(((s >> 8) % DIM, 1.0 if s >> 30 & 1 else -1.0))
    return saida


def _cos(a, b):
    ab = sum(x * y for x, y in zip(a, b))
    return ab / math.sqrt((sum(x * x for x in a) or 1) * (sum(y * y for y in b) or 1))


class Estudante:
    def __init__(self):
        self.memoria = []                      # (raízes, documento, posição)
        self.onde = defaultdict(list)          # raiz -> frases em que aparece
        self.vetores = {}
        self.contagem = Counter()
        self.pesos = [1.0] * len(PISTAS)
        self.escala = [1.0] * len(PISTAS)
        self.limite = 0.0
        self.documentos = 0

    # leitura -----------------------------------------------------------------
    def ler(self, lista, atual=False):
        """Lê frases. `atual=True` marca a aula em estudo (pesa mais na busca)."""
        doc = -1 if atual else self.documentos
        self.documentos += 0 if atual else 1
        for pos, frase in enumerate(lista):
            r = raizes(frase)
            if not r:
                continue
            n = len(self.memoria)
            self.memoria.append((r, doc, pos))
            for x in set(r):
                self.onde[x].append(n)
                self.contagem[x] += 1
            self._associar(r)

    def _associar(self, r):
        for i, x in enumerate(r):
            v = self.vetores.get(x)
            if v is None:
                v = self.vetores[x] = [0.0] * DIM
            for j in range(max(0, i - JANELA), min(len(r), i + JANELA + 1)):
                y = r[j]
                if y != x:
                    p = 1 / math.sqrt(1 + self.contagem[y])
                    for k, s in _marcas(y):
                        v[k] += s * p

    def raro(self, x):
        return math.log(1 + len(self.memoria) / (1 + self.contagem[x]))

    def sentido(self, rs):
        soma = [0.0] * DIM
        for x in set(rs):
            v = self.vetores.get(x)
            if v:
                p = self.raro(x) / math.sqrt(sum(a * a for a in v) or 1)
                for k, a in enumerate(v):
                    soma[k] += a * p
        return soma

    # busca -------------------------------------------------------------------
    def buscar(self, rs, n=6, fora=()):
        notas = defaultdict(float)
        for x in set(rs):
            lugares = self.onde.get(x, ())
            if len(lugares) > len(self.memoria) / 8 + 5:
                continue
            p = self.raro(x)
            for i in lugares:
                notas[i] += p
        saida = []
        for i, nota in notas.items():
            if i in fora:
                continue
            r, doc, _ = self.memoria[i]
            nota /= .6 + .4 * len(r) / 18
            saida.append((nota * (1.5 if doc == -1 else 1), i))
        saida.sort(key=lambda t: (-t[0], t[1]))
        return saida[:n]

    # pistas ------------------------------------------------------------------
    def pistas(self, pergunta, opcoes, contexto='', fora=()):
        q = raizes(pergunta)
        qc = q + raizes(contexto)
        lidos = self.buscar(qc, 6, fora)
        rl = [x for _, i in lidos for x in self.memoria[i][0]]
        conjunto_q, conjunto_l = set(qc), set(rl)
        sq, sl = self.sentido(qc), self.sentido(rl)
        rs = [raizes(o) for o in opcoes]
        comum = set.intersection(*map(set, rs)) if len(rs) > 1 else set()
        linhas = []
        for r in rs:
            proprias = [x for x in set(r) if x not in comum] or list(set(r)) or ['?']
            total = sum(map(self.raro, proprias)) or 1
            melhor = self.buscar(qc + r, 1, fora)
            novo = [x for x in proprias if x not in conjunto_q]
            so = self.buscar(proprias, 3, fora)
            junto = max((sum(self.raro(x) for x in set(self.memoria[i][0]) & conjunto_q)
                         for _, i in so), default=0)
            so_q = sum(map(self.raro, conjunto_q)) or 1
            v = self.sentido(proprias)
            linhas.append([
                melhor[0][0] / 10 if melhor else 0,
                sum(self.raro(x) for x in novo if x in conjunto_l) / total,
                _cos(v, sq), _cos(v, sl),
                sum(self.raro(x) for x in proprias if x in conjunto_q) / total,
                total / len(proprias) / 10,
                junto / so_q])
        # só a diferença entre as alternativas importa
        medias = [sum(c) / len(c) for c in zip(*linhas)]
        return [[(a - m) for a, m in zip(l, medias)] for l in linhas]

    def _chances(self, linhas):
        notas = [sum(w * a / e for w, a, e in zip(self.pesos, l, self.escala)) for l in linhas]
        m = max(notas)
        e = [math.exp(n - m) for n in notas]
        return [x / sum(e) for x in e]

    # autotreino --------------------------------------------------------------
    def perguntas_proprias(self, n, semente=1, opcoes=3):
        """Tira perguntas dos textos lidos: qual frase continua esta?"""
        sorteio = random.Random(semente)
        por_doc = defaultdict(list)
        for i, (_, doc, _) in enumerate(self.memoria):
            por_doc[doc].append(i)
        base = [i for i in range(len(self.memoria) - 1)
                if self.memoria[i][1] == self.memoria[i + 1][1] >= 0
                and len(por_doc[self.memoria[i][1]]) > 60]
        saida = []
        for i in sorteio.sample(base, min(n, len(base))):
            longe = [j for j in por_doc[self.memoria[i][1]] if abs(j - i) > 15]
            tamanho = len(self.memoria[i + 1][0])
            longe.sort(key=lambda j: (abs(len(self.memoria[j][0]) - tamanho), j))
            erradas = sorteio.sample(longe[:40], opcoes - 1)
            saida.append((i, i + 1, erradas))
        return saida

    def _linhas_proprias(self, item):
        i, certa, erradas = item
        texto = [' '.join(self.memoria[j][0]) for j in [i, certa] + erradas]
        return self.pistas(texto[0], texto[1:], fora={i, certa, *erradas})

    def treinar(self, n=600, voltas=30, semente=1, erro=.25):
        dados = [self._linhas_proprias(p) for p in self.perguntas_proprias(n, semente)]
        corte = len(dados) * 3 // 4
        treino, resto = dados[:corte], dados[corte:]
        for k in range(len(PISTAS)):
            v = [l[k] for d in treino for l in d]
            self.escala[k] = math.sqrt(sum(a * a for a in v) / max(1, len(v))) or 1.0
        self.pesos = [0.0] * len(PISTAS)
        for volta in range(voltas):
            for d in treino:
                ch = self._chances(d)
                for k in range(len(PISTAS)):
                    g = d[0][k] - sum(c * l[k] for c, l in zip(ch, d))
                    self.pesos[k] += .02 * g / self.escala[k]
        # limite do "não sei": menor certeza em que as próprias perguntas erram até `erro`
        feitos = sorted(((max(c), c[0] == max(c)) for c in map(self._chances, resto)), reverse=True)
        self.limite, certas = 1.01, 0
        for m, (chance, ok) in enumerate(feitos, 1):
            certas += ok
            if m >= 10 and certas / m >= 1 - erro:
                self.limite = chance
        return sum(ok for _, ok in feitos) / max(1, len(feitos))

    # resposta ----------------------------------------------------------------
    def responder(self, pergunta, opcoes, contexto=''):
        """Devolve (índice escolhido, certeza, sabe)."""
        ch = self._chances(self.pistas(pergunta, opcoes, contexto))
        i = max(range(len(ch)), key=lambda k: (ch[k], -k))
        return i, ch[i], ch[i] >= self.limite

    def escrever(self, pedido, textos, n=2):
        """Resposta aberta: escolhe, entre as frases da aula, as que mais têm a ver com o pedido."""
        q = raizes(pedido)
        sq, cq = self.sentido(q), set(q)
        notas = []
        for k, f in enumerate(textos):
            r = raizes(f)
            comum = sum(self.raro(x) for x in set(r) & cq) / (sum(map(self.raro, cq)) or 1)
            notas.append((_cos(self.sentido(r), sq) + comum, -k))
        melhores = sorted(-k for _, k in sorted(notas, reverse=True)[:n])
        return ' '.join(textos[k] for k in melhores)
