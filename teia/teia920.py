"""Caminhos relacionais explicitamente limitados sobre uma fotografia."""
from dataclasses import dataclass
from itertools import islice

from teia690 import _chave_relacional, _validar_textos
from teia740 import LIMITE_INTERMEDIARIOS, Premissa
from teia820 import FotografiaContextual
from teia900 import Teia as Base


@dataclass(frozen=True)
class CaminhoRelacional:
    estado: str
    premissas: tuple[Premissa, ...] = ()
    expansoes: int = 0


def consultar_caminho(foto, chave, relacoes, *, orcamento=4096):
    c,a,r,b = _chave_relacional(chave)
    relacoes = tuple(islice(relacoes, 9))
    if (type(foto) is not FotografiaContextual or foto.contexto != c
            or not 1 <= len(relacoes) <= 8 or type(orcamento) is not int or not 1 <= orcamento <= 4096):
        raise ValueError('Fotografia, sequência ou orçamento inválido')
    _validar_textos(*relacoes)
    direto = foto.consultar_lote(((c,a,r,b),), ())[0]
    if direto.estado != 'desconhecida':
        return CaminhoRelacional(direto.estado)

    expansoes = 0
    truncado = False

    def procurar(origem, etapa):
        nonlocal expansoes, truncado
        relacao = relacoes[etapa]
        vizinhos = foto._saidas.get((origem, relacao), ())
        truncado |= len(vizinhos) > LIMITE_INTERMEDIARIOS
        for destino in vizinhos[:LIMITE_INTERMEDIARIOS]:
            if expansoes == orcamento:
                truncado = True
                return None
            expansoes += 1
            if etapa + 1 == len(relacoes):
                if destino != b:
                    continue
                resto = ()
            else:
                resto = procurar(destino, etapa + 1)
                if resto is None:
                    continue
            testemunha = foto._estados[origem, relacao, destino][1]
            return (Premissa((c, origem, relacao, destino), *testemunha), *resto)
        return None

    prova = procurar(a, 0)
    if prova is not None:
        return CaminhoRelacional('derivada', prova, expansoes)
    return CaminhoRelacional('limite' if truncado else 'desconhecida', expansoes=expansoes)


class Teia(Base):
    consultar_caminho = staticmethod(consultar_caminho)
