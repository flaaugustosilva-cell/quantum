"""v130 — a TEIA lê a situação como fatos e aprende a regra "o teste muda uma coisa só?" sobre eles.

Cada situação vira uma lista de fatos: de quem se fala (um grupo, o outro ou todos) e se o fato tem a ver com o
que a pergunta investiga. A regra (quantos fatos separam os grupos, quantos fogem da pergunta) é aprendida com
exercícios corrigidos, em poucos pesos. Sem tokens, sem rede.
"""
from collections import Counter
import math
import re

from teia1200 import palavras
import teia1230
import teia1290

NUMEROS = set('dois duas tres quatro cinco seis sete oito nove dez onze doze quinze vinte trinta quarenta cinquenta cem '
              'meia dobro metade'.split())
TODOS = re.compile(r'\b(as duas|os dois|ambos|ambas|cada|todos|todas|juntos|juntas|iguais|igual|mesm[oa]s?|parecid[oa]s?|'
                   r'gemeos|gemeas|sempre|nos dois|nas duas|para todos|de sempre|vizinh[oa]s|unic[oa]|seguid[oa]s|lado a lado|'
                   r'continua|se repetem|repetido|irmaos|comum|habitual)\b')
OUTRO = re.compile(r'\b(a outra|o outro|outra metade|outro grupo|as outras|os outros|os demais|as demais|a segunda|o segundo|'
                   r'na segunda|no segundo|depois)\b')
UM = re.compile(r'\b(uma|um|a primeira|o primeiro|na primeira|no primeiro|metade|antes|num deles|numa delas|apenas um|'
                r'apenas uma|so um|so uma|esse grupo|essa turma)\b')
DO_GRUPO = re.compile(r'^(e |mas |porem |ja |enquanto )?(junto com |tambem )?('
                      r'(n?[ao]s?|n?os|n?as) (\w+ )?(de|do|da|dos|das|que|sem|com|em)\b|'          # "a da janela", "as cinquenta sem"
                      r'(n?[ao]s?) \w+[aio]d[ao]s?\b|quem\b|n?ess[ae]s?\b|no dia\b|na semana\b|na vez\b)')
PARA_CADA_UM = re.compile(r'\bpara [ao]s? (de|do|da|dos|das|outr[ao]s?|que)\b|\bpara (um|uma)\b')
COM_ISSO = re.compile(r'^(e |mas |ja )?(com|sem|n[ao]s?|em|as?|aos?) (?!mesm|dois|duas|cada)\w+')
NAO_MUDA = re.compile(r'\bnao mud|\bpara (todos|todas|ambos|ambas)\b|\bvale(m)? para\b|\bsegue(m)? igual')
MAIS = re.compile(r'\b(diferentes?|distint[ao]s?|tambem|junto com|passou a|passam a|passa a|ganhou|ganha|estreou|trocou|troca|enquanto|mais|menos|ficou|so de|so)\b')


def _liso(t):
    return ' '.join(palavras(t))


class Leitor:
    def __init__(self, gramatica, vetores):
        self.aux = teia1290.Aluna(gramatica, vetores)

    def fatos(self, situacao, pergunta):
        """[(frase nº, quem: 'um' | 'outro' | 'grupo' | 'todos' | '', liga: 0 a 1, texto)]"""
        q = {p[:5] for p in self.aux._conteudo(pergunta)}
        saida = []
        for n, frase in enumerate(f for f in re.split(r'(?<=[.!?])\s+', situacao) if f.strip()):
            for parte in re.split(r';|, (?=mas |e [oa]s? |[oa]s? |quem |um |uma |apenas |s[óo] )|(?<=\w) e (?=[oa] outr|outr|[oa]s? d[aeo]|[oa] segund)', frase):
                t = _liso(parte)
                if not t:
                    continue
                if NAO_MUDA.search(t):
                    quem = 'todos'
                elif DO_GRUPO.match(t) or PARA_CADA_UM.search(t):
                    quem = 'grupo'
                elif OUTRO.search(t):
                    quem = 'outro'
                elif TODOS.search(t):
                    quem = 'todos'
                elif UM.search(t):
                    quem = 'um'
                else:
                    quem = ''
                c = [p[:5] for p in self.aux._conteudo(parte)]
                liga = sum(p in q for p in c) / (len(c) or 1)
                saida.append((n, quem, liga, t))
        return saida

    def resumo(self, situacao, pergunta):
        """Os poucos números sobre os quais a regra é aprendida."""
        fs = self.fatos(situacao, pergunta)
        separa = [f for f in fs if f[1] in ('um', 'outro', 'grupo')]
        t = _liso(situacao)
        ps = t.split()
        meus = [f for f in fs if f[1] != 'todos']
        soltas = [{p[:5] for p in self.aux._conteudo(f[3])} - {p[:5] for p in self.aux._conteudo(pergunta)} for f in meus]
        vezes = Counter(p for c in soltas for p in c)
        sobra = [sum(vezes[p] == 1 for p in c) for c in soltas]
        medida = [f for f in meus if any(p in NUMEROS or p.isdigit() for p in f[3].split())]
        depois = [f for f in separa if f[0] > min((g[0] for g in separa), default=0)]
        x = {
            'separa': len(separa), 'todos': sum(f[1] == 'todos' for f in fs),
            'grupo': sum(f[1] == 'grupo' for f in fs), 'outro': sum(f[1] == 'outro' for f in fs),
            'solto': sum(f[2] == 0 for f in separa), 'solto_grupo': sum(f[2] == 0 and f[1] == 'grupo' for f in fs),
            'frases_que_separam': len({f[0] for f in separa}), 'depois': len(depois),
            'depois_solto': sum(f[2] == 0 for f in depois),
            'grupo_depois': sum(f[1] == 'grupo' and f[0] > 0 for f in fs),
            'sobra': sum(sobra), 'segunda_sobra': sorted(sobra)[-2] if len(sobra) > 1 else 0,
            'sobra_no_fim': sum(n for n, f in zip(sobra, meus) if f[0] > 0),
            'medidas': 1.0 * (len(medida) > 1), 'com_isso': sum(bool(COM_ISSO.match(f[3])) and f[0] > 0 for f in fs),
            'nao_muda': 1.0 * bool(NAO_MUDA.search(t)),
            'fim_separa': 1.0 * (bool(fs) and fs[-1][1] in ('outro', 'grupo')),
            'fim_grupo': 1.0 * (bool(fs) and fs[-1][1] == 'grupo'),
            'mudou': len(MAIS.findall(t)), 'iguais': len(TODOS.findall(t)),
            'numeros': sum(p in NUMEROS or p.isdigit() for p in ps), 'mas': 1.0 * (' mas ' in t),
            'liga_inicio': fs[0][2] if fs else 0.0, 'ponto_virgula': 1.0 * (';' in situacao),
        }
        return {k: float(v) for k, v in x.items()}


class Aluna:
    """Aprende por regressão nos números do resumo, já centrados; `corte` diz quando ela sabe."""

    def __init__(self, leitor, freio=3.0):
        self.leitor, self.freio = leitor, freio
        self.media, self.escala, self.pesos, self.corte = {}, {}, {}, None

    def aprender(self, itens):
        """`itens`: [(situação, pergunta, True se uma coisa só muda)]"""
        xs = [self.leitor.resumo(s, q) for s, q, _ in itens]
        chaves, n = sorted(xs[0]), len(xs)
        self.media = {k: sum(x[k] for x in xs) / n for k in chaves}
        self.escala = {k: (sum((x[k] - self.media[k]) ** 2 for x in xs) / n) ** .5 or 1.0 for k in chaves}
        zs = [[(x[k] - self.media[k]) / self.escala[k] for k in chaves] for x in xs]
        ys = [1.0 if y else -1.0 for *_, y in itens]
        A = [[sum(z[i] * z[j] for z in zs) + (self.freio if i == j else 0) for j in range(len(chaves))]
             + [sum(z[i] * y for z, y in zip(zs, ys))] for i in range(len(chaves))]
        for i in range(len(A)):
            for k in range(i + 1, len(A)):
                f = A[k][i] / A[i][i]
                A[k] = [a - f * b for a, b in zip(A[k], A[i])]
        w = [0.0] * len(A)
        for i in range(len(A) - 1, -1, -1):
            w[i] = (A[i][-1] - sum(A[i][j] * w[j] for j in range(i + 1, len(A)))) / A[i][i]
        self.pesos = dict(zip(chaves, w))

    def nota(self, situacao, pergunta):
        x = self.leitor.resumo(situacao, pergunta)
        return sum(w * (x[k] - self.media[k]) / self.escala[k] for k, w in self.pesos.items())

    def responder(self, situacao, pergunta):
        """(uma coisa só?, folga, sabe)"""
        n = self.nota(situacao, pergunta)
        return n > 0, abs(n), self.corte is not None and abs(n) > self.corte

    def conferir_o_que_sabe(self, pares, meta=.93, minimo=40, partes=10):
        """`pares`: listas de itens que ficam juntos. Só se diz segura onde, sem ver o par, acerta `meta`."""
        tentativas = []
        for k in range(partes):
            a = Aluna(self.leitor, self.freio)
            a.aprender([i for n, p in enumerate(pares) if n % partes != k for i in p])
            for p in pares[k::partes]:
                for s, q, y in p:
                    r, folga, _ = a.responder(s, q)
                    tentativas.append((folga, r == y))
        tentativas.sort(reverse=True)
        certas, self.corte = 0, None
        for n, (folga, ok) in enumerate(tentativas, 1):
            certas += ok
            if n >= minimo and certas >= meta * n:
                self.corte = tentativas[n][0] if n < len(tentativas) else 0.0
