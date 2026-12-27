"""v119 — a TEIA escreve um pedido do jeito que uma pessoa escreveria.

Entrada: a intenção e os detalhes ({'intencao', 'detalhes': [(nome, texto)]}, como a v117 devolve).
Saída: uma frase. Nada de sortear palavra por palavra nem de tokens. Ela aprende moldes das frases de
pessoas ("que tempo faz {date} em {place_name}") e escolhe um por três medidas:
- CENTRAL: o molde que mais se parece com os outros que as pessoas usam para dizer a mesma coisa;
- FLUÊNCIA: a frase já preenchida corre bem? (contagem de três palavras seguidas, com recuo para duas e uma);
- LEITURA: a própria TEIA (v116), ao ler a frase, entende a intenção pedida.
Antes disso, descarta moldes com palavra PARTICULAR, usada em poucas frases daquela intenção ("dez milhas"):
seria um detalhe que ninguém pediu. Só os usa se não houver outro.
Se nunca viu aquela combinação de detalhes, parte do molde que cobre a maior parte deles e encaixa cada um
que falta com as palavras que costumam vir antes dele ("para {date}"). Se não der, devolve None.
"""
from collections import Counter, defaultdict
import math

from teia1160 import RECEITA as RECEITA_V116, Modelo
from teia1170 import trechos

RECEITA = dict(RECEITA_V116, inicio=5)
PESO_FLUENCIA = 0.05
PESO_LEITURA = 0.2
PARTICULAR = 10  # palavra em menos frases que isto, na intenção, é particular
MAXIMO = 150  # moldes comparados por combinação: os mais usados
ANTES = 2  # palavras guardadas antes de um detalhe, para encaixar


def molde(ps, marcas):
    """(molde, detalhes): cada detalhe vira a lacuna ('date',); as outras palavras ficam em minúsculas."""
    onde = {i: (j, nome) for i, j, nome in trechos(marcas)}
    saida, detalhes, i = [], [], 0
    while i < len(ps):
        if i in onde:
            j, nome = onde[i]
            saida.append((nome,))
            detalhes.append((nome, ' '.join(ps[i:j])))
            i = j
        else:
            saida.append(ps[i].lower())
            i += 1
    return tuple(saida), detalhes


def preencher(m, detalhes):
    fila = defaultdict(list)
    for nome, texto in detalhes:
        fila[nome].append(texto)
    return ' '.join(fila[p[0]].pop(0) if isinstance(p, tuple) else p for p in m)


def nomes(detalhes):
    return tuple(sorted(n for n, _ in detalhes))


class Fluencia:
    """Média do log da chance de cada palavra, dadas as duas anteriores (recuo de 0,4 por passo)."""

    def __init__(self, frases):
        self.conta, self.total = Counter(), 0
        for f in frases:
            w = ['^', '^', *f.lower().split(), '$']
            for i in range(2, len(w)):
                self.total += 1
                self.conta.update((tuple(w[i - 2:i + 1]), tuple(w[i - 1:i + 1]), (w[i],),
                                   ('antes', w[i - 2], w[i - 1], ''), ('antes', w[i - 1])))

    def __call__(self, frase):
        w, c, soma = ['^', '^', *frase.lower().split(), '$'], self.conta, 0.0
        for i in range(2, len(w)):
            tres, dois = tuple(w[i - 2:i + 1]), tuple(w[i - 1:i + 1])
            if c[tres]:
                p = c[tres] / c[('antes', w[i - 2], w[i - 1], '')]
            elif c[dois]:
                p = .4 * c[dois] / c[('antes', w[i - 1])]
            else:
                p = .16 * (c[(w[i],)] + .5) / self.total
            soma += math.log(p)
        return soma / (len(w) - 2)


def _pecas(m):
    t = ['^', *map(str, m), '$']
    return Counter(t[1:-1]) + Counter(zip(t, t[1:]))


class Escritor:
    def __init__(self, anotados):
        """anotados: [(palavras, marcas, intenção)], como em teia1170.ler_anotados."""
        frases = [' '.join(ps) for ps, _, _ in anotados]
        self.fluencia = Fluencia(frases)
        self.leitor = Modelo([(f, it) for f, (_, _, it) in zip(frases, anotados)], RECEITA)
        self.moldes = defaultdict(Counter)
        encaixes = defaultdict(Counter)
        self.uso = defaultdict(Counter)  # intenção -> palavra fora de detalhe -> frases
        for ps, ms, it in anotados:
            m, detalhes = molde(ps, ms)
            self.moldes[it, nomes(detalhes)][m] += 1
            self.uso[it].update({p for p in m if isinstance(p, str)})
            for k, p in enumerate(m):
                if isinstance(p, tuple) and k:
                    antes = m[max(0, k - ANTES):k]
                    for n in range(1, len(antes) + 1):
                        if not any(isinstance(q, tuple) for q in antes[-n:]):
                            encaixes[p[0]][antes[-n:]] += 1
        # O encaixe de cada detalhe é a palavra que mais vem antes dele.
        self.encaixe = {n: max((a for a in c if len(a) == 1), key=lambda a: (c[a], a)) for n, c in encaixes.items()}
        self._centrais = {}

    def _central(self, quadro):
        """{molde: semelhança média com os outros moldes do mesmo quadro, pesada pelo uso}."""
        if quadro not in self._centrais:
            usados = sorted(self.moldes[quadro].items(), key=lambda x: (-x[1], str(x[0])))
            comuns = [x for x in usados if not self.particulares(quadro[0], x[0])]
            usados = (comuns or usados)[:MAXIMO]
            pecas = [_pecas(m) for m, _ in usados]
            total = sum(n for _, n in usados)
            self._centrais[quadro] = {
                m: sum(n * 2 * sum((a & b).values()) / (sum(a.values()) + sum(b.values()))
                       for (_, n), b in zip(usados, pecas)) / total
                for (m, _), a in zip(usados, pecas)}
        return self._centrais[quadro]

    def particulares(self, intencao, m):
        return [p for p in m if isinstance(p, str) and self.uso[intencao][p] < PARTICULAR]

    def _leitura(self, frase, intencao):
        lida, certeza = self.leitor.decidir(frase)
        return min(certeza, 1.0) if lida == intencao else -1.0

    def _melhor(self, quadro, detalhes):
        def nota(m, central):
            frase = preencher(m, detalhes)
            return central + PESO_FLUENCIA * self.fluencia(frase) + PESO_LEITURA * self._leitura(frase, quadro[0])
        return max(((nota(m, c), str(m), m) for m, c in self._central(quadro).items()), default=(0, '', None))[2]

    def escrever(self, intencao, detalhes):
        """(frase, 'molde' ou 'montada'), ou None quando não sabe dizer isso."""
        pedidos = nomes(detalhes)
        if (intencao, pedidos) in self.moldes:
            return preencher(self._melhor((intencao, pedidos), detalhes), detalhes), 'molde'
        melhor = None
        for it, tem in self.moldes:
            falta = Counter(pedidos) - Counter(tem)
            if it == intencao and not Counter(tem) - Counter(pedidos) and all(n in self.encaixe for n in falta):
                melhor = max(melhor or (-math.inf,), (-sum(falta.values()), sum(self.moldes[it, tem].values()), tem))
        if melhor is None:
            return None
        fila, dentro, fora = Counter(melhor[2]), [], []
        for d in detalhes:
            (dentro if fila[d[0]] > 0 else fora).append(d)
            fila[d[0]] -= 1
        frase = preencher(self._melhor((intencao, melhor[2]), dentro), dentro)
        for nome, texto in fora:
            frase += ' ' + ' '.join(self.encaixe[nome]) + ' ' + texto
        return frase, 'montada'
