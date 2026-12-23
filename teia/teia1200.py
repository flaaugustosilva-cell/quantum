"""v120 — a TEIA aprende o português do Flavio com poucas centenas de frases dele.

A v116 aprende bem com 11.514 pedidos, mas só olha quais palavras aparecem. Com poucas frases é preciso
aproveitar melhor cada uma. Aqui a frase vira traços de três tipos, sempre lidos do texto, sem tokens:
o que ela diz (palavras, começos e finais de palavra), como ela abre (primeiras palavras, com a cortesia de lado)
e como ela é (pergunta ou não, tamanho). A escrita de conversa ("vc", "pq", "tá") é igualada antes.
O aprendizado é o da v116: pesos corrigidos quando a resposta certa não vence com folga, e média no fim;
vários aprendizes, com ordens de treino diferentes, somam os votos, porque com poucas frases a ordem pesa.
A esses pesos soma-se uma parte de uma contagem (Bayes complementar), que aproveita o traço visto só uma ou
duas vezes, quando a correção de erro ainda não o ajustou.
As frases dele nunca ficam neste repositório. Só biblioteca padrão, sem rede.
"""
from collections import Counter
import math
import re
import unicodedata

import teia1160

TIPOS = ('perguntar', 'trabalho', 'criar', 'mudar', 'seguir', 'contar')
RECEITA = {'palavras': True, 'inicio': 4, 'abertura': 3, 'forma': True, 'fim': 3, 'pares': False, 'igualar': True,
           'folga': 1.0, 'voltas': 6, 'aprendizes': 5,
           'raras': .3}
# Segundo candidato: escolhida por validação cruzada nas 1.283 frases de treino.
RECEITA2 = dict(RECEITA, inicio=5, raras=.6)
CONVERSA = {'vc': 'voce', 'vcs': 'voces', 'ce': 'voce', 'pq': 'porque', 'q': 'que', 'oq': 'o que', 'oque': 'o que',
            'ta': 'esta', 'to': 'estou', 'tou': 'estou', 'tava': 'estava', 'tao': 'estao', 'pra': 'para',
            'pro': 'para o', 'pras': 'para as', 'pros': 'para os', 'ne': 'nao e', 'tb': 'tambem', 'tbm': 'tambem',
            'n': 'nao', 'num': 'em um', 'numa': 'em uma', 'blz': 'beleza', 'hj': 'hoje', 'msm': 'mesmo'}
CORTESIA = {'agora', 'entao', 'mas', 'e', 'sim', 'nao', 'por', 'favor', 'oi', 'ola', 'bom', 'boa', 'dia', 'tarde',
            'noite', 'eu', 'tambem', 'ok', 'certo', 'la', 'antes', 'disso', 'na', 'verdade'}


def palavras(frase, igualar=True):
    plano = unicodedata.normalize('NFD', frase.lower())
    ps = re.findall(r'[a-z0-9]+', ''.join(c for c in plano if not unicodedata.combining(c)))
    return ' '.join(CONVERSA.get(p, p) for p in ps).split() if igualar else ps


def tracos(frase, r):
    ps = palavras(frase, r['igualar'])
    x = {'w' + p for p in ps} if r['palavras'] else set()
    if r['inicio']:
        x.update('p' + p[:r['inicio']] for p in ps)
    if r['fim']:
        x.update('f' + p[-r['fim']:] for p in ps if len(p) > 4)
    if r['pares']:
        x.update('b' + a + ' ' + b for a, b in zip(ps, ps[1:]))
    if r['abertura']:
        abre = ps[:]
        while len(abre) > 1 and abre[0] in CORTESIA:
            abre.pop(0)
        x.update('a%d%s' % (i, p) for i, p in enumerate(abre[:r['abertura']]))
        x.add('A' + ' '.join(ps[:2]))
        x.add('T' + abre[0][-2:] if abre else 'T')
    if r['forma']:
        x.add('?' if '?' in frase else '.')
        x.add('n%d' % min(5, int(math.log2(len(ps) + 1))))
        x.add('sempre')
    return sorted(x)


def contagem(exemplos, suave=.5):
    """Bayes complementar em forma de pesos: quanto cada traço é raro nos outros tipos."""
    vezes, total = {}, Counter()
    for x, y in exemplos:
        for g in x:
            vezes.setdefault(g, Counter())[y] += 1
        total[y] += len(x)
    tudo, tipos, saida = sum(total.values()), sorted(total), {}
    for g, c in vezes.items():
        n = sum(c.values())
        p = {y: -math.log((n - c[y] + suave) / (tudo - total[y] + suave * len(vezes))) for y in tipos}
        meio = sum(p.values()) / len(tipos)
        saida[g] = {y: round(v - meio, 3) for y, v in p.items()}
    return saida


class Modelo(teia1160.Modelo):
    """Igual ao da v116 por fora: `decidir`, `interpretar`, `calibrar`, `salvar`, `abrir`."""

    def __init__(self, pares, receita=RECEITA, semente=0):
        self.receita = dict(receita, corte=0.0)
        self.limite = 0.0
        exemplos = [(tracos(f, self.receita), y) for f, y in pares]
        self.pesos = {}
        for k in range(self.receita['aprendizes']):
            for g, p in self._aprender(exemplos, 1000 * semente + k).items():
                soma = self.pesos.setdefault(g, {})
                for c, v in p.items():
                    soma[c] = soma.get(c, 0.0) + v / self.receita['aprendizes']
        if self.receita['raras']:
            for g, p in contagem(exemplos).items():
                soma = self.pesos.setdefault(g, {})
                for c, v in p.items():
                    soma[c] = soma.get(c, 0.0) + self.receita['raras'] * v

    def decidir(self, frase):
        x = tracos(frase, self.receita)
        notas = self._notas(x, self.pesos)
        if not notas:
            return None, 0.0
        topo = sorted(notas.items(), key=lambda k: (-k[1], k[0]))[:2]
        return topo[0][0], (topo[0][1] - (topo[1][1] if len(topo) > 1 else 0.0)) / math.sqrt(len(x))


def treinar(pares, erro=.10, receita=RECEITA, partes=8):
    """Treina com todas as frases e aprende o limite do "não sei" sem gastar nenhuma: cada frase é
    conferida por um modelo que não a viu. O limite é o menor em que só `erro` das respostas falham."""
    conferidas = []
    for k in range(partes):
        m = Modelo([p for i, p in enumerate(pares) if i % partes != k], receita)
        for f, y in pares[k::partes]:
            dita, certeza = m.decidir(f)
            conferidas.append((certeza, dita == y))
    conferidas.sort(key=lambda c: (-c[0], c[1]))
    modelo, falhas = Modelo(pares, receita), 0
    modelo.limite = math.inf
    for i, (certeza, certa) in enumerate(conferidas, 1):
        falhas += not certa
        seguinte = conferidas[i][0] if i < len(conferidas) else -1.0
        if falhas <= erro * i and seguinte < certeza:
            modelo.limite = seguinte
    return modelo
