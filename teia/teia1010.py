"""v101 — aquisição de unidades, classes e relações a partir de textos válidos.

Sem vocabulário prévio, sem predição do próximo token e sem exemplos negativos.
Etapas, todas aprendidas do treino:
1. marcas: caracteres com a mesma contagem em quase todos os textos dividem o texto em trechos;
2. variáveis: trecho aberto (quase sempre inédito) vira variável; trechos sempre iguais entre
   si compartilham a mesma variável;
3. classes: inferência reversível (Angluin, 1982) funde estados com o mesmo passado ou o mesmo
   futuro; trechos que ligam os mesmos estados são intercambiáveis;
4. unidades: cadeias sem bifurcação entre estados viram uma só aresta;
5. escolha da ordem k por contraste interno; sem ganho suficiente, `estrutura` é falsa.

Operadores embutidos: igualdade entre trechos e concatenação. Não há operador de inversão.
"""
from collections import Counter
import random

MINIMO = .65


def _perturbar(x, r):
    if len(x) < 2:
        return x + x
    i = r.randrange(len(x))
    j = min(len(x), i + r.randint(1, 3))
    modo = r.randrange(4)
    if modo == 0:
        return x[:i] + r.choice(x) + x[i + 1:]
    if modo == 1:
        return x[:i] + x[j:]
    if modo == 2:
        return x[:j] + x[i:j] + x[j:]
    resto = x[:i] + x[j:]
    k = r.randrange(len(resto) + 1)
    return resto[:k] + x[i:j] + resto[k:]


class Moldura:
    """Marcas constantes e variáveis. Um texto vira uma sequência de caracteres e variáveis (int)."""

    def __init__(self, textos):
        n = len(textos)
        contagens = {}
        for x in textos:
            for c, q in Counter(x).items():
                contagens.setdefault(c, Counter())[q] += 1
        self.marcas = {}
        for c in sorted(contagens):
            q, vezes = max(contagens[c].items(), key=lambda i: (i[1], -i[0]))
            if vezes >= .9 * n:
                self.marcas[c] = q
        self.variavel, self.limites, self.ordem = {}, {}, None
        if not self.marcas:
            return
        cortes = [self._cortar(x) for x in textos]
        ordem, vezes = max(Counter(o for o, _ in cortes).items(), key=lambda i: (i[1], i[0]))
        trechos = [t for o, t in cortes if o == ordem]
        if vezes < .9 * n:
            return
        self.ordem = ordem
        colunas = list(zip(*trechos))
        for j, coluna in enumerate(colunas):
            tipos = Counter(coluna)
            if sum(q == 1 for q in tipos.values()) < .5 * len(coluna):
                continue
            igual = next((i for i in range(j) if self.variavel.get(i) == i and
                          sum(a == b for a, b in zip(colunas[i], coluna)) >= .9 * len(coluna)), j)
            self.variavel[j] = igual
            tamanhos = [len(t) for t in coluna]
            self.limites[j] = min(tamanhos), max(tamanhos)

    def _cortar(self, x):
        ordem, trechos, atual = [], [], []
        for c in x:
            if c in self.marcas:
                ordem.append(c)
                trechos.append(''.join(atual))
                atual = []
            else:
                atual.append(c)
        return tuple(ordem), trechos + [''.join(atual)]

    def ler(self, x):
        """Sequência com variáveis, ou None se uma relação aprendida for violada."""
        if not self.variavel:
            return tuple(x)
        ordem, trechos = self._cortar(x)
        if ordem != self.ordem:
            return None
        saida = []
        for j, t in enumerate(trechos):
            if j in self.variavel:
                menor, maior = self.limites[j]
                if not menor <= len(t) <= maior or t != trechos[self.variavel[j]]:
                    return None
                saida.append(self.variavel[j])
            else:
                saida.extend(t)
            if j < len(ordem):
                saida.append(ordem[j])
        return tuple(saida)


class Classes:
    """Autômato k-reversível (k = 0 ou 1). `passos[estado]` leva cada unidade ao próximo estado."""

    def __init__(self, sequencias, k=0):
        pai, arestas, entrada, finais = [0], {}, [None], set()
        for s in sequencias:
            q = 0
            for c in s:
                if (q, c) not in arestas:
                    arestas[q, c] = len(pai)
                    entrada.append(c)
                    pai.append(len(pai))
                q = arestas[q, c]
            finais.add(q)

        def raiz(q):
            while pai[q] != q:
                pai[q] = pai[pai[q]]
                q = pai[q]
            return q

        mudou = True
        while mudou:
            mudou, visto = False, {}
            pares = [(('fim', entrada[q] if k else None), q) for q in sorted(finais)]
            for (q, c), p in arestas.items():
                pares.append((('depois', raiz(q), c), p))
                pares.append((('antes', raiz(p), c, entrada[q] if k else None), q))
            for chave, q in pares:
                a, b = raiz(visto.setdefault(chave, q)), raiz(q)
                if a != b:
                    pai[max(a, b)] = min(a, b)
                    mudou = True
        passos = {}
        for (q, c), p in arestas.items():
            passos.setdefault(raiz(q), {})[c] = raiz(p)
        self.finais = {raiz(q) for q in finais}
        self._juntar_cadeias(passos)

    def _juntar_cadeias(self, passos):
        """Une em uma unidade as arestas ligadas por estado com uma entrada e uma saída."""
        chegadas = Counter(p for saidas in passos.values() for p in saidas.values())
        meio = {q for q, saidas in passos.items()
                if q and q not in self.finais and len(saidas) == 1 and chegadas[q] == 1}
        self.passos = {}
        for q, saidas in passos.items():
            if q in meio:
                continue
            novas = self.passos[q] = {}
            for c, p in saidas.items():
                unidade = [c]
                while p in meio:
                    (d, p), = passos[p].items()
                    unidade.append(d)
                novas[c] = tuple(unidade), p

    def percorrer(self, s):
        """[(estado, unidade, estado)] que forma `s`, ou None. O caminho, se existe, é único."""
        q, i, saida = 0, 0, []
        while i < len(s):
            unidade, p = self.passos.get(q, {}).get(s[i], ((), None))
            if p is None or s[i:i + len(unidade)] != unidade:
                return None
            saida.append((q, unidade, p))
            i, q = i + len(unidade), p
        return saida if q in self.finais else None


class Hipotese:
    def __init__(self, textos, k):
        self.moldura = Moldura(textos)
        self.classes = Classes([s for x in textos if (s := self.moldura.ler(x)) is not None], k)

    def analisar(self, x):
        s = self.moldura.ler(x)
        return None if s is None else self.classes.percorrer(s)

    def aceita(self, x):
        return self.analisar(x) is not None


class Aprendiz:
    """Aprende com textos válidos (`str`). `estrutura` diz se achou padrão que se sustenta."""

    def __init__(self, textos):
        textos = list(dict.fromkeys(textos))
        if not textos or not all(textos):
            raise ValueError('são necessários textos não vazios')
        mistura = textos[:]
        random.Random(1).shuffle(mistura)
        corte = max(1, len(mistura) // 5)
        validacao, parte = mistura[:corte], mistura[corte:] or mistura
        r, conhecidos = random.Random(0), set(textos)
        falsos = [p for x in validacao for _ in range(3) if (p := _perturbar(x, r)) not in conhecidos]
        notas = []
        for k in (0, 1):
            h = Hipotese(parte, k)
            sens = sum(map(h.aceita, validacao)) / len(validacao)
            esp = sum(not h.aceita(x) for x in falsos) / max(1, len(falsos))
            notas.append(((sens + esp) / 2, -k))
        self.nota, k = max(notas)
        self.k = -k
        self.estrutura = self.nota >= MINIMO
        self.hipotese = Hipotese(textos, self.k)

    def aceita(self, x):
        return self.hipotese.aceita(x)

    def analisar(self, x):
        """Unidades de `x` com os estados que elas ligam, ou None. Variáveis aparecem como int."""
        return self.hipotese.analisar(x)

    def relacoes(self):
        """Triplas (estado, unidade, estado): a gramática aprendida em forma de teia."""
        return [(q, unidade, p) for q, saidas in self.hipotese.classes.passos.items()
                for unidade, p in saidas.values()]

    def codificar(self, dado):
        """Bytes quaisquer -> ('padrao', escolhas, trechos livres) ou ('literal', dado)."""
        x = dado.decode('utf-8', 'surrogateescape')
        caminho = self.analisar(x)
        if caminho is None:
            return 'literal', dado
        passos, moldura = self.hipotese.classes.passos, self.hipotese.moldura
        escolhas = [list(passos[q]).index(u[0]) for q, u, _ in caminho if len(passos[q]) > 1]
        livres = ()
        if moldura.variavel:
            trechos = moldura._cortar(x)[1]
            livres = tuple(trechos[j] for j in sorted(set(moldura.variavel.values())))
        return 'padrao', len(caminho), tuple(escolhas), livres

    def decodificar(self, codigo):
        if codigo[0] == 'literal':
            return codigo[1]
        _, tamanho, escolhas, livres = codigo
        moldura, passos = self.hipotese.moldura, self.hipotese.classes.passos
        valores = dict(zip(sorted(set(moldura.variavel.values())), livres))
        escolhas, q, saida = iter(escolhas), 0, []
        for _ in range(tamanho):
            opcoes = list(passos[q].values())
            unidade, q = opcoes[next(escolhas)] if len(opcoes) > 1 else opcoes[0]
            saida.extend(valores[c] if isinstance(c, int) else c for c in unidade)
        return ''.join(saida).encode('utf-8', 'surrogateescape')

    def bytes_modelo(self):
        """Unidades em UTF-8 com separador, dois bytes por estado de destino, estados e moldura."""
        m, c = self.hipotese.moldura, self.hipotese.classes
        unidades = sum(1 if isinstance(s, int) else len(s.encode('utf-8', 'surrogateescape'))
                       for _, u, _ in self.relacoes() for s in u)
        return (unidades + 3 * len(self.relacoes()) + 2 * len(c.passos) + 2 * len(c.finais) +
                sum(len(x.encode('utf-8', 'surrogateescape')) + 2 for x in m.marcas) + 6 * len(m.variavel))
