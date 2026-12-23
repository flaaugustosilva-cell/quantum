"""v116 — a TEIA aprende com pedidos escritos por pessoas e melhora sozinha, em computador fraco.

Estrutura: cada frase vira um conjunto de traços lidos direto do texto, sem tokens nem vocabulário
pronto: palavras, pares de palavras vizinhas e pedaços de letras. Cada traço tem um peso por intenção,
aprendido por correção de erro: quando a intenção certa não vence a melhor rival com FOLGA, os pesos
dos traços da frase sobem para a certa e descem para a rival. O modelo final é a média dos pesos ao
longo do treino, que erra menos que o último. A distância entre as duas primeiras intenções diz o
quanto a TEIA tem certeza; abaixo do limite aprendido, a resposta é "não sei" (None).

Ciclo autônomo (`Ciclo`): a TEIA parte de uma receita, propõe mudanças nela, treina cada uma, mede na
validação e só fica com a mudança que melhora com folga mínima, dentro do orçamento de tamanho.
Quando nenhuma mudança sozinha ajuda, tenta duas juntas, entre as mais promissoras. Para quando
nada melhora. O teste final nunca entra no ciclo.
Só biblioteca padrão do Python; nada de rede.
"""
from collections import defaultdict
import gzip
import json
import math
from pathlib import Path
import random
import re

ABERTOS = Path(__file__).resolve().parent / 'textos_publicos' / 'massive-pt-PT.tsv.gz'
RECEITA = {'palavras': True, 'pares': False, 'pulos': False, 'pedacos': [], 'inicio': 0,
           'folga': 1.0, 'voltas': 6, 'corte': 0.0}
MARCA = re.compile(r'\[[^:\]]+ : ([^\]]*)\]')


def ler_abertos(divisao, caminho=ABERTOS):
    """[(frase, intenção)] de uma divisão oficial ('train', 'dev' ou 'test')."""
    saida = []
    with gzip.open(caminho, 'rt', encoding='utf-8') as arq:
        for linha in arq:
            parte, intencao, frase = linha.rstrip('\n').split('\t')
            if parte == divisao:
                saida.append((MARCA.sub(r'\1', frase), intencao))
    return saida


def tracos(frase, receita):
    """Os traços da frase, em ordem fixa (para o resultado não depender do processo)."""
    ps = re.sub(r'[.,;:!?"]+(?=\s|$)', '', frase.lower()).split()
    r = set()
    if receita['palavras']:
        r.update('w' + p for p in ps)
    if receita['pares']:
        r.update('b' + a + ' ' + b for a, b in zip(['^'] + ps, ps + ['$']))
    if receita['pulos']:
        r.update('s' + a + ' ' + b for i, a in enumerate(ps) for b in ps[i + 2:i + 4])
    if receita['inicio']:
        r.update('p' + p[:receita['inicio']] for p in ps)
    texto = ' ' + ' '.join(ps) + ' '
    for n in receita['pedacos']:
        r.update(str(n) + texto[i:i + n] for i in range(len(texto) - n + 1))
    return sorted(r)


class Modelo:
    """`Modelo(pares, receita)`; `decidir(frase)` devolve (intenção, certeza)."""

    def __init__(self, pares, receita=RECEITA, semente=0):
        self.receita = dict(receita)
        self.limite = 0.0
        self.pesos = self._aprender([(tracos(f, self.receita), y) for f, y in pares], semente)

    def _aprender(self, exemplos, semente):
        pesos, soma, passo = {}, {}, 1
        ordem = list(range(len(exemplos)))
        sorteio = random.Random(semente)
        for _ in range(self.receita['voltas']):
            sorteio.shuffle(ordem)
            for i in ordem:
                x, y = exemplos[i]
                if x:
                    escala = 1 / math.sqrt(len(x))
                    notas = self._notas(x, pesos)
                    certa = notas.pop(y, 0.0)
                    rival = max(notas, key=lambda c: (notas[c], c), default=None)
                    if (certa - notas.get(rival, 0.0)) * escala < self.receita['folga']:
                        for classe, d in ((y, escala), (rival, -escala)):
                            if classe is None:
                                continue
                            for g in x:
                                p, s = pesos.setdefault(g, {}), soma.setdefault(g, {})
                                p[classe] = p.get(classe, 0.0) + d
                                s[classe] = s.get(classe, 0.0) + passo * d
                passo += 1
        final = {}
        for g, p in pesos.items():
            media = {c: v - soma[g][c] / passo for c, v in p.items()}
            media = {c: round(v, 3) for c, v in media.items() if abs(v) > self.receita['corte']}
            if media:
                final[g] = media
        return final

    @staticmethod
    def _notas(x, pesos):
        notas = defaultdict(float)
        for g in x:
            p = pesos.get(g)
            if p:
                for c, v in p.items():
                    notas[c] += v
        return notas

    def decidir(self, frase):
        x = tracos(frase, self.receita)
        notas = self._notas(x, self.pesos)
        if not notas:
            return None, 0.0
        topo = sorted(notas.items(), key=lambda k: (-k[1], k[0]))[:2]
        segundo = topo[1][1] if len(topo) > 1 else 0.0
        return topo[0][0], (topo[0][1] - segundo) / math.sqrt(len(x))

    def interpretar(self, frase):
        """A intenção, ou None ("não sei") quando a certeza não passa do limite aprendido."""
        y, certeza = self.decidir(frase)
        return y if certeza > self.limite else None

    def calibrar(self, pares, erro):
        """Aprende o limite de certeza: o menor em que, na validação, só `erro` das respostas falham."""
        r = sorted(((self.decidir(f), y) for f, y in pares), key=lambda k: -k[0][1])
        self.limite, falhas = math.inf, 0
        for i, ((dita, certeza), y) in enumerate(r, 1):
            falhas += dita != y
            seguinte = r[i][0][1] if i < len(r) else -1.0
            if falhas <= erro * i and seguinte < certeza:
                self.limite = seguinte
        return self.limite

    def tamanho(self):
        return sum(map(len, self.pesos.values()))

    def salvar(self, caminho):
        dados = json.dumps([self.receita, self.limite, self.pesos], ensure_ascii=False, separators=(',', ':'))
        with open(caminho, 'wb') as arq, gzip.GzipFile(fileobj=arq, mode='wb', mtime=0, filename='') as g:
            g.write(dados.encode('utf-8'))

    @classmethod
    def abrir(cls, caminho):
        m = cls.__new__(cls)
        with gzip.open(caminho, 'rt', encoding='utf-8') as arq:
            m.receita, m.limite, m.pesos = json.load(arq)
        return m


def propostas(receita):
    """Uma mudança de cada vez na receita atual."""
    r = receita
    saida = [dict(r, **{k: not r[k]}) for k in ('palavras', 'pares', 'pulos')]
    for n in (3, 4, 5):
        novo = [p for p in r['pedacos'] if p != n] if n in r['pedacos'] else sorted(r['pedacos'] + [n])
        saida.append(dict(r, pedacos=novo))
    saida += [dict(r, inicio=n) for n in (0, 4, 5) if n != r['inicio']]
    saida += [dict(r, folga=r['folga'] * f) for f in (.5, 2.0)]
    saida += [dict(r, voltas=v) for v in (r['voltas'] // 2, r['voltas'] * 2) if 3 <= v <= 12]
    saida += [dict(r, corte=c) for c in (0.0, .05, .1, .2) if c != r['corte']]
    return [s for s in saida if s['palavras'] or s['pares'] or s['pedacos']]


class Ciclo:
    """Treina, se avalia e guarda só o que melhora. `mapa` permite avaliar propostas em paralelo."""

    def __init__(self, treino, validacao, receita=RECEITA, maximo_pesos=400000, mapa=map):
        self.treino, self.validacao, self.mapa = treino, validacao, mapa
        self.maximo = maximo_pesos
        self.receita, self.historico, self.vistas = dict(receita), [], {}

    def medir(self, receita):
        m = Modelo(self.treino, receita)
        return [m.decidir(f)[0] == y for f, y in self.validacao], m.tamanho()

    def _avaliar(self, receitas):
        novas = [r for r in receitas if json.dumps(r) not in self.vistas]
        for r, medida in zip(novas, self.mapa(self.medir, novas)):
            self.vistas[json.dumps(r)] = medida
        return [(r, *self.vistas[json.dumps(r)]) for r in receitas]

    @staticmethod
    def ganho(antes, depois):
        """Quantos desvios-padrão a melhora vale, contando só as frases em que as duas diferem."""
        mais = sum(d and not a for a, d in zip(antes, depois))
        menos = sum(a and not d for a, d in zip(antes, depois))
        return (mais - menos) / math.sqrt(mais + menos) if mais + menos else 0.0

    def _candidatas(self, receitas, acertos):
        """Da melhor para a pior, só as que cabem no orçamento: (ganho, -pesos, texto, receita, acertos)."""
        medidas = [(self.ganho(acertos, a), -t, json.dumps(r), r, a)
                   for r, a, t in self._avaliar(receitas) if t <= self.maximo]
        return sorted(medidas, key=lambda m: m[:3], reverse=True)

    def rodar(self, rodadas=8, minimo=1.0, promissoras=5):
        (_, acertos, tamanho), = self._avaliar([self.receita])
        self.historico.append(dict(rodada=0, receita=self.receita, acertos=sum(acertos), pesos=tamanho))
        for n in range(1, rodadas + 1):
            medidas = self._candidatas(propostas(self.receita), acertos)
            if not medidas or medidas[0][0] <= minimo:
                atual = self.receita
                mudancas = [{k: v for k, v in m[3].items() if v != atual[k]} for m in medidas[:promissoras]]
                duplas = [{**atual, **a, **b} for i, a in enumerate(mudancas) for b in mudancas[i + 1:]
                          if not a.keys() & b.keys()]
                medidas = sorted(medidas + self._candidatas(duplas, acertos), key=lambda m: m[:3], reverse=True)
            melhor, motivo = next((m for m in medidas if m[0] > minimo), None), 'acerta mais'
            if melhor is None:  # nenhuma melhora: aceita uma pelo menos 20% menor que não piore
                menores = [m for m in medidas if m[0] >= 0 and -m[1] <= .8 * tamanho]
                melhor, motivo = max(menores, key=lambda m: m[1:3], default=None), 'mais leve sem piorar'
            if melhor is None:
                break
            ganho, menos_pesos, _, self.receita, acertos = melhor
            tamanho = -menos_pesos
            self.historico.append(dict(rodada=n, receita=self.receita, acertos=sum(acertos), pesos=tamanho,
                                       ganho=round(ganho, 2), motivo=motivo))
        return self.receita
