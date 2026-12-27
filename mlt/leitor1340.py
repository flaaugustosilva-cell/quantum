"""v134 — perguntas abertas: diferença entre dois termos, "como se chama...?", por quê, exemplos.

A TEIA não escreve a resposta: mostra o trecho da aula que trata da pergunta, ou fica calada.
1. "Qual a diferença entre observar e interpretar?": acha a explicação de cada termo, mesmo escrito de outra forma, e mostra as duas.
2. Outra pergunta: a regra simples separa 12 textos, os pesos aprendidos escolhem um e dizem a chance de ele tratar da pergunta.
   O que mais pesa contra é a palavra rara da pergunta que não está no texto: ela mostra que o assunto é outro.
"""
import math
import re

from .leitor1310 import LISOS, Trecho, liso, raiz

MINIMO, MINIMO_NOME = .35, .15      # a chance mínima para falar; a segunda, quando ela procura só entre os termos explicados
ENTRE = re.compile(r'\b(?:diferenca (?:que ha |que existe )?entre|o que (?:separa|distingue|diferencia)|difere|diferencia[rs]?|distingu\w+)\s+'
                   r'(?:(?:o|a|os|as|um|uma)\s+)?(\w+(?: \w+){0,3}?)\s+(?:e|de|do|da|dum|duma)\s+(?:(?:o|a|os|as|um|uma|de um|de uma)\s+)?(\w+(?: \w+){0,2})\s*$')
COMO_CHAMA = re.compile(r'\b(?:como|qual)(?: e que)?(?: se)? (?:chama\w*|e o nome)\b|\bqual (?:dess[ae]s|deless?|delas) \w+')
JEITO = frozenset(raiz(liso(p)) for p in '''
    explica explicar explique mostra mostre mostrar lembra lembrar quero queria preciso entender saber dizer diz fala falar conta aula aulas
    caderno unidade trecho exemplo exemplos pergunta agora favor teia quantum realmente mesmo coisa chama chamam nome diferenca voce'''.split())
QUE = ('porque', 'como', 'quem', 'qual', 'quando', 'onde', 'quanto')


def _parente(a, b):
    """"observar" e "observação": o mesmo começo, comprido o bastante para não ser coincidência."""
    n = 0
    while n < min(len(a), len(b)) and a[n] == b[n]:
        n += 1
    return a == b or n >= max(5, min(len(a), len(b)) - 2) and n >= .55 * max(len(a), len(b))


def _que(q):
    ps = q.lisas
    if any(a == 'por' and b in ('que', 'q') for a, b in zip(ps, ps[1:])) or 'porque' in ps:
        return 'porque'
    return next((p for p in ps if p in QUE), 'que' if 'que' in ps else 'nada')


class Abertas:
    def __init__(self, biblioteca, pesos=None, certeza=None):
        """`biblioteca`: a da v133, já com os textos."""
        self.b, self.pesos, self.certeza = biblioteca, pesos or {}, certeza or {}
        self.lidos = {}

    def _lido(self, k):
        if k not in self.lidos:
            t = Trecho(self.b.titulos[k] + '. ' + self.b.textos[k][1])
            self.lidos[k] = t, set(zip(t.raizes, t.raizes[1:]))
        return self.lidos[k]

    def sinais(self, pergunta):
        """[(texto, sinais)] dos candidatos, do melhor para o pior pela regra simples."""
        q, b = Trecho(pergunta), self.b
        achados = b.simples(pergunta)
        if not achados:
            return []
        qs = self._assunto(q)
        if not qs:
            return []
        aqui = {r: b.raro(r) for r in qs}
        geral = {r: b.leitor.peso(r) for r in qs}
        ta, tg = sum(aqui.values()) or 1.0, sum(geral.values()) or 1.0
        proprio = {r: self._proprio(r) for r in qs}
        dois = [x for x in zip(q.raizes, q.raizes[1:]) if x[0] not in LISOS or x[1] not in LISOS]
        que, saida, topo = _que(q), [], achados[0][1]
        for lugar, (k, nota) in enumerate(achados):
            t, pares = self._lido(k)
            tem = [r for r in qs if r in t.conta]
            falta = [r for r in qs if r not in t.conta]
            menor = min(len(t.raizes), 400)
            s = {'nota': nota / ta, 'dif': (nota - topo) / ta, 'primeiro': float(lugar == 0),
                 'cob': sum(aqui[r] for r in tem) / ta, 'cob_geral': sum(geral[r] for r in tem) / tg,
                 'tem': min(len(tem), 6) / 6, 'falta_max': max((geral[r] for r in falta), default=0.0) / b.leitor.teto,
                 'tem_max': max((geral[r] for r in tem), default=0.0) / b.leitor.teto,
                 'proprio': sum(proprio[r] for r in tem) / 10, 'proprio_max': max((proprio[r] for r in tem), default=0.0) / 5,
                 'proprio_falta': sum(proprio[r] for r in falta) / 10,
                 'dois': sum(x in pares for x in dois) / max(1, len(dois)),
                 'curto': 1 / (1 + menor / 40), 'nomes': len(q.nomes & set(t.conta)) / len(q.nomes) if q.nomes else .5}
            ns = b.leitor.notas(b.leitor.sinais(q, b.textos[k][1]))
            s['frase'] = max(ns, default=0.0) / 10
            saida.append((k, s))
        melhor = max(s['frase'] for _, s in saida)
        for _, s in saida:
            s['frase_dif'] = s['frase'] - melhor
        return saida

    def _assunto(self, q):
        """As palavras da pergunta que dizem o assunto: sem "me explica", "eu quero saber", "no caderno"."""
        return [r for r in dict.fromkeys(q.raizes) if r not in LISOS and r not in JEITO and r not in self.b.moldura and r[0].isalnum()]

    def _proprio(self, r):
        """Quanto a palavra é destes textos: 0 se aparece neles tanto quanto em qualquer texto; 5 se é muito mais comum neles."""
        d = len(self.b.onde.get(r, ()))
        if not d:
            return 0.0
        return min(5.0, max(0.0, math.log(d / len(self.b.textos)) + self.b.leitor.peso(r)))

    def _iguais(self, a, b):
        """Parte das palavras do texto mais curto que também está no outro."""
        x, y = ({r for r in self._lido(k)[0].conta if r not in LISOS} for k in (a, b))
        return len(x & y) / max(1, min(len(x), len(y)))

    def nota(self, s):
        return sum(self.pesos.get(n, 0.0) * x for n, x in s.items())

    def escolher(self, lista, pergunta, iguais=None):
        """(texto, sinais da certeza) do melhor candidato."""
        ns = [self.nota(s) for _, s in lista]
        m = max(range(len(ns)), key=lambda i: (ns[i], -i))
        # Duas explicações da mesma coisa não disputam: somam.
        peso = [math.exp(n - ns[m]) for n in ns]
        parte = sum(p * (i == m or (iguais or self._iguais)(lista[i][0], lista[m][0]) >= .5) for i, p in enumerate(peso)) / sum(peso)
        k, s = lista[m]
        q = Trecho(pergunta)
        n = len(self._assunto(q))
        c = {x: s[x] for x in ('nota', 'cob', 'cob_geral', 'tem', 'falta_max', 'tem_max', 'dois', 'curto', 'nomes', 'frase', 'proprio', 'proprio_max', 'proprio_falta')}
        c.update({'parte': parte, 'um': 1.0, 'palavras': min(n, 10) / 10, 'poucas': float(n < 3), 'cob2': s['cob_geral'] ** 2,
                  'que_' + _que(q): 1.0, 'pergunta': float('?' in pergunta)})
        return k, c

    def chance(self, c):
        return 1 / (1 + math.exp(-sum(self.certeza.get(n, 0.0) * x for n, x in c.items())))

    def _termo(self, nome):
        """O texto que explica o termo, mesmo escrito de outra forma ("observar": Observação), ou None."""
        ps = [liso(p) for p in re.findall(r'\w+', nome)]
        achados = []
        for k, titulo in enumerate(self.b.titulos):
            ts = [liso(p) for p in re.findall(r'\w+', re.sub(r'\(.*?\)', '', titulo))]
            if len(ts) == len(ps) and all(map(_parente, ps, ts)):
                achados.append((ts != ps, k))
        return min(achados)[1] if achados else None

    def responder(self, pergunta):
        """[posições dos textos], ou None ("não sei"). São dois textos só na pergunta de diferença."""
        simples = ' '.join(liso(p) for p in re.findall(r'\w+', pergunta))
        m = ENTRE.search(simples)
        if m:
            dois = [self._termo(x) for x in m.groups()]
            return dois if None not in dois and dois[0] != dois[1] else None
        lista = self.sinais(pergunta)
        minimo = MINIMO
        if COMO_CHAMA.search(simples):
            lista, minimo = [x for x in lista if self.b.titulos[x[0]]], MINIMO_NOME
        if not lista:
            return None
        k, c = self.escolher(lista, pergunta)
        return [k] if self.fala(c, minimo) else None

    def fala(self, c, minimo=MINIMO):
        """Fala se a chance basta e pelo menos duas palavras do assunto estão no texto."""
        return c['tem'] > 1.5 / 6 and self.chance(c) >= minimo
