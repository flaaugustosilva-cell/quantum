"""v104 — gramática aprendida como sistema de reduções, a partir de exemplos e contraexemplos.

Ideia (substituição, como em Clark e Eyraud, 2007): se dois trechos aparecem no mesmo contexto
dentro dos textos válidos, um pode tomar o lugar do outro. Cada par vira uma redução do trecho
maior para o menor. Reduzir textos de novo e repetir faz surgir classes (palavras que se trocam)
e recursão (um trecho que contém uma versão menor de si mesmo). Um texto é aceito quando se
reduz à mesma forma de algum texto válido do treino. Contraexemplos que chegariam a uma forma
válida derrubam a redução responsável.

Sem vocabulário prévio: os trechos são sequências de caracteres. Sem previsão de próximo símbolo.
Operadores embutidos: igualdade de trechos e de contextos, substituição e ordem por tamanho.
"""
from collections import defaultdict
import random

MAIOR = 16
RODADAS = 8
JANELA = None  # contexto inteiro; janelas menores pioraram no desenvolvimento
MINIMO = .65


def _ordem(s):
    return len(s), s


class Gramatica:
    def __init__(self, validos, contra=()):
        self.regras = {}
        formas = list(dict.fromkeys(validos))
        for _ in range(RODADAS):
            novas = self._regras_por_contexto(formas)
            if not novas:
                break
            self.regras.update(novas)
            formas = list(dict.fromkeys(self.reduzir(x)[0] for x in formas))
        self._filtrar(validos, contra)
        self.formas = {self.reduzir(x)[0] for x in validos}
        self.formas_contra = {self.reduzir(z)[0] for z in contra} - self.formas
        self.maior_valido = max(map(len, validos))
        self.convergiu = False

    def _regras_por_contexto(self, formas):
        trechos = defaultdict(set)
        for x in formas:
            for i in range(len(x)):
                for j in range(i + 1, min(len(x), i + MAIOR) + 1):
                    trechos[x[:i][-JANELA:] if JANELA else x[:i], x[j:][:JANELA] if JANELA else x[j:]].add(x[i:j])
        novas = {}
        for grupo in trechos.values():
            if len(grupo) < 2:
                continue
            alvo = min(grupo, key=_ordem)
            for u in grupo:
                if u != alvo and u not in self.regras:
                    atual = novas.get(u)
                    if atual is None or _ordem(alvo) < _ordem(atual):
                        novas[u] = alvo
        return novas

    def passos(self, x):
        """Os textos por que `x` passa até a forma reduzida."""
        saida = [x]
        while True:
            y = self._um_passo(x)
            if y is None:
                return saida
            x = y
            saida.append(x)

    def _um_passo(self, x):
        for i in range(len(x)):
            for n in range(min(MAIOR, len(x) - i), 0, -1):
                v = self.regras.get(x[i:i + n])
                if v is not None:
                    return x[:i] + v + x[i + n:]
        return None

    def reduzir(self, x):
        """(forma reduzida, reduções usadas). Sempre termina: cada passo diminui (tamanho, texto)."""
        usadas, i = [], 0
        while i < len(x):
            for n in range(min(MAIOR, len(x) - i), 0, -1):
                u = x[i:i + n]
                v = self.regras.get(u)
                if v is not None:
                    x = x[:i] + v + x[i + n:]
                    usadas.append(u)
                    i = max(0, i - MAIOR)
                    break
            else:
                i += 1
        return x, usadas

    def _filtrar(self, validos, contra):
        """Tira, uma a uma, as reduções que levam um contraexemplo a uma forma válida."""
        deriv = {x: self.reduzir(x) for x in validos}
        for _ in range(4 * len(contra) + 1):
            formas = {f for f, _ in deriv.values()}
            ruim = next((z for z in contra if self.reduzir(z)[0] in formas), None)
            if ruim is None:
                return
            forma, usadas = self.reduzir(ruim)
            usadas = usadas + [u for f, us in deriv.values() if f == forma for u in us]
            usadas = list(dict.fromkeys(usadas))
            if not usadas:
                return
            melhor = None
            for u in usadas:
                v = self.regras.pop(u)
                afetados = {x: self.reduzir(x) for x, (_, us) in deriv.items() if u in us}
                novas = {f for x, (f, _) in deriv.items() if x not in afetados} | {f for f, _ in afetados.values()}
                custo = (self.reduzir(ruim)[0] in novas, len(novas))
                self.regras[u] = v
                if melhor is None or custo < melhor[0]:
                    melhor = custo, u, afetados
            del self.regras[melhor[1]]
            deriv.update(melhor[2])

    def responder(self, x):
        forma = self.reduzir(x)[0]
        if forma in self.formas:
            return True
        if forma in self.formas_contra or self.convergiu or len(x) <= self.maior_valido:
            return False
        return None


class Aprendiz:
    """`Aprendiz(validos, contraexemplos)`; `responder` devolve True, False ou None (não sei)."""

    def __init__(self, validos, contra=()):
        validos = list(dict.fromkeys(validos))
        contra = [z for z in dict.fromkeys(contra) if z not in set(validos)]
        if not validos or not all(validos):
            raise ValueError('são necessários textos válidos não vazios')
        self.nota = self._validar(validos, contra)
        self.estrutura = self.nota >= MINIMO
        self.gramatica = Gramatica(validos, contra)
        self.gramatica.convergiu = self.estrutura and self._extrapola(validos, contra)

    @staticmethod
    def _validar(validos, contra):
        """Acerto equilibrado em 20% dos válidos e dos contraexemplos, deixados de fora do treino."""
        r = random.Random(1)
        v, c = validos[:], list(contra)
        r.shuffle(v)
        r.shuffle(c)
        cv, cc = max(1, len(v) // 5), len(c) // 5
        g = Gramatica(v[cv:] or v, c[cc:])
        sens = sum(g.responder(x) is True for x in v[:cv]) / cv
        esp = sum(g.responder(z) is False for z in c[:cc]) / cc if cc else 1.0
        return (sens + esp) / 2

    @staticmethod
    def _extrapola(validos, contra):
        """Aprende só com os 60% mais curtos e confere se os 20% mais longos chegam a formas conhecidas.

        Se chegam, a gramática generaliza para textos maiores, e uma forma desconhecida passa a
        valer como recusa. Se não chegam, texto maior que o treino com forma desconhecida é "não sei".
        """
        ordem = sorted(validos, key=lambda x: (len(x), x))
        corte = max(1, len(ordem) // 5)
        # Deixa um intervalo entre os dois grupos, para que os longos sejam de fato maiores.
        curtos, longos = ordem[:-2 * corte] or ordem, ordem[-corte:]
        g = Gramatica(curtos, [z for z in contra if len(z) <= len(curtos[-1])])
        return sum(g.reduzir(x)[0] in g.formas for x in longos) >= .95 * len(longos)

    def responder(self, x):
        return self.gramatica.responder(x) if self.estrutura else None

    def aceita(self, x):
        return self.responder(x) is True

    def regras(self):
        return dict(self.gramatica.regras)

    def bytes_modelo(self):
        g = self.gramatica
        return (sum(len(u.encode('utf-8', 'surrogateescape')) + len(v.encode('utf-8', 'surrogateescape')) + 2
                    for u, v in g.regras.items())
                + sum(len(f.encode('utf-8', 'surrogateescape')) + 1 for f in g.formas | g.formas_contra))
