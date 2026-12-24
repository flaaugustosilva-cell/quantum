"""v103 — transformar dúvida em acerto: relações entre trechos, propriedades do texto e encaixe.

Herda a v102 (`responder` devolve True, False ou None) e acrescenta três mecanismos, todos
aprendidos só com textos válidos:
1. transformação entre trechos: um trecho livre é cópia invertida, dobrada ou girada de outro;
2. propriedades do texto inteiro (ler igual de trás para frente, ser dois blocos iguais, resto do
   tamanho) e proibição de repetir partes, quando o treino mostra a regra muito além do acaso;
3. encaixe: textos do treino que contêm outro texto válido mostram moldes (começo, fim); um texto
   novo é aceito se, tirando moldes de fora para dentro, chega a um texto aceito. É assim que a
   profundidade e a contagem crescem além do treino.

Operadores embutidos: os da v101 e da v102, mais inverter, dobrar e girar uma posição, resto da
divisão do tamanho e comparação de igualdade entre partes.
"""
from collections import Counter
from functools import lru_cache
import random

import teia1010
from teia1010 import MINIMO, Classes, _perturbar
from teia1020 import Aprendiz as V102

TRANSFORMACOES = {
    'inverso': lambda w: w[::-1],
    'dobro': lambda w: w + w,
    'giro': lambda w: w[1:] + w[:1],
}
QUASE_SEMPRE = .9
MAX_TEXTO = 96


class Moldura(teia1010.Moldura):
    """Moldura da v101 que também reconhece trecho derivado de outro por uma transformação."""

    def __init__(self, textos):
        super().__init__(textos)
        self.derivada = {}
        if not self.variavel:
            return
        lidos = [t for o, t in map(self._cortar, textos) if o == self.ordem]
        livres = sorted(j for j, i in self.variavel.items() if i == j)
        for n, j in enumerate(livres):
            for i in livres[:n]:
                for nome, f in TRANSFORMACOES.items():
                    if sum(t[j] == f(t[i]) for t in lidos) >= QUASE_SEMPRE * len(lidos):
                        self.derivada[j] = i, nome
                        break
                if j in self.derivada:
                    break

    def ler(self, x):
        s = super().ler(x)
        if s is None or not self.derivada:
            return s
        trechos = self._cortar(x)[1]
        if any(trechos[j] != TRANSFORMACOES[nome](trechos[i]) for j, (i, nome) in self.derivada.items()):
            return None
        return s


class Hipotese(teia1010.Hipotese):
    def __init__(self, textos, k):
        self.moldura = Moldura(textos)
        self.classes = Classes([s for x in textos if (s := self.moldura.ler(x)) is not None], k)


def _propriedades(textos):
    """Propriedades do texto inteiro que valem em todos os textos e quase nunca por acaso."""
    props = {}
    if all(x == x[::-1] for x in textos) and sum(len(set(x)) > 1 for x in textos) >= 10:
        props['palindromo'] = True
    if all(len(x) % 2 == 0 and x[:len(x) // 2] == x[len(x) // 2:] for x in textos):
        props['quadrado'] = True
    for k in (2, 3):
        restos = {len(x) % k for x in textos}
        if len(restos) == 1 and len({len(x) for x in textos}) >= 3 and len(textos) >= 3 * k:
            props[f'tamanho_mod_{k}'] = restos.pop()
    return props


def _vale(props, x):
    for nome, valor in props.items():
        if nome == 'palindromo' and x != x[::-1]:
            return False
        if nome == 'quadrado' and not (len(x) % 2 == 0 and x[:len(x) // 2] == x[len(x) // 2:]):
            return False
        if nome.startswith('tamanho_mod_') and len(x) % int(nome[-1]) != valor:
            return False
    return True


def _distintos(textos):
    """Separadores cujas partes nunca se repetem num texto, quando o acaso faria repetir ao menos 3 vezes."""
    saida = []
    comuns = Counter(c for x in textos for c in set(x))
    for c in sorted(comuns):
        if comuns[c] < QUASE_SEMPRE * len(textos):
            continue
        partes = [x.split(c) for x in textos]
        freq = Counter(p for ps in partes for p in ps)
        total = sum(freq.values())
        colisao = sum((n / total) ** 2 for n in freq.values())
        esperado = sum(len(ps) * (len(ps) - 1) / 2 * colisao for ps in partes)
        if esperado >= 3 and all(len(set(ps)) == len(ps) for ps in partes):
            saida.append(c)
    return saida


class Aprendiz(V102):
    def __init__(self, textos):
        textos = list(dict.fromkeys(textos))
        if not textos or not all(textos):
            raise ValueError('são necessários textos não vazios')
        self._escolher(textos)
        self._preparar_v102(textos)
        self.propriedades = _propriedades(textos)
        self.distintos = _distintos(textos)
        self.so_propriedade = not self.estrutura and bool(
            {'palindromo', 'quadrado'} & set(self.propriedades))
        if self.so_propriedade:
            self.estrutura = True
            self.limites = min(map(len, textos)), max(map(len, textos))
        self.moldes = self._moldes(textos) if self.estrutura else set()
        self._por_encaixe = lru_cache(maxsize=4096)(self._encaixe)

    def _escolher(self, textos):
        """Mesma escolha da v101 (contraste interno, k = 0 ou 1), com a moldura da v103."""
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

    def _preparar_v102(self, textos):
        moldura = self.hipotese.moldura
        self.dependencias = [d for d in (self._dependencias(textos) if moldura.variavel else [])
                             if d[1] not in moldura.derivada]
        self.contagens = self._contagens(textos)
        self.ciclo = self._ciclos()
        self.voltas = {}
        for x in textos:
            for c, n in self._contar_voltas(self.analisar(x) or ()).items():
                self.voltas.setdefault(c, set()).add(n)

    def _moldes(self, textos):
        """{(começo, fim)} tirados de textos do treino que contêm outro texto aceito."""
        inicios = {x[0] for x in textos}
        finais = {x[-1] for x in textos}
        moldes = Counter()
        for x in textos:
            if len(x) > MAX_TEXTO:
                continue
            for i in range(len(x)):
                if x[i] not in inicios:
                    continue
                for j in range(len(x), i, -1):
                    if (i, j) == (0, len(x)) or x[j - 1] not in finais:
                        continue
                    if self.hipotese.aceita(x[i:j]):
                        moldes[x[:i], x[j:]] += 1
        # Um molde só vale se aparece em textos diferentes e tem começo e fim (encaixe de verdade).
        return {m for m, n in moldes.items() if n >= 2 and m[0] and m[1]}

    def _encaixe(self, x):
        if len(x) > MAX_TEXTO:
            return False
        if self.hipotese.aceita(x):
            return True
        return any(x.startswith(a) and x.endswith(b) and len(x) > len(a) + len(b)
                   and self._por_encaixe(x[len(a):len(x) - len(b)]) for a, b in self.moldes)

    def _repete_parte(self, x):
        return any(len(set(p)) < len(p) for p in (x.split(c) for c in self.distintos))

    def explicar(self, x):
        if not self.estrutura:
            return None, 'sem estrutura'
        if self.so_propriedade:
            ok = _vale(self.propriedades, x) and self.limites[0] <= len(x) <= self.limites[1]
            return ok, 'propriedade do texto'
        if not _vale(self.propriedades, x):
            return False, 'propriedade violada'
        if self._repete_parte(x):
            return False, 'parte repetida'
        resposta, motivo = super().explicar(x)
        if resposta is not True and self.moldes and self.analisar(x) is None and self._por_encaixe(x):
            return True, 'encaixe'
        return resposta, motivo

    def bytes_modelo(self):
        return (super().bytes_modelo() + 3 * len(self.hipotese.moldura.derivada) + 4 * len(self.propriedades)
                + 2 * len(self.distintos) + sum(len((a + b).encode('utf-8', 'surrogateescape')) + 2
                                                for a, b in self.moldes))
