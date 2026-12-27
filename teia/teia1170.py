"""v117 — a TEIA tira os detalhes do pedido: o que é data, hora, nome, lugar, música...

Mesma estrutura leve da v116 (traços lidos do texto, pesos corrigidos com folga, média no fim), agora
palavra por palavra. Cada palavra recebe uma marca: fora de detalhe ('O'), começo ('B-date') ou
continuação ('I-date') de um detalhe. Os traços são a palavra, as vizinhas, a forma, o começo e o fim
dela, a marca dada à palavra anterior e a intenção que a v116 leu na frase. No treino, a intenção de cada frase
vem de um modelo que não viu essa frase (treino em partes), para que os erros da leitura apareçam no
treino como aparecem no uso.

`Leitor.ler(frase)` devolve a intenção, os detalhes e se há certeza. Nada de tokens: as palavras
são separadas por espaço, e as nunca vistas ainda têm forma, começo, fim e vizinhas.
"""
from collections import defaultdict
import gzip
import json
import math
import random
import re

from teia1160 import ABERTOS, RECEITA as RECEITA_V116, Modelo

DETALHE = re.compile(r'\[([^:\]]+) : ([^\]]*)\]')
RECEITA = dict(RECEITA_V116, inicio=5)  # a que o ciclo da v116 escolheu
AJUSTE = {'folga': 4.0, 'voltas': 6, 'corte': 0.2, 'partes': 5}


def ler_anotados(divisao, caminho=ABERTOS):
    """[(palavras, marcas, intenção)] de uma divisão oficial."""
    saida = []
    with gzip.open(caminho, 'rt', encoding='utf-8') as arq:
        for linha in arq:
            parte, intencao, frase = linha.rstrip('\n').split('\t')
            if parte != divisao:
                continue
            ps, marcas, k = [], [], 0
            for m in DETALHE.finditer(frase):
                fora, dentro, nome = frase[k:m.start()].split(), m[2].split(), m[1].strip()
                ps += fora + dentro
                marcas += ['O'] * len(fora) + ['B-' + nome] + ['I-' + nome] * (len(dentro) - 1)
                k = m.end()
            fora = frase[k:].split()
            saida.append((ps + fora, marcas + ['O'] * len(fora), intencao))
    return saida


def forma(palavra):
    """'2025' vira '9', 'CVE-20' vira 'a-9': letras e algarismos repetidos contam uma vez."""
    trocada = ''.join('9' if c.isdigit() else 'a' if c.isalpha() else c for c in palavra)
    return re.sub(r'(.)\1+', r'\1', trocada)


def tracos(ps, i, intencao):
    def g(k):
        return ps[k].lower() if 0 <= k < len(ps) else '^' if k < 0 else '$'
    p = g(i)
    t = ['0' + p, '-' + g(i - 1), '+' + g(i + 1), '=' + g(i - 2), '#' + g(i + 2), 'a' + g(i - 1) + ' ' + p,
         'b' + p + ' ' + g(i + 1), 'c' + g(i - 1) + ' ' + g(i + 1), 'd' + g(i - 2) + ' ' + g(i - 1),
         'e' + g(i + 1) + ' ' + g(i + 2), 'f' + forma(p), 's' + p[-3:], 'S' + p[-4:], 'p' + p[:3], 'P' + p[:5]]
    if intencao:
        t += ['i' + intencao, 'j' + intencao + ' ' + p, 'k' + intencao + ' ' + g(i - 1)]
    return t


def trechos(marcas):
    """{(começo, fim, nome)} de cada detalhe marcado."""
    saida, i = set(), 0
    while i < len(marcas):
        j = i + 1
        if marcas[i] != 'O':
            while j < len(marcas) and marcas[j] == 'I-' + marcas[i][2:]:
                j += 1
            saida.add((i, j, marcas[i][2:]))
        i = j
    return saida


def _notas(x, pesos):
    notas = defaultdict(float)
    for g in x:
        p = pesos.get(g)
        if p:
            for c, v in p.items():
                notas[c] += v
    return notas


class Marcador:
    def __init__(self, exemplos, ajuste=AJUSTE, semente=0):
        """exemplos: [(palavras, marcas, intenção lida ou None)]."""
        pesos, soma, passo = {}, {}, 1
        dados = [([tracos(ps, i, it) for i in range(len(ps))], ms) for ps, ms, it in exemplos]
        ordem, sorteio = list(range(len(dados))), random.Random(semente)
        for _ in range(ajuste['voltas']):
            sorteio.shuffle(ordem)
            for k in ordem:
                anterior = '^'
                for x, certa in zip(*dados[k]):
                    x = x + ['t' + anterior, 'u' + anterior + x[0]]
                    notas = _notas(x, pesos)
                    anterior = max(notas, key=lambda c: (notas[c], c), default='O')
                    nota = notas.pop(certa, 0.0)
                    rival = max(notas, key=lambda c: (notas[c], c), default=None)
                    if nota - notas.get(rival, 0.0) < ajuste['folga']:
                        for classe, d in ((certa, 1), (rival, -1)):
                            if classe is not None:
                                for g in x:
                                    p, s = pesos.setdefault(g, {}), soma.setdefault(g, {})
                                    p[classe] = p.get(classe, 0) + d
                                    s[classe] = s.get(classe, 0) + passo * d
                    passo += 1
        self.pesos = {}
        for g, p in pesos.items():
            media = {c: round(v - soma[g][c] / passo, 2) for c, v in p.items()}
            media = {c: v for c, v in media.items() if abs(v) > ajuste['corte']}
            if media:
                self.pesos[g] = media

    def marcar(self, ps, intencao):
        """(marcas, menor folga da frase). 'I-x' só vem depois de 'B-x' ou 'I-x'."""
        anterior, marcas, certeza = '^', [], math.inf
        for i in range(len(ps)):
            x = tracos(ps, i, intencao)
            notas = _notas(x + ['t' + anterior, 'u' + anterior + x[0]], self.pesos)
            podem = sorted(((v, c) for c, v in notas.items() if c[0] != 'I' or c[2:] == anterior[2:]), reverse=True)
            if podem:
                certeza = min(certeza, podem[0][0] - (podem[1][0] if len(podem) > 1 else 0.0))
            else:
                certeza = 0.0
            anterior = podem[0][1] if podem else 'O'
            marcas.append(anterior)
        return marcas, certeza


class Leitor:
    """Lê o pedido inteiro: intenção (v116) e detalhes."""

    def __init__(self, anotados, receita=RECEITA, ajuste=AJUSTE):
        pares = [(' '.join(ps), it) for ps, _, it in anotados]
        self.modelo = Modelo(pares, receita)
        lidas, n = [None] * len(pares), ajuste['partes']
        for parte in range(n):
            m = Modelo([p for k, p in enumerate(pares) if k % n != parte], receita)
            for k in range(parte, len(pares), n):
                lidas[k] = m.decidir(pares[k][0])[0]
        self.marcador = Marcador([(ps, ms, it) for (ps, ms, _), it in zip(anotados, lidas)], ajuste)
        self.limites = (0.0, 0.0)

    def medir(self, ps):
        """(intenção, marcas, certeza da intenção, certeza dos detalhes)."""
        intencao, a = self.modelo.decidir(' '.join(ps))
        marcas, b = self.marcador.marcar(ps, intencao)
        return intencao, marcas, a, b

    def calibrar(self, anotados, erro):
        """Aprende os dois limites que mais respondem com até `erro` de leituras erradas na validação."""
        r = []
        for ps, ms, it in anotados:
            lida, marcas, a, b = self.medir(ps)
            r.append((a, b, lida == it and trechos(marcas) == trechos(ms)))
        melhor = (0, math.inf, math.inf)
        cortes = [sorted(v)[int(q * len(v) / 20)] for v in ([x[0] for x in r], [x[1] for x in r]) for q in range(20)]
        for la in cortes[:20]:
            for lb in cortes[20:]:
                dadas = [ok for a, b, ok in r if a > la and b > lb]
                if dadas and dadas.count(False) <= erro * len(dadas):
                    melhor = max(melhor, (len(dadas), la, lb))
        self.limites = melhor[1:]
        return self.limites

    def ler(self, frase):
        """{'intencao', 'detalhes': [(nome, texto)], 'certeza': bool}."""
        ps = frase.split()
        if not ps:
            return {'intencao': None, 'detalhes': [], 'certeza': False}
        intencao, marcas, a, b = self.medir(ps)
        return {'intencao': intencao, 'certeza': a > self.limites[0] and b > self.limites[1],
                'detalhes': [(nome, ' '.join(ps[i:j])) for i, j, nome in sorted(trechos(marcas))]}

    def tamanho(self):
        return self.modelo.tamanho() + sum(map(len, self.marcador.pesos.values()))

    def salvar(self, caminho):
        m = self.modelo
        dados = json.dumps([m.receita, m.limite, m.pesos, self.marcador.pesos, self.limites],
                           ensure_ascii=False, separators=(',', ':'))
        with open(caminho, 'wb') as arq, gzip.GzipFile(fileobj=arq, mode='wb', mtime=0, filename='') as g:
            g.write(dados.encode('utf-8'))

    @classmethod
    def abrir(cls, caminho):
        leitor, modelo, marcador = cls.__new__(cls), Modelo.__new__(Modelo), Marcador.__new__(Marcador)
        with gzip.open(caminho, 'rt', encoding='utf-8') as arq:
            modelo.receita, modelo.limite, modelo.pesos, marcador.pesos, limites = json.load(arq)
        leitor.modelo, leitor.marcador, leitor.limites = modelo, marcador, tuple(limites)
        return leitor
