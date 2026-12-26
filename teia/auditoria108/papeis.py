"""Respostas para a v108: o mesmo gerador da v107 (`auditoria107/respostas.py`) com outra divisão
dos papéis das grandezas, porque a divisão da v107 já foi vista.

Desenvolvimento (treino): pede f ou v; premissa λ; falta T.
Retidas (teste final): pede λ ou T; premissa v, f ou T; falta v, f ou λ.
"""
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'auditoria107'))
import respostas  # noqa: E402
from respostas import formal, partes, render, NOMES, UNIDADES  # noqa: E402,F401

DESENVOLVIMENTO = dict(alvos=('f', 'v'), premissas=('λ',), faltas=('T',))
RETIDAS = dict(alvos=('λ', 'T'), premissas=('v', 'f', 'T'), faltas=('v', 'f', 'λ'))


class Instancia(respostas.Instancia):
    def __init__(self, semente, n_treino=60, grupo=DESENVOLVIMENTO):
        self.r = random.Random(f'resp108:{semente}')
        self.grupo = grupo
        treino = [self.resposta(self.r.choice(('valor', 'com', 'falta')), DESENVOLVIMENTO) for _ in range(n_treino)]
        vistos = {}
        for a in treino:
            for p in partes(a):
                vistos.setdefault(formal(p), render(p))
        for v in NOMES:
            vistos.setdefault(v, NOMES[v])
            vistos.setdefault(UNIDADES[v], UNIDADES[v])
        self.treino = sorted(vistos.items())
