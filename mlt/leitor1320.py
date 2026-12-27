"""v132 — a TEIA procura entre muitos textos, acha a frase que responde e diz de onde tirou.

1. Um índice guarda em que textos cada palavra aparece; a regra simples (BM25) separa os 12 mais prováveis.
2. A v131 lê esses textos e dá nota a cada frase.
3. Pesos aprendidos juntam os dois sinais e escolhem o texto. A frase é a melhor da v131 dentro dele.
4. Junto vai a chance de a resposta estar certa; abaixo de um mínimo, ela diz "não sei".
"""
from collections import Counter, defaultdict
import math
import random

from .leitor1310 import LISOS, Trecho

CANDIDATOS = 12


class Biblioteca:
    def __init__(self, leitor, pesos=None, certeza=None):
        self.leitor, self.pesos, self.certeza = leitor, pesos or {}, certeza or {}
        self.textos, self.onde, self.tamanho = [], defaultdict(list), []

    def guardar(self, fonte, texto):
        t = Trecho(texto)
        k = len(self.textos)
        self.textos.append((fonte, texto))
        self.tamanho.append(len(t.raizes))
        for r, n in t.conta.items():
            if r not in LISOS:
                self.onde[r].append((k, n))

    def raro(self, r):
        n, d = len(self.textos), len(self.onde.get(r, ()))
        return math.log(1 + (n - d + .5) / (d + .5))

    def simples(self, pergunta, quantos=CANDIDATOS):
        """[(posição do texto, nota)] pela regra simples, do melhor para o pior."""
        media = sum(self.tamanho) / len(self.tamanho) or 1.0
        notas = defaultdict(float)
        for r in Trecho(pergunta).conta:
            for k, n in self.onde.get(r, ()):
                notas[k] += self.raro(r) * n * 2.2 / (n + 1.2 * (.25 + .75 * self.tamanho[k] / media))
        return sorted(notas.items(), key=lambda x: (-x[1], x[0]))[:quantos]

    def sinais(self, pergunta):
        """[(texto, frase, sinais)] dos candidatos."""
        q, achados = Trecho(pergunta), self.simples(pergunta)
        if not achados:
            return []
        qs = [r for r in q.conta if r not in LISOS]
        total = sum(self.raro(r) for r in qs) or 1.0
        topo, saida = achados[0][1], []
        lidos = []
        for k, nota in achados:
            ss = self.leitor.sinais(q, self.textos[k][1])
            ns = self.leitor.notas(ss)
            f = max(range(len(ns)), key=lambda i: (ns[i], -i))
            lidos.append((k, nota, f, dict(ss[f]), ns[f]))
        melhor = max(x[4] for x in lidos)
        for lugar, (k, nota, f, d, n) in enumerate(lidos):
            t = Trecho(self.textos[k][1])
            nomes = q.nomes - LISOS
            s = {'texto': nota / total, 'texto_dif': (nota - topo) / total, 'primeiro': float(lugar == 0),
                 'frase': n / 10, 'frase_dif': (n - melhor) / 10, 'frase_1a': float(n == melhor),
                 'cob_texto': sum(self.raro(r) for r in qs if r in t.conta) / total,
                 'cob': d['cob'], 'so_aqui': d['so_aqui'], 'dois': d['dois'], 'junto': d['junto'],
                 'perto': d.get('perto', 0.0), 'vizinha': max(d.get('antes', 0.0), d.get('depois', 0.0)),
                 'nomes': len(nomes & set(t.conta)) / len(nomes) if nomes else .5,
                 'nomes_frase': d.get('nomes', .5)}
            saida.append((k, f, s))
        return saida

    def nota(self, s):
        return sum(self.pesos.get(n, 0.0) * x for n, x in s.items())

    def treinar(self, exemplos, voltas=6, passo=.1, semente=132):
        """`exemplos`: listas de (sinais, certo) dos candidatos de uma pergunta."""
        w, g2, sorteio, exemplos = defaultdict(float), defaultdict(lambda: 1.0), random.Random(semente), list(exemplos)
        for _ in range(voltas):
            sorteio.shuffle(exemplos)
            for lista in exemplos:
                ns = [sum(w[n] * x for n, x in s.items()) for s, _ in lista]
                m = max(ns)
                es = [math.exp(v - m) for v in ns]
                z, bons = sum(es), sum(e for e, (_, c) in zip(es, lista) if c)
                grad = Counter()
                for e, (s, c) in zip(es, lista):
                    d = (e / bons if c else 0.0) - e / z
                    for n, x in s.items():
                        grad[n] += d * x
                for n, d in grad.items():
                    g2[n] += d * d
                    w[n] += passo * d / math.sqrt(g2[n])
        self.pesos = {n: round(v, 4) for n, v in sorted(w.items())}

    def escolher(self, lista):
        """(texto, frase, sinais de certeza) da melhor resposta."""
        ns = [self.nota(s) for _, _, s in lista]
        m = max(range(len(ns)), key=lambda i: (ns[i], -lista[i][0]))
        parte = 1 / sum(math.exp(n - ns[m]) for n in ns)
        k, f, s = lista[m]
        return k, f, {'parte': parte, 'parte2': parte * parte, 'cob': s['cob'], 'cob_texto': s['cob_texto'],
                      'nomes': s['nomes'], 'frase': s['frase'], 'junto': s['junto'], 'um': 1.0}

    def aprender_certeza(self, casos, voltas=20, passo=.1, semente=132):
        """`casos`: (sinais de certeza, acertou). Aprende a chance de a resposta estar certa."""
        w, g2, sorteio, casos = defaultdict(float), defaultdict(lambda: 1.0), random.Random(semente), list(casos)
        for _ in range(voltas):
            sorteio.shuffle(casos)
            for s, certo in casos:
                d = certo - self.chance(s, w)
                for n, x in s.items():
                    g2[n] += (d * x) ** 2
                    w[n] += passo * d * x / math.sqrt(g2[n])
        self.certeza = {n: round(v, 4) for n, v in sorted(w.items())}

    def chance(self, s, pesos=None):
        pesos = self.certeza if pesos is None else pesos
        return 1 / (1 + math.exp(-max(min(sum(pesos.get(n, 0.0) * x for n, x in s.items()), 30), -30)))

    def responder(self, pergunta, minimo=0.0):
        """(posição do texto, posição da frase, fonte, chance de estar certa), ou None ("não sei")."""
        lista = self.sinais(pergunta)
        if not lista:
            return None
        k, f, s = self.escolher(lista)
        c = self.chance(s)
        return (k, f, self.textos[k][0], round(c, 3)) if c >= minimo else None
