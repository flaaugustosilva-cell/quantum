"""Linhas de base da v112: busca da pergunta mais parecida e regras escritas à mão."""
import importlib.util
from pathlib import Path

from perguntas import MANUAL, NENHUM, SEM_COMANDO, resposta

_v111 = importlib.util.spec_from_file_location('linha_de_base_v111', Path(__file__).resolve().parent.parent
                                               / 'auditoria111' / 'linha_de_base.py')
V111 = importlib.util.module_from_spec(_v111)
_v111.loader.exec_module(V111)


def _gramas(frase):
    t = ' ' + frase.lower() + ' '
    return {t[i:i + 4] for i in range(len(t) - 3)}


class Busca:
    """Responde como a pergunta de treino mais parecida (pedaços de quatro letras em comum)."""

    def __init__(self, pares):
        self.pares = [(f, a, _gramas(f)) for f, a in pares]

    def responder(self, pergunta):
        g = _gramas(pergunta)
        _, (tipo, comando), _ = max(self.pares, key=lambda p: (len(g & p[2]) / len(g | p[2]), p[0]))
        return resposta(tipo, comando)


class Regras:
    """Nome do comando escrito na pergunta; se não houver, as palavras-chave da v111; sem nenhuma,
    diz que não há comando."""

    def __init__(self, pares=None):
        self.nomes = sorted(MANUAL, key=len, reverse=True)

    def responder(self, pergunta):
        baixo = ' ' + pergunta.lower().replace('?', ' ').replace('.', ' ').replace(',', ' ') + ' '
        for nome in self.nomes:
            if f' {nome} ' in baixo:
                return resposta('como', nome)
        for chaves, comando in V111.REGRAS:
            if any(c in baixo for c in chaves):
                comando = 'checar link' if comando == 'checar link?' else comando
                return resposta('como', comando)
        return SEM_COMANDO
