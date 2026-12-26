"""v125 — a TEIA sugere outra causa só quando ela combina com o que foi percebido, e escreve mais limpo.

Muda duas coisas na v124 (`teia1240.py`):
1. cada causa tem SINAIS FORTES e sinais que ajudam. Sem um sinal forte no que foi percebido, a TEIA diz
   que não sabe. "não" perto da palavra faz parte do sinal ("não recebi" é diferente de "recebi"). Causa que
   repete o que já foi dito fica de fora;
2. antes de escrever, tira começos soltos ("como já disse", "pena que") e junta o pedaço que continua o anterior.
"""
from collections import Counter, defaultdict
import re

from teia1200 import palavras
from teia1240 import MARCAS, MARCA_QUE, SEM_VERBO, LIGA, Escritora, partir as partir_v124

AJUDA = 0.5        # quanto vale um sinal que só ajuda
NEGA = ('nao', 'nem', 'nada', 'nunca', 'sem')
ALCANCE = 3        # palavras entre o "não" e o que ele nega
SOLTOS = r'^(?:(?:como já disse(?: anteriormente)?|como disse|quando chegou|pena que|a única coisa(?: chata)? é que|só acho que|gente|até|olha|bom)\b[\s,]*)+'
CONTINUA = r'^(?:que|o que|onde|e|para)\b'
RAIZ = 8
FINAL_CERTO = 0.8     # um final só vira regra se der certo em 80% dos verbos da tabela


def _plano(palavra):
    ps = palavras(palavra, igualar=False)
    return ps[0] if ps else ''


def sinal(texto):
    """'não_recebi' -> ('n', 'recebi'); 'amassada' -> ('', 'amassa')"""
    if '_' in texto:
        a, b = texto.split('_')
        return ('n' if _plano(a) in NEGA else _plano(a)[:RAIZ], _plano(b)[:RAIZ])
    return ('', _plano(texto)[:RAIZ])


def ler_causas(texto):
    saida = []
    for linha in texto.splitlines():
        if linha.strip() and linha[0] != '#':
            sinais, causa, teste = (p.strip() for p in linha.split('|'))
            fortes, fracos = (sorted({sinal(x) for x in p.split()} - {('', '')}) for p in sinais.split(';'))
            saida.append([[list(x) for x in fortes], [list(x) for x in fracos], causa, teste])
    return saida


def sinais_do_texto(textos):
    achados = set()
    for t in textos:
        ps = palavras(t, igualar=False)
        for i, p in enumerate(ps):
            achados.add(('', p[:RAIZ]))
            if any(q in NEGA for q in ps[max(0, i - ALCANCE):i]):
                achados.add(('n', p[:RAIZ]))
            if i:
                achados.add((ps[i - 1][:RAIZ], p[:RAIZ]))
    return achados


def partir(texto):
    saida = []
    for p in partir_v124(texto):
        if saida and re.match(CONTINUA, p, re.I) and not re.search(r'\b(?:%s)\b' % MARCAS, p, re.I) \
                and not re.search(r'\b(?:%s)\b' % MARCAS, saida[-1], re.I):
            saida[-1] += ' ' + p
        else:
            saida.append(p)
    return saida


class Escritora2(Escritora):
    partir = staticmethod(partir)

    def __init__(self, aluna, verbos, causas):
        super().__init__(aluna, verbos, causas)
        conta = defaultdict(Counter)
        for eu, voce in verbos.items():
            if len(eu) > 4 and eu[:-2] == voce[:len(eu) - 2]:
                conta[eu[-2:]][voce[len(eu) - 2:]] += 1
        self.finais = {}  # aprendido da tabela: "ei" vira "ou" (testei, testou)
        for fim, c in conta.items():
            novo, n = min(c.items(), key=lambda x: (-x[1], x[0]))
            if n >= 5 and n >= FINAL_CERTO * sum(c.values()):
                self.finais[fim] = novo

    def verbo_voce(self, p):
        if p in self.verbos:
            return self.verbos[p]
        return p[:-2] + self.finais[p[-2:]] if len(p) > 3 and p[-2:] in self.finais else None

    def limpar(self, pedaco):
        p = re.sub(LIGA, '', pedaco.strip(), flags=re.I)
        p = re.sub(SOLTOS, '', p, flags=re.I)
        p = re.sub(r'^que\s+(?=que\b)|^(?:que|onde)\s+', '', re.sub(LIGA, '', p, flags=re.I), flags=re.I)
        return self.para_voce(re.sub(r'\s+(?:eu|me|você|gente)$', '', p, flags=re.I))

    def _tem_verbo_cedo(self, p):
        """"que" só fica bem quando há verbo com sujeito ou sozinho; "microfone baixo a voz sai..." vira citação."""
        return self._verbo(p) and not re.match(r'(?:\w+ado|\w+ido|\w+mente|como|quando|se)\b', p)

    def parte_percebida(self, pedacos):
        limpos = [p for p in map(self.limpar, pedacos) if any(len(x) > 3 for x in palavras(p))]
        if not limpos:
            return 'O relato não diz o que você percebeu.'
        com = [p for p in limpos if self._tem_verbo_cedo(p)]
        sem = [p for p in limpos if p not in com]
        if not com:
            return 'Você percebeu: ' + '; '.join(sem) + '.'
        return 'Você percebeu ' + ' e '.join('que ' + p for p in com) + ('; e também: ' + '; '.join(sem) if sem else '') + '.'

    def parte_concluida(self, pedaco):
        p = re.sub(LIGA, '', pedaco, flags=re.I)
        p = re.sub(r'\b(?:(?:me|eu) )?(?:%s)\s+(?:é porque )?' % MARCA_QUE, '', p, flags=re.I)
        p = self.limpar(p)
        if re.match(SEM_VERBO, p) or re.match(r'(?:devido|proveniente|decorrente)', p):
            p = 'foi ' + re.sub(r'^(?:decorrentes?|provenientes?)\s+d', 'por causa d', p)
        return f'Daí você concluiu que {p}, mas isso você não viu.'

    def outra(self, percebidos, concluido):
        vistos, ditos = sinais_do_texto(percebidos), sinais_do_texto([concluido])
        g = self.aluna.gramatica
        falados = {p[:5] for t in [*percebidos, concluido] for p in palavras(t, igualar=False) if len(p) > 4 and g.de(p) in ('NOUN', 'ADJ')}
        concluidos = {p[:4] for p in palavras(concluido, igualar=False) if len(p) > 3}
        melhor = None
        for k, (fortes, fracos, causa, _) in enumerate(self.causas):
            f = sum(tuple(s) in vistos for s in fortes)
            if not f:
                continue
            nota = f + AJUDA * sum(tuple(s) in vistos | ditos for s in fracos)
            nota -= 2 * sum(p[:4] in concluidos for p in palavras(causa, igualar=False) if len(p) > 4)
            nota -= 2 * sum(p[:5] in falados for p in palavras(causa, igualar=False) if len(p) > 4 and g.de(p) in ('NOUN', 'ADJ'))
            if nota > 0 and (melhor is None or nota > melhor[0]):
                melhor = (nota, k)
        return self.causas[melhor[1]][2:] if melhor else None
