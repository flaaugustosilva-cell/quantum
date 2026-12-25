"""v102 — o aprendiz da v101 com uma terceira resposta: não sei.

`responder(texto)` devolve True, False ou None. A dúvida vem de três sinais, todos medidos no treino:
1. dependência sem explicação: dois trechos livres combinam em tamanho ou letras mais do que o
   acaso permitiria, mas a gramática os trata como independentes;
2. repetição não demonstrada: o texto só é aceito repetindo uma parte mais vezes do que o treino
   mostrou, e o treino não traz ao menos três quantidades diferentes dela;
3. contagem além do treino: dois caracteres aparecem sempre na mesma quantidade, o texto respeita
   isso, mas vai além da maior quantidade vista e a gramática não o alcança.
Se a propriedade valia em pelo menos 90% do treino e o texto a viola, a resposta é False.
"""
from collections import Counter
from statistics import mean, pstdev

from teia1010 import Aprendiz as Base

QUASE_SEMPRE = .9
DESVIOS = 4


def _tamanho(a, b):
    return 1 - abs(len(a) - len(b)) / max(len(a), len(b), 1)


def _letras(a, b):
    return sum((Counter(a) & Counter(b)).values()) / max(len(a), len(b), 1)


PROPRIEDADES = {'tamanho': _tamanho, 'letras': _letras}


class Aprendiz(Base):
    def __init__(self, textos):
        textos = list(dict.fromkeys(textos))
        super().__init__(textos)
        moldura = self.hipotese.moldura
        self.dependencias = self._dependencias(textos) if moldura.variavel else []
        self.contagens = self._contagens(textos)
        self.ciclo = self._ciclos()
        self.voltas = {}
        for x in textos:
            for c, n in self._contar_voltas(self.analisar(x) or ()).items():
                self.voltas.setdefault(c, set()).add(n)

    def _ciclos(self):
        """Estado -> menor estado do mesmo ciclo. Estados fora de ciclo não aparecem."""
        vizinhos = {}
        for q, _, p in self.relacoes():
            vizinhos.setdefault(q, set()).add(p)
        alcance = {}
        for q in vizinhos:
            vistos, fila = set(), list(vizinhos[q])
            while fila:
                p = fila.pop()
                if p not in vistos:
                    vistos.add(p)
                    fila.extend(vizinhos.get(p, ()))
            alcance[q] = vistos
        return {q: min(p for p in alcance[q] if q in alcance.get(p, ()))
                for q in vizinhos if q in alcance[q]}

    def _contar_voltas(self, caminho):
        """Ciclo -> quantas vezes o texto passa pelo estado mais visitado dele."""
        voltas = {}
        for q, n in Counter(p for _, _, p in caminho).items():
            if q in self.ciclo:
                voltas[self.ciclo[q]] = max(n, voltas.get(self.ciclo[q], 0))
        return voltas

    def _dependencias(self, textos):
        """[(trecho, trecho, propriedade, quase sempre exata)] que os pares do treino têm em excesso."""
        moldura = self.hipotese.moldura
        lidos = [t for o, t in map(moldura._cortar, textos) if o == moldura.ordem]
        livres = sorted(set(moldura.variavel.values()))
        saida = []
        for n, i in enumerate(livres):
            for j in livres[n + 1:]:
                a, b = [t[i] for t in lidos], [t[j] for t in lidos]
                for nome, medir in PROPRIEDADES.items():
                    reais = [medir(p, q) for p, q in zip(a, b)]
                    # Referência do acaso: os mesmos trechos com os pares deslocados.
                    acaso = [mean(medir(p, q) for p, q in zip(a, b[k:] + b[:k]))
                             for k in range(1, min(len(b), 21))]
                    if len(acaso) > 4 and mean(reais) > mean(acaso) + DESVIOS * pstdev(acaso) + .02:
                        exata = sum(v == 1 for v in reais) >= QUASE_SEMPRE * len(reais)
                        saida.append((i, j, nome, exata))
        return saida

    @staticmethod
    def _contagens(textos):
        """[(c, d, maior)]: caracteres sempre na mesma quantidade, com três ou mais quantidades vistas."""
        total = [Counter(x) for x in textos]
        series = {}
        for c in sorted(set().union(*total)):
            serie = tuple(t[c] for t in total)
            if len(set(serie)) >= 3:
                series[c] = serie
        nomes = list(series)
        return [(c, d, max(series[c])) for n, c in enumerate(nomes) for d in nomes[n + 1:]
                if sum(a == b for a, b in zip(series[c], series[d])) >= QUASE_SEMPRE * len(textos)]

    def explicar(self, x):
        """(resposta, motivo). O motivo diz qual sinal decidiu."""
        if not self.estrutura:
            return None, 'sem estrutura'
        caminho = self.analisar(x)
        contagem = Counter(x)
        if caminho is None:
            if self.contagens and all(contagem[c] == contagem[d] for c, d, _ in self.contagens) and any(
                    contagem[c] > maior for c, _, maior in self.contagens):
                return None, 'contagem além do treino'
            return False, 'gramática'
        if self.dependencias:
            trechos = self.hipotese.moldura._cortar(x)[1]
            if any(exata and PROPRIEDADES[nome](trechos[i], trechos[j]) != 1
                   for i, j, nome, exata in self.dependencias):
                return False, 'propriedade violada'
            return None, 'dependência sem explicação'
        for c, n in self._contar_voltas(caminho).items():
            vistas = self.voltas.get(c, {0})
            if n > max(vistas) and len(vistas) < 3:
                return None, 'repetição não demonstrada'
        return True, 'gramática'

    def responder(self, x):
        return self.explicar(x)[0]

    def bytes_modelo(self):
        return (super().bytes_modelo() + 4 * len(self.dependencias) + 3 * len(self.voltas) +
                sum(len((c + d).encode('utf-8', 'surrogateescape')) + 2 for c, d, _ in self.contagens))
