"""v136 — a TEIA aprende um pedido novo com menos exemplos, usando o que já sabe sobre as palavras.

É o aprendizado da v116 (um peso por traço da frase, corrigido quando erra), com três mudanças:
- palavra comum ("o", "para", "por favor") vale menos que palavra rara ("despertador");
- a frase também acende, mais fraco, as palavras parecidas com as dela ("alarme" acende "despertador");
- o começo da palavra (5 letras) pesa um pouco mais que a palavra inteira.
A tabela `palavras136.json.gz` traz quantas vezes cada palavra aparece e as parecidas. Saiu do TaPaCo, frases de
pessoas do Tatoeba agrupadas pelo sentido (CC BY 2.0), por `auditoria136/tabela.py.txt`.
Só biblioteca padrão; nada de rede.
"""
from collections import defaultdict
import gzip
import json
import math
from pathlib import Path
import random
import re

TABELA = Path(__file__).resolve().parent / 'palavras136.json.gz'
COMECO = 1.5
VOLTAS = 6


def palavras(frase):
    return re.sub(r'[.,;:!?"]+(?=\s|$)', '', frase.lower()).split()


class Lexico:
    """`parecidas=False` guarda só a frequência das palavras (é um dos controles da prova)."""

    def __init__(self, caminho=TABELA, parecidas=True):
        with gzip.open(caminho, 'rt', encoding='utf-8') as arq:
            dados = json.load(arq)
        self.grupos, self.vezes = dados['grupos'], dados['vezes']
        self.parecidas = dados['parecidas'] if parecidas else {}

    def valor(self, palavra):
        """De 0 (está em toda frase) a 1 (nunca vista)."""
        return min(1.0, math.log((self.grupos + 1) / (self.vezes.get(palavra, 0) + 1)) / math.log(self.grupos + 1))

    def tracos(self, frase):
        x = defaultdict(float)
        for p in sorted(set(palavras(frase))):
            v = self.valor(p)
            x['w' + p] += v
            x['p' + p[:5]] += v * COMECO
            for outra, forca in self.parecidas.get(p, ()):
                x['w' + outra] += forca * v
                x['p' + outra[:5]] += forca * v
        tamanho = math.sqrt(sum(v * v for v in x.values()))
        return {t: v / tamanho for t, v in x.items()} if tamanho else {}


class Modelo:
    """`Modelo(pares, lexico)`; `decidir(frase)` devolve (intenção, certeza)."""

    def __init__(self, pares, lexico):
        self.lexico = lexico
        exemplos = [(lexico.tracos(f), y) for f, y in pares]
        pesos, soma, passo = {}, {}, 1
        ordem, sorteio = list(range(len(exemplos))), random.Random(0)
        for _ in range(VOLTAS):
            sorteio.shuffle(ordem)
            for i in ordem:
                x, y = exemplos[i]
                notas = self._notas(x, pesos)
                certa = notas.pop(y, 0.0)
                rival = max(notas, key=lambda c: (notas[c], c), default=None)
                if certa - notas.get(rival, 0.0) < 1.0:
                    for classe, sinal in ((y, 1), (rival, -1)):
                        if classe is not None:
                            for t, v in x.items():
                                p, s = pesos.setdefault(t, {}), soma.setdefault(t, {})
                                p[classe] = p.get(classe, 0.0) + sinal * v
                                s[classe] = s.get(classe, 0.0) + passo * sinal * v
                passo += 1
        self.pesos = {t: {c: v - soma[t][c] / passo for c, v in p.items()} for t, p in pesos.items()}

    @staticmethod
    def _notas(x, pesos):
        notas = defaultdict(float)
        for t, v in x.items():
            for c, p in pesos.get(t, {}).items():
                notas[c] += v * p
        return notas

    def decidir(self, frase):
        topo = sorted(self._notas(self.lexico.tracos(frase), self.pesos).items(), key=lambda k: (-k[1], k[0]))[:2]
        if not topo:
            return None, 0.0
        return topo[0][0], topo[0][1] - (topo[1][1] if len(topo) > 1 else 0.0)
