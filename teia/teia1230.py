"""v123 — a TEIA aprende ideias: separar o que foi percebido do que foi concluído, e escolher por elas.

A v122 associava palavras e errou onde todas as alternativas falam do mesmo assunto. Aqui há três partes
pequenas, todas de pesos somados, sem tokens e sem rede:
1. `Gramatica`: aprende, em textos da internet anotados por linguistas, a forma de cada palavra pelo
   final dela (verbo no passado, no futuro, em 1ª pessoa...). Serve para palavras que nunca viu.
2. `Ideia`: aprende com frases marcadas "percebido" ou "concluído" a julgar uma frase nova.
3. `Pedido`: aprende o que a pergunta quer (o percebido, o concluído ou outra coisa). Nos dois primeiros
   casos a resposta sai da ideia; nos outros, de pesos aprendidos com questões resolvidas (`Escolha`).
"""
from collections import Counter, defaultdict
import gzip
import json
import math
import random
import re

from teia1200 import palavras

FINAL = 4
APOIO = 2.0  # quanto vale o que está escrito na aula; escolhido nas unidades 2 e 3
DE_FUNCAO = ('ADP', 'DET', 'PRON', 'CCONJ', 'SCONJ', 'AUX', 'ADV', 'NUM', 'INTJ')


def forma(upos, marcas):
    """Etiqueta curta: a classe da palavra e, no verbo, tempo, modo e pessoa."""
    if upos not in ('VERB', 'AUX'):
        return 'NOUN' if upos == 'PROPN' else upos
    t = dict(p.split('=') for p in marcas.split('|') if '=' in p)
    if t.get('VerbForm') != 'Fin':
        return 'V' + t.get('VerbForm', '')
    return 'V' + t.get('Mood', '')[:3] + t.get('Tense', '') + (t.get('Person', '') if t.get('Person') == '1' else '')


class Gramatica:
    def __init__(self, tabela=None):
        self.tabela = tabela or {}

    @classmethod
    def treinar(cls, linhas, minimo=3):
        """`linhas`: texto no formato CoNLL-U. Guarda finais de palavra e só as palavras que fogem deles."""
        vistos = defaultdict(Counter)
        for linha in linhas:
            c = linha.split('\t')
            if len(c) > 5 and c[0].isdigit():
                p = palavras(c[1], igualar=False)
                if len(p) == 1 and not p[0].isdigit():
                    f = forma(c[3], c[5])
                    vistos['=' + p[0]][f] += 1
                    for n in range(1, FINAL + 1):
                        if len(p[0]) > n:
                            vistos[p[0][-n:]][f] += 1
        tabela = {}
        for chave in sorted(vistos, key=lambda k: (k[0] == '=', len(k), k)):
            conta = vistos[chave]
            if sum(conta.values()) >= (minimo if chave[0] == '=' else 5):
                f = min(conta, key=lambda k: (-conta[k], k))
                g = cls(tabela)
                antes = g.de(chave[1:]) if chave[0] == '=' else g.de('?' + chave[1:])
                if f != antes:
                    tabela[chave] = f
        return cls(tabela)

    def de(self, palavra):
        if palavra[0].isdigit():
            return 'NUM'
        f = self.tabela.get('=' + palavra)
        for n in range(min(FINAL, len(palavra) - 1), 0, -1):
            f = f or self.tabela.get(palavra[-n:])
        return f or 'NOUN'


class Pesos:
    """Escolha entre alternativas: corrige os pesos quando a certa não vence com folga; média no fim."""

    def __init__(self, pesos=None):
        self.pesos = pesos or {}

    def nota(self, x):
        return sum(self.pesos.get(g, 0.0) * v for g, v in x.items()) / math.sqrt(len(x) or 1)

    @classmethod
    def treinar(cls, itens, voltas=10, aprendizes=5, folga=1.0):
        """`itens`: [(lista de traços por alternativa, índice da certa)]"""
        final = Counter()
        for k in range(aprendizes):
            pesos, soma, passo, sorteio = Counter(), Counter(), 1, random.Random(k)
            ordem = list(range(len(itens)))
            for _ in range(voltas):
                sorteio.shuffle(ordem)
                for i in ordem:
                    xs, certa = itens[i]
                    m = cls(pesos)
                    notas = [m.nota(x) for x in xs]
                    rival = max((j for j in range(len(xs)) if j != certa), key=lambda j: (notas[j], -j))
                    if notas[certa] - notas[rival] < folga:
                        for j, s in ((certa, 1.0), (rival, -1.0)):
                            for g, v in xs[j].items():
                                d = s * v / math.sqrt(len(xs[j]))
                                pesos[g] += d
                                soma[g] += passo * d
                    passo += 1
            for g, v in pesos.items():
                final[g] += (v - soma[g] / passo) / aprendizes
        return cls({g: round(v, 3) for g, v in final.items() if abs(v) >= .001})


def citado(texto):
    """O trecho entre aspas, quando a alternativa aponta uma parte de um relato."""
    m = re.search(r'"([^"]+)"', texto)
    return m[1] if m else texto


class Aluna:
    def __init__(self, gramatica):
        self.gramatica = gramatica
        self.ideia, self.pedido, self.escolha, self.limite = Pesos(), Pesos(), Pesos(), [0.0, 0.0]

    # traços ------------------------------------------------------------------
    def _formas(self, ps):
        return [p if len(p) <= 3 or self.gramatica.de(p) in DE_FUNCAO else self.gramatica.de(p) for p in ps]

    def tracos_frase(self, frase):
        ps = palavras(frase)
        fs = self._formas(ps)
        x = {'w' + p for p in ps} | {'p' + p[:5] for p in ps}
        x.update('g' + self.gramatica.de(p) for p in ps)
        x.update('b' + a + ' ' + b for a, b in zip(['^'] + fs, fs + ['$']))
        return {g: 1.0 for g in sorted(x)}

    def percebido(self, frase):
        """Positivo: parece percebido. Negativo: parece concluído."""
        return self.ideia.nota(self.tracos_frase(frase))

    def tracos_opcoes(self, pergunta, opcoes):
        q = palavras(pergunta)
        cq = {p[:5] for p in q if self.gramatica.de(p) not in DE_FUNCAO}
        ps = [palavras(o) for o in opcoes]
        ideia = [self.percebido(citado(o)) for o in opcoes]
        meio = sum(ideia) / len(ideia)
        cont = [[p[:5] for p in o if self.gramatica.de(p) not in DE_FUNCAO] for o in ps]
        todas = Counter(p for c in cont for p in set(c))
        saida = []
        for o, i, c in zip(ps, ideia, cont):
            x = {'w' + p: 1.0 for p in o}
            x.update({'g' + self.gramatica.de(p): 1.0 for p in o})
            d = math.tanh(i - meio) * 2
            x['percebido'] = d
            for p in sorted({p[:5] for p in q} | {'A' + ' '.join(q[:2])}):
                x['percebido|' + p] = d
            n = len(c) or 1
            x['caso'] = 2 * sum(p in cq for p in c) / n
            x['novo'] = 2 * sum(p not in cq and todas[p] == 1 for p in c) / n
            x['comum'] = 2 * sum(todas[p] > 1 for p in c) / n
            saida.append(x)
        return saida

    # treino ------------------------------------------------------------------
    def estudar_ideia(self, frases):
        """`frases`: [(texto, True se percebido)]"""
        itens = []
        for f, percebida in frases:
            x = self.tracos_frase(f)
            itens.append(([x, {g: -v for g, v in x.items()}], 0 if percebida else 1))
        self.ideia = Pesos.treinar(itens)

    @staticmethod
    def _tracos_pedido(pergunta):
        """Um conjunto de traços por tipo de pedido. Vale a última pergunta; o caso contado antes fica de fora."""
        partes = [p for p in re.split(r'(?<=[.!?])\s+', re.sub(r'"[^"]*"', '', pergunta)) if p.strip()]
        ps = palavras(partes[-1]) if partes else []
        x = ['w' + p for p in ps] + ['p' + p[:5] for p in ps] + ['b' + a + ' ' + b for a, b in zip(ps, ps[1:])]
        return [{t + g: 1.0 for g in sorted(set(x) | {'sempre'})} for t in 'pcn']

    def estudar_pedidos(self, pedidos):
        """`pedidos`: [(pergunta, 'p', 'c' ou 'n')]"""
        self.pedido = Pesos.treinar([(self._tracos_pedido(q), 'pcn'.index(t)) for q, t in pedidos])

    def quer(self, pergunta):
        notas = [self.pedido.nota(x) for x in self._tracos_pedido(pergunta)]
        return 'pcn'[max(range(3), key=lambda j: (notas[j], j))]

    def estudar_questoes(self, questoes, **k):
        """`questoes`: [(pergunta, alternativas, índice da certa)]"""
        self.escolha = Pesos.treinar([(self.tracos_opcoes(q, o), c) for q, o, c in questoes], **k)

    # respostas ---------------------------------------------------------------
    def responder(self, pergunta, opcoes, aula=None):
        """(índice, folga sobre a segunda, sabe). `aula`: um `teia1220.Estudante` que leu a aula, se houver."""
        quer = self.quer(pergunta)
        if quer != 'n':
            sinal = 1 if quer == 'p' else -1
            return self._melhor([sinal * self.percebido(citado(o)) for o in opcoes], 0)
        notas = [self.escolha.nota(x) for x in self.tracos_opcoes(pergunta, opcoes)]
        if aula:
            notas = [n + APOIO * sum(p) for n, p in zip(notas, aula.pistas(pergunta, opcoes))]
        return self._melhor(notas, 1)

    def classificar(self, frase, rotulos):
        """Escolhe o rótulo cuja ideia combina com a da frase; a ideia do rótulo sai do nome dele."""
        r = [self.percebido(x) for x in rotulos]
        meio, f = sum(r) / len(r), self.percebido(frase)
        return self._melhor([f * (1 if x > meio else -1) for x in r], 0)

    def _melhor(self, notas, qual):
        ordem = sorted(range(len(notas)), key=lambda j: (-notas[j], j))
        folga = notas[ordem[0]] - notas[ordem[1]]
        return ordem[0], folga, folga > self.limite[qual]

    # arquivo -----------------------------------------------------------------
    def salvar(self, caminho):
        dados = json.dumps([self.gramatica.tabela, self.ideia.pesos, self.pedido.pesos, self.escolha.pesos, self.limite],
                           ensure_ascii=False, separators=(',', ':'), sort_keys=True)
        with open(caminho, 'wb') as arq, gzip.GzipFile(fileobj=arq, mode='wb', mtime=0, filename='') as g:
            g.write(dados.encode('utf-8'))

    @classmethod
    def abrir(cls, caminho):
        with gzip.open(caminho, 'rt', encoding='utf-8') as arq:
            tabela, ideia, pedido, escolha, limite = json.load(arq)
        m = cls(Gramatica(tabela))
        m.ideia, m.pedido, m.escolha, m.limite = Pesos(ideia), Pesos(pedido), Pesos(escolha), limite
        return m
