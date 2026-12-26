"""v131 — a TEIA acha no texto a frase que responde a uma pergunta, ou diz "não sei".

Sem tokens de subpalavra e sem gerar palavra por palavra: cada frase do texto ganha uma nota, feita de sinais simples
com pesos aprendidos, e a maior nota vence. Os sinais:
- palavras em comum com a pergunta (a rara vale mais), também nas frases vizinhas, que explicam "ele" e "isso";
- pares de palavras que costumam andar juntos em pergunta e resposta ("quando" e "em 1998", "escreveu" e "autor"),
  aprendidos sozinhos dos exemplos;
- o tipo do que se pergunta (quem, quando, quanto, por que) com o que a frase traz de novo (nome, data, número).
"""
from collections import Counter, defaultdict
import gzip
import json
import math
import random
import re
import unicodedata

FIM = re.compile(r'(?<=[.!?;])\s+(?=[A-ZÀ-Ý0-9"“(])|\n+')
PALAVRA = re.compile(r'\w+(?:[.,]\d+)*|[%$€£]')
MESES = {'janeiro', 'fevereiro', 'marco', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro',
         'novembro', 'dezembro'}
NUMEROS = {'um', 'uma', 'dois', 'duas', 'tres', 'quatro', 'cinco', 'seis', 'sete', 'oito', 'nove', 'dez', 'cem', 'mil',
           'doze', 'vinte', 'trinta', 'milhao', 'milhoes', 'bilhao', 'bilhoes', 'metade', 'centenas', 'milhares'}
CAUSA = {'porque', 'devido', 'pois', 'causa', 'causado', 'causada', 'razao', 'motivo', 'portanto', 'permite', 'permitir'}
PERGUNTAS = {'que', 'qual', 'quais', 'quem', 'quando', 'onde', 'quanto', 'quantos', 'quanta', 'quantas', 'como', 'porque'}
RETOMA = {'ele', 'ela', 'eles', 'elas', 'isso', 'isto', 'esse', 'essa', 'este', 'esta', 'esses', 'essas', 'seu', 'sua'}
LISOS = {'de', 'a', 'o', 'e', 'que', 'do', 'da', 'em', 'um', 'uma', 'os', 'as', 'dos', 'das', 'no', 'na', 'nos', 'nas', 'por',
         'para', 'com', 'se', 'ao', 'foi', 'era', 'ser', 'sao', 'eram', 'foram', 'qual', 'quais', 'quem', 'quando', 'onde',
         'como', 'quanto', 'quantos', 'quantas', 'pelo', 'pela', 'ou', 'seu', 'sua', 'mais', 'ele', 'ela', 'esta', 'tem'}


def frases(texto):
    """[(início, fim)] de cada frase; pedaço com menos de 15 letras fica junto do seguinte."""
    saida, inicio = [], 0
    for m in FIM.finditer(texto):
        if m.start() - inicio >= 15:
            saida.append((inicio, m.start()))
            inicio = m.end()
    return saida + [(inicio, len(texto))]


def liso(palavra):
    return ''.join(c for c in unicodedata.normalize('NFD', palavra.lower()) if not unicodedata.combining(c))


def raiz(p):
    """Tira o fim da palavra: "fundada", "fundou" e "fundação" ficam parecidas."""
    if len(p) <= 4 or p[0].isdigit():
        return p
    return p[:max(4, len(p) - 3)] if len(p) <= 8 else p[:max(5, len(p) - 4)]


class Trecho:
    """Uma frase (ou a pergunta) já lida."""
    def __init__(self, texto):
        brutas = PALAVRA.findall(texto)
        self.lisas = [liso(p) for p in brutas]
        self.raizes = [raiz(p) for p in self.lisas]
        self.conta = Counter(self.raizes)
        self.nomes = {r for k, (b, r) in enumerate(zip(brutas, self.raizes)) if b[0].isupper() and k}
        self.numeros = {p for p in self.lisas if p[0].isdigit() or p in NUMEROS}


def classe(pergunta):
    """(palavra que pergunta, palavra seguinte): "que ano" -> ('que', 'ano')."""
    ps = pergunta.lisas
    for k, p in enumerate(ps):
        if p in PERGUNTAS:
            if p == 'que' and k and ps[k - 1] == 'por':
                return 'porque', ''
            seguinte = next((x for x in ps[k + 1:] if x not in LISOS), '')
            return p, raiz(seguinte)
    return '', ''


def pistas(pergunta, frase):
    """O que a frase traz e a pergunta não tinha."""
    novos = frase.numeros - pergunta.numeros
    saida = []
    if any(len(n) == 4 and n.isdigit() and n[0] in '12' for n in novos):
        saida.append('ano')
    if MESES & set(frase.lisas) - set(pergunta.lisas):
        saida.append('mes')
    if any(not (len(n) == 4 and n.isdigit() and n[0] in '12') for n in novos):
        saida.append('numero')
    if {'%', '$', '€', '£'} & set(frase.lisas):
        saida.append('sinal')
    n = len(frase.nomes - set(pergunta.raizes))
    saida.append('nomes%d' % min(n, 3))
    if CAUSA & set(frase.lisas):
        saida.append('causa')
    return saida


def degrau(nome, x):
    """O valor e a faixa dele, para o peso não precisar ser uma reta."""
    x = min(max(x, 0.0), 1.0)
    return [(nome, x), ('%s:%d' % (nome, int(x * 5.999)), 1.0)]


class Leitor:
    def __init__(self):
        self.raridade, self.teto, self.pares, self.pesos, self.corte = {}, 1.0, {}, {}, None

    # --- o que se aprende contando ---
    def contar(self, exemplos, voltas=4, minimo=3, parceiros=12):
        """`exemplos`: (pergunta, texto, posição da frase certa)."""
        df, n, vistos, ligados = Counter(), 0, set(), []
        for pergunta, texto, certa in exemplos:
            partes = frases(texto)
            if texto not in vistos:
                vistos.add(texto)
                for i, j in partes:
                    n += 1
                    df.update(set(Trecho(texto[i:j]).raizes))
            i, j = partes[certa]
            q, f = Trecho(pergunta), Trecho(texto[i:j])
            ligados.append(([r for r in q.conta if r not in LISOS or r in PERGUNTAS], ['', *(r for r in f.conta if r not in LISOS)]))
        self.teto = math.log(n + 1)
        self.raridade = {p: round(math.log((n + 1) / (c + .5)), 2) for p, c in df.items() if c >= minimo}
        # Pares pergunta-resposta (modelo de alinhamento: cada palavra da pergunta "vem" de uma da frase).
        t = {}
        for volta in range(voltas):
            soma, total = defaultdict(float), defaultdict(float)
            for qs, fs in ligados:
                for a in qs:
                    v = [t.get((b, a), 1e-6) if volta else 1.0 for b in fs]
                    z = sum(v)
                    for b, x in zip(fs, v):
                        x /= z
                        if x > .01:
                            soma[b, a] += x
                            total[b] += x
            t = {k: x / total[k[0]] for k, x in soma.items() if x > (.3 if volta else .02)}
        por = defaultdict(list)
        for (b, a), x in t.items():
            if a != b and b and soma[b, a] >= 2 and x > .01:
                por[b].append((round(x, 3), a))
        self.pares = {b: dict((a, x) for x, a in sorted(v, key=lambda y: (-y[0], y[1]))[:parceiros]) for b, v in por.items()}

    def peso(self, r):
        return self.raridade.get(r, self.teto)

    # --- sinais de cada frase ---
    def sinais(self, pergunta, texto):
        q = pergunta if isinstance(pergunta, Trecho) else Trecho(pergunta)
        fs = [Trecho(texto[i:j]) for i, j in frases(texto)]
        qs = [r for r in q.conta if r not in LISOS]
        total = sum(self.peso(r) for r in qs) or 1.0
        media = sum(len(f.raizes) for f in fs) / len(fs) or 1.0
        nota, coberto = [], []
        for f in fs:
            tem = [r for r in qs if r in f.conta]
            coberto.append(sum(self.peso(r) for r in tem) / total)
            k = 1.2 * (.25 + .75 * len(f.raizes) / media)
            nota.append(sum(self.peso(r) * f.conta[r] * 2.2 / (f.conta[r] + k) for r in tem) / total / 2.2)
        maior = max(nota)
        uso = Counter(r for f in fs for r in f.conta if r in q.conta)
        w1, w2 = classe(q)
        pares_q = {(a, b) for a, b in zip(q.raizes, q.raizes[1:])}
        saida = []
        for k, f in enumerate(fs):
            s = [('bm', nota[k]), ('dif', nota[k] - maior), ('melhor', float(nota[k] == maior))]
            s += degrau('cob', coberto[k])
            # palavra que só esta frase tem, entre as da pergunta
            s.append(('so_aqui', sum(self.peso(r) for r in qs if r in f.conta and uso[r] == 1) / total))
            dois = [x for x in zip(f.raizes, f.raizes[1:]) if x in pares_q]
            s.append(('dois', min(sum(self.peso(a) + self.peso(b) for a, b in sorted(set(dois))) / total / 2, 1.0)))
            # o que falta aqui e está na vizinha
            for nome, v in (('antes', k - 1), ('depois', k + 1)):
                if 0 <= v < len(fs):
                    s.append((nome, sum(self.peso(r) for r in qs if r in fs[v].conta and r not in f.conta) / total))
            # palavras que costumam andar juntas
            junto = 0.0
            for r in q.conta:
                if r not in f.conta and (r not in LISOS or r in PERGUNTAS):
                    junto += self.peso(r) * max((self.pares[b].get(r, 0.0) for b in f.conta if b in self.pares), default=0.0)
            s += degrau('junto', junto / total * 3)
            # palavra parecida, mas com outra raiz ("rei" e "reino" não; "vencedor" e "vence" sim)
            quase = sum(self.peso(r) for r in qs if r not in f.conta and len(r) >= 4
                        and any(b[:4] == r[:4] for b in f.conta)) / total
            s.append(('quase', quase))
            # palavras da pergunta bem juntas na frase
            onde = [i for i, r in enumerate(f.raizes) if r in q.conta and r not in LISOS]
            if len(onde) > 1:
                s.append(('perto', coberto[k] * len({f.raizes[i] for i in onde}) / (onde[-1] - onde[0] + 1)))
            # cada palavra tem peso próprio, além da raridade
            for r in qs:
                if r in f.conta and uso[r] < len(fs):
                    s.append(('=' + r, 1.0))
            if k and f.lisas and f.lisas[0] in RETOMA:
                s.append(('retoma', dict(s).get('antes', 0.0)))
            # o que a frase traz de novo está perto das palavras da pergunta?
            pesos_onde = [(i, self.peso(f.raizes[i])) for i in onde]
            novos = defaultdict(float)
            if pesos_onde:
                for i, (p, r) in enumerate(zip(f.lisas, f.raizes)):
                    if r in q.conta:
                        continue
                    t = ('ano' if len(p) == 4 and p.isdigit() and p[0] in '12' else 'numero' if p in f.numeros else
                         'mes' if p in MESES else 'nome' if r in f.nomes else 'causa' if p in CAUSA else None)
                    if t:
                        novos[t] = max(novos[t], sum(v / (1 + abs(i - o)) for o, v in pesos_onde))
            s += [(w1 + '>' + t, min(v / total * 2, 1.5)) for t, v in sorted(novos.items())]
            faltam = {r for r in qs if r not in f.conta}
            for r in sorted(faltam):
                if uso[r]:
                    s.append(('-' + r, 1.0))
            novas = sum(1 for r in f.conta if r not in q.conta and r not in LISOS)
            s.append(('novas', min(novas, 20) / 20))
            s.append(('primeira', float(k == 0)))
            s.append(('tamanho', math.log(1 + len(f.raizes)) / 5))
            nomes = q.nomes - LISOS
            if nomes:
                s.append(('nomes', len(nomes & set(f.conta)) / len(nomes)))
            if q.numeros:
                s.append(('numeros', len(q.numeros & f.numeros) / len(q.numeros)))
            for p in pistas(q, f):
                s.append((w1 + '|' + p, 1.0))
                s.append((w1 + '*' + p, coberto[k]))
                if w2:
                    s.append((w1 + ' ' + w2 + '|' + p, 1.0))
            if w2 and w2 in f.conta:
                s.append((w1 + '|alvo', 1.0))
            saida.append(s)
        return saida

    def notas(self, sinais):
        g = self.pesos.get
        return [sum(g(n, 0.0) * x for n, x in s) for s in sinais]

    # --- aprender os pesos ---
    def treinar(self, exemplos, voltas=3, passo=.15, semente=131, minimo=5):
        lidos = [(self.sinais(q, t), c) for q, t, c in exemplos]
        uso = Counter(n for ss, _ in lidos for s in ss for n, _ in s)
        lidos = [([[(n, x) for n, x in s if uso[n] >= minimo] for s in ss], c) for ss, c in lidos]
        w, g2, sorteio = defaultdict(float), defaultdict(lambda: 1.0), random.Random(semente)
        atraso, passos = defaultdict(float), 0      # para usar a média dos pesos, que é mais estável
        for _ in range(voltas):
            sorteio.shuffle(lidos)
            for ss, certa in lidos:
                ns = [sum(w[n] * x for n, x in s) for s in ss]
                passos += 1
                m = max(ns)
                es = [math.exp(v - m) for v in ns]
                z = sum(es)
                grad = defaultdict(float)
                for k, s in enumerate(ss):
                    d = (k == certa) - es[k] / z
                    if abs(d) > 1e-3:
                        for n, x in s:
                            grad[n] += d * x
                for n, d in grad.items():
                    g2[n] += d * d
                    d = passo * d / math.sqrt(g2[n])
                    w[n] += d
                    atraso[n] += passos * d
        w = {n: v - atraso[n] / (passos + 1) for n, v in w.items()}
        self.pesos = {n: round(v, 3) for n, v in w.items() if abs(v) >= .005}

    @staticmethod
    def certeza(sinais, notas):
        """Quanto a melhor frase (com as vizinhas) cobre da pergunta: base do "não sei"."""
        k = max(range(len(notas)), key=lambda i: (notas[i], -i))
        d = dict(sinais[k])
        return k, d['cob'] + .5 * max(d.get('antes', 0), d.get('depois', 0)) + .5 * d.get('junto', 0)

    def responder(self, pergunta, texto):
        """Posição da frase que responde, ou None ("não sei")."""
        s = self.sinais(pergunta, texto)
        k, c = self.certeza(s, self.notas(s))
        return k if self.corte is None or c >= self.corte else None

    # --- guardar e abrir ---
    def salvar(self, caminho):
        corpo = {'raridade': self.raridade, 'teto': self.teto, 'pares': self.pares, 'pesos': self.pesos, 'corte': self.corte}
        texto = json.dumps(corpo, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
        with open(caminho, 'wb') as arquivo:
            arquivo.write(gzip.compress(texto.encode(), 9, mtime=0))

    @classmethod
    def abrir(cls, caminho):
        novo = cls()
        with gzip.open(caminho, 'rt', encoding='utf-8') as arquivo:
            novo.__dict__.update(json.load(arquivo))
        return novo
