"""v129 — a TEIA aprende enquanto faz as atividades: responde, vê a correção, guarda o caso e segue.

Sem tokens e sem rede. Cada exercício corrigido vira um caso no `Caderno`; a resposta nova sai da semelhança com
os casos já corrigidos (regressão de núcleo). Aprender um caso custa milissegundos: não há retreino do zero.
A semelhança junta as palavras da frase e um vetor pequeno por palavra, tirado de textos livres.
"""
import base64
import gzip
import json
import math

from teia1200 import palavras
import teia1230

RAIZ = 6
PESO = .3  # quanto o caderno desconfia de cada caso; escolhido só nos exercícios de treino


class Vetores:
    def __init__(self, tabela, tamanho):
        self.tabela, self.tamanho = tabela, tamanho

    @classmethod
    def abrir(cls, caminho):
        with gzip.open(caminho, 'rt', encoding='utf-8') as arq:
            d = json.load(arq)
        b, n = base64.b85decode(d['v']), d['n']
        return cls({w: [(x - 256 if x > 127 else x) / 127 for x in b[i * n:(i + 1) * n]]
                    for i, w in enumerate(d['p'])}, n)

    def da(self, ps):
        return [self.tabela[p[:RAIZ]] for p in ps if p[:RAIZ] in self.tabela]


def _norma(x):
    n = math.sqrt(sum(a * a for a in x.values())) or 1.0
    return {k: a / n for k, a in x.items()}


def _ponto(a, b):
    if len(a) > len(b):
        a, b = b, a
    return sum(v * b[k] for k, v in a.items() if k in b)


class Caderno:
    """Casos corrigidos de um mesmo tipo. `por` acrescenta um; `nota` compara um novo com todos."""

    def __init__(self):
        self.x, self.y, self.L, self.a, self.grupo = [], [], [], [], []

    def por(self, x, y, grupo):
        linha, k = [], [_ponto(x, z) for z in self.x]
        for i, L in enumerate(self.L):
            linha.append((k[i] - sum(a * b for a, b in zip(linha, L))) / L[i])
        linha.append(math.sqrt(max(_ponto(x, x) + PESO - sum(a * a for a in linha), 1e-9)))
        self.x.append(x)
        self.y.append(y)
        self.grupo.append(grupo)
        self.L.append(linha)
        self.a = None

    def _resolver(self, y):
        z = []
        for L in self.L:
            z.append((y[len(z)] - sum(a * b for a, b in zip(L, z))) / L[-1])
        for i in range(len(z) - 1, -1, -1):
            z[i] /= self.L[i][i]
            for j in range(i):
                z[j] -= self.L[i][j] * z[i]
        return z

    def nota(self, x):
        if not self.x:
            return 0.0
        if self.a is None:
            self.a = self._resolver(self.y)
        return sum(a * _ponto(x, z) for a, z in zip(self.a, self.x))


class Aluna:
    """`exercicio`: {'tipo', 'grupo', 'pergunta', 'opcoes', 'certa'}; em exercício de rótulo, `opcoes` são os rótulos."""

    def __init__(self, gramatica, vetores):
        self.g, self.v = gramatica, vetores
        self.aux = teia1230.Aluna(gramatica)
        self.cadernos, self.corte = {}, {}

    def _conteudo(self, texto):
        return [p for p in palavras(texto) if self.g.de(p) not in teia1230.DE_FUNCAO]

    def _media(self, texto):
        vs = self.v.da(self._conteudo(texto))
        if not vs:
            return {}
        return _norma({f'v{i}': sum(c) for i, c in enumerate(zip(*vs))})

    def _parecidos(self, a, b):
        A, B = self.v.da(self._conteudo(a)), self.v.da(self._conteudo(b))
        if not A or not B:
            return 0.0, 0.0, 0.0
        M = [[sum(p * q for p, q in zip(x, y)) for y in B] for x in A]
        return (sum(max(c) for c in zip(*M)) / len(B), sum(max(l) for l in M) / len(A),
                sum(map(sum, M)) / (len(A) * len(B)))

    def _caso(self, situacao, frase):
        ps, x = palavras(situacao), {}
        for p in ps:
            x['w' + p] = x['p' + p[:5]] = 1.0
        cf, c = {p[:5] for p in self._conteudo(frase)}, [p[:5] for p in self._conteudo(situacao)]
        x['rep'] = 2 * sum(p in cf for p in c) / (len(c) or 1)
        x['cob'] = 2 * len(cf & set(c)) / (len(cf) or 1)
        x = _norma(x)
        x.update(self._media(situacao))
        return x

    def _opcao(self, cena, detalhe, opcao):
        c, q = {p[:5] for p in self._conteudo(detalhe)}, {p[:5] for p in self._conteudo(opcao)}
        s = self._parecidos(cena, opcao) + self._parecidos(detalhe, opcao) + (len(c & q) / (len(q) or 1),)
        return {f's{i}': a for i, a in enumerate(s)}

    def _questao(self, pergunta, opcao):
        x = {'w' + p: 1.0 for p in palavras(opcao)}
        q = sorted(set(self._conteudo(pergunta)))
        x.update({'q' + p + '|' + o: .5 for p in q for o in palavras(opcao)})
        x = _norma(x)
        x.update({k: .5 * a for k, a in self._media(opcao).items()})
        return x

    def tracos(self, e):
        """Um conjunto de traços por alternativa, já menos a média das outras."""
        if 'situacao' in e:
            x = self._caso(e['situacao'], e['frase'])
            return [x, {k: -a for k, a in x.items()}]
        if 'cena' in e:
            xs = [self._opcao(e['cena'], e['detalhe'], o) for o in e['opcoes']]
        else:
            xs = [self._questao(e['pergunta'], o) for o in e['opcoes']]
        saida = []
        for i, x in enumerate(xs):
            d = dict(x)
            for j, z in enumerate(xs):
                if j != i:
                    for k, a in z.items():
                        d[k] = d.get(k, 0.0) - a / (len(xs) - 1)
            saida.append(d)
        return saida

    def responder(self, e):
        """(índice, folga, sabe)"""
        c = self.cadernos.get(e['tipo'])
        notas = [c.nota(x) for x in self.tracos(e)] if c else [0.0] * len(e['opcoes'])
        ordem = sorted(range(len(notas)), key=lambda j: (-notas[j], j))
        folga = notas[ordem[0]] - notas[ordem[1]]
        corte = self.corte.get(e['tipo'])
        return ordem[0], folga, corte is not None and folga > corte

    def aprender(self, e):
        """Recebe a correção e guarda o caso."""
        c = self.cadernos.setdefault(e['tipo'], Caderno())
        for j, x in enumerate(self.tracos(e)):
            if j == e['certa'] or 'situacao' not in e and 'cena' not in e:
                c.por(x, 1.0 if j == e['certa'] else -1.0 / (len(e['opcoes']) - 1), e['grupo'])

    def conferir_o_que_sabe(self, exercicios, meta=.75, minimo=8, partes=6):
        """Refaz os exercícios sem o próprio grupo e só se declara segura onde, assim, acerta `meta`."""
        por_tipo = {}
        for e in exercicios:
            por_tipo.setdefault(e['tipo'], []).append(e)
        for tipo, es in por_tipo.items():
            grupos, tentativas = list(dict.fromkeys(e['grupo'] for e in es)), []
            for k in range(partes):
                fora = set(grupos[k::partes])
                a = Aluna(self.g, self.v)
                for e in es:
                    if e['grupo'] not in fora:
                        a.aprender(e)
                for e in es:
                    if e['grupo'] in fora:
                        i, folga, _ = a.responder(e)
                        tentativas.append((folga, i == e['certa']))
            tentativas.sort(reverse=True)
            certas, melhor = 0, None
            for n, (folga, ok) in enumerate(tentativas, 1):
                certas += ok
                if n >= minimo and certas >= meta * n:
                    melhor = tentativas[n][0] if n < len(tentativas) else -1.0
            self.corte[tipo] = melhor
