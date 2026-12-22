"""v106 — perguntas da aula de ondas em português viram relações.

A TEIA lê cada frase de um problema e a transforma num fato formal (um dado com grandeza, estado e
valor; uma mudança; uma premissa; a retirada de uma premissa; a pergunta). Tudo o que liga o texto
aos fatos é aprendido do treino:
- as unidades: o trecho depois de um número e o fator até o SI saem dos dados anotados;
- o papel de cada frase, a grandeza de que ela fala e o fator de uma mudança: classificadores por
  pedaços de quatro letras (não por palavras inteiras), com "não sei" quando a frase é estranha;
- as relações entre grandezas: produtos, razões e inversos que valem em todos os estados do treino.
Depois, um raciocínio fixo combina os fatos: o que vem depois vale mais (correção), premissa
retirada deixa de valer e, se a grandeza pedida não sai, a resposta diz qual dado falta.

Operadores embutidos: igualdade de trechos, contagem, frações exatas e a busca de relações de
forma a = b·c, a = b/c e a = 1/b. Nenhuma palavra de física foi escrita à mão.
"""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import permutations
import math

DIGITOS = '0123456789'
TAMANHO = 4
MINIMO_CONHECIDO = 0.5
MINIMO_PROPRIOS = 2


def _numeros(frase):
    """[(inicio, fim, valor, unidade)] para cada número seguido de um trecho sem espaço."""
    achados, i = [], 0
    while i < len(frase):
        if frase[i] in DIGITOS:
            j = i
            while j < len(frase) and (frase[j] in DIGITOS or (frase[j] == ',' and j + 1 < len(frase) and frase[j + 1] in DIGITOS)):
                j += 1
            n = Fraction(frase[i:j].replace(',', '.'))
            k = j + 1 if j < len(frase) and frase[j] == ' ' else j
            m = k
            while m < len(frase) and frase[m] not in ' ,?;' and not (frase[m] == '.' and (m + 1 == len(frase) or frase[m + 1] == ' ')):
                m += 1
            achados.append((i, m, n, frase[k:m]))
            i = m
        else:
            i += 1
    return achados


def _pedacos(frase):
    sem = frase
    for i, m, _, _ in reversed(_numeros(frase)):
        sem = sem[:i] + '#' + sem[m:]
    t = ' ' + sem.lower() + ' '
    return Counter(t[i:i + TAMANHO] for i in range(len(t) - TAMANHO + 1))


class Classificador:
    """Bayes ingênuo sobre pedaços de quatro letras."""

    def __init__(self):
        self.contagem, self.total, self.classes = defaultdict(Counter), Counter(), Counter()

    def aprender(self, frase, rotulo):
        p = _pedacos(frase)
        self.contagem[rotulo].update(p)
        self.total[rotulo] += sum(p.values())
        self.classes[rotulo] += 1

    def conhecido(self, frase):
        p = _pedacos(frase)
        vistos = set().union(*(c.keys() for c in self.contagem.values())) if self.contagem else set()
        return sum(n for g, n in p.items() if g in vistos) / max(1, sum(p.values()))

    def decidir(self, frase, permitidas=None, minimo=0):
        """A classe mais provável entre as permitidas, ou None se a frase não der apoio bastante.

        Pedaços que só aparecem numa classe decidem primeiro; o resto só desempata. Com `minimo`,
        a decisão exige ao menos esse número de pedaços próprios ou metade da frase conhecida."""
        classes = sorted((c for c in self.classes if permitidas is None or c in permitidas), key=repr)
        if not classes:
            return None
        p = _pedacos(frase)
        proprios = Counter()
        for g in p:
            donos = [r for r in classes if self.contagem[r][g]]
            if len(donos) == 1:
                proprios[donos[0]] += 1
        if proprios:
            topo = proprios.most_common(2)
            if (len(topo) == 1 or topo[0][1] > topo[1][1]) and topo[0][1] >= minimo:
                return topo[0][0]
        if minimo and self.conhecido(frase) < MINIMO_CONHECIDO:
            return None
        vocab = len(set().union(*(c.keys() for c in self.contagem.values()))) + 1
        n = sum(self.classes.values())
        def nota(r):
            return math.log(self.classes[r] / n) + sum(
                k * math.log((self.contagem[r][g] + 1) / (self.total[r] + vocab)) for g, k in p.items())
        return max(classes, key=nota)


class Aprendiz:
    """`Aprendiz(problemas)`; `responder(frases)` devolve ('valor', var, valor, premissas),
    ('falta', var) ou None ("não sei")."""

    def __init__(self, problemas):
        if not problemas:
            raise ValueError('são necessários problemas de treino')
        self.unidades, self.com_numero, self.sem_numero = {}, set(), set()
        self.papel, self.grandeza, self.fator = Classificador(), Classificador(), Classificador()
        for p in problemas:
            for frase, fato in zip(p['frases'], p['fatos']):
                nums = _numeros(frase)
                papel = ('dado', fato[2]) if fato[0] == 'dado' else (fato[0],)
                (self.com_numero if nums else self.sem_numero).add(papel)
                if fato[0] == 'dado':
                    self.papel.aprender(frase, ('dado', fato[2]))
                    self.grandeza.aprender(frase, fato[1])
                    if len(nums) == 1:
                        self.unidades.setdefault(nums[0][3], (fato[1], fato[3] / nums[0][2]))
                else:
                    self.papel.aprender(frase, (fato[0],))
                    if len(fato) > 1:
                        self.grandeza.aprender(frase, fato[1])
                    if fato[0] == 'muda':
                        self.fator.aprender(frase, fato[2])
        self.relacoes = self._relacoes([s for p in problemas if p.get('estados') for s in p['estados'].values()])

    @staticmethod
    def _relacoes(estados):
        nomes = sorted({v for s in estados for v in s})
        achadas = []
        formas = [('vezes', a, b, c) for a, b, c in permutations(nomes, 3) if b < c]
        formas += [('dividido', a, b, c) for a, b, c in permutations(nomes, 3)]
        formas += [('inverso', a, b, None) for a, b in permutations(nomes, 2)]
        for forma in formas:
            tipo, a, b, c = forma
            casos = [s for s in estados if all(x in s for x in (a, b, c) if x)]
            if len(casos) >= 5 and all(s[a] == Aprendiz._conta(tipo, s[b], s.get(c)) for s in casos):
                achadas.append(forma)
        return achadas

    @staticmethod
    def _conta(tipo, b, c):
        if tipo == 'vezes':
            return b * c
        if tipo == 'dividido':
            return b / c if c else None
        return 1 / b if b else None

    def ler(self, frase, excluir=()):
        """O fato que a frase diz, ou None."""
        nums = _numeros(frase)
        # Os papéis possíveis dependem de a frase ter número, como no treino.
        possiveis = (self.com_numero if nums else self.sem_numero) - set(excluir)
        papel = self.papel.decidir(frase, possiveis, MINIMO_PROPRIOS)
        if papel is None:
            return None
        if papel[0] == 'dado':
            if len(nums) != 1 or nums[0][3] not in self.unidades:
                return None
            var, k = self.unidades[nums[0][3]]
            return ('dado', var, papel[1], nums[0][2] * k)
        if nums:
            return None
        if papel[0] == 'nada':
            return ('nada',)
        var = self.grandeza.decidir(frase)
        if papel[0] == 'muda':
            return ('muda', var, self.fator.decidir(frase))
        return (papel[0], var)

    def responder(self, frases):
        fatos = []
        for frase in frases:
            fato = self.ler(frase)
            ditas = {f[1] for f in fatos if f[0] == 'constante'} - {f[1] for f in fatos if f[0] == 'retira'}
            # Leitura incoerente com o que já foi dito (retirar sem premissa, repetir premissa):
            # lê de novo sem esse papel. No treino, isso nunca acontece.
            if fato and fato[0] == 'retira' and not ditas:
                fato = self.ler(frase, {('retira',)})
            elif fato and fato[0] == 'constante' and fato[1] in ditas:
                fato = self.ler(frase, {('constante',)})
            if fato is None:
                return None
            if fato[0] == 'retira':
                # Só se retira uma premissa que foi dita: a grandeza é escolhida entre elas.
                var = self.grandeza.decidir(frase, ditas) if ditas else None
                if var is None:
                    return None
                fato = ('retira', var)
            fatos.append(fato)
        return self.raciocinar(fatos)

    def raciocinar(self, fatos):
        estado, fator, const, alvo = {'i': {}, 'f': {}}, {}, set(), None
        for f in fatos:
            if f[0] == 'dado':
                estado[f[2]][f[1]] = f[3]
            elif f[0] == 'muda':
                fator[f[1]] = f[2]
            elif f[0] == 'constante':
                const.add(f[1])
            elif f[0] == 'retira':
                if f[1] not in const:
                    return None  # retirar uma premissa que não foi dita: a leitura está errada
                const.discard(f[1])
            elif f[0] == 'pergunta':
                alvo = f[1]
        if alvo is None:
            return None
        for _ in range(6):
            for s in estado.values():
                self._completar(s)
            for v, k in fator.items():
                if v in estado['i']:
                    estado['f'].setdefault(v, k * estado['i'][v])
            for v in const:
                if v in estado['i']:
                    estado['f'].setdefault(v, estado['i'][v])
        if alvo in estado['f']:
            return ('valor', alvo, estado['f'][alvo], tuple(sorted(const)))
        faltas = set()
        for tipo, a, b, c in self.relacoes:
            if a == alvo:
                desconhecidas = [x for x in (b, c) if x and x not in estado['f']]
                if len(desconhecidas) == 1:
                    faltas.add(desconhecidas[0])
        # Se faltam duas, fica a que o problema menciona.
        mencionadas = {f[1] for f in fatos if len(f) > 1}
        if len(faltas) > 1:
            faltas &= mencionadas
        return ('falta', faltas.pop()) if len(faltas) == 1 else None

    def _completar(self, s):
        for _ in range(3):
            for tipo, a, b, c in self.relacoes:
                if a not in s and b in s and (c is None or c in s):
                    v = self._conta(tipo, s[b], s.get(c))
                    if v is not None:
                        s[a] = v

    def bytes_modelo(self):
        n = sum(len(repr(k)) + len(repr(v)) for k, v in self.unidades.items()) + len(repr(self.relacoes))
        for c in (self.papel, self.grandeza, self.fator):
            n += sum(len(g.encode()) + 4 for cont in c.contagem.values() for g in cont)
        return n
