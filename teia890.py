"""Planejamento de observações para distinguir hipóteses explícitas."""
from dataclasses import dataclass
from fractions import Fraction
from itertools import islice

from teia690 import _chave_relacional
from teia880 import Hipotese, Teia as Base


@dataclass(frozen=True)
class SondaProposta:
    chave: tuple[str, str, str, str]
    custo: int
    eliminacao_garantida: int


def selecionar_sonda(hipoteses, sondas):
    hipoteses = tuple(islice(hipoteses, 17))
    sondas = tuple(islice(sondas, 129))
    if (len(hipoteses) > 16 or len(sondas) > 128
            or any(type(h) is not Hipotese for h in hipoteses)
            or len({h.nome for h in hipoteses}) != len(hipoteses)):
        raise ValueError('Limite de sondas ou hipóteses inválidas')
    previsoes = tuple(dict(h.previsoes) for h in hipoteses)
    vistas = set()
    candidatas = []
    for chave, custo in sondas:
        chave = _chave_relacional(chave)
        if chave in vistas or type(custo) is not int or not 1 <= custo <= 1_000_000:
            raise ValueError('Custo ou chave de sonda inválida')
        vistas.add(chave)
        sinais = [m.get(chave) for m in previsoes]
        reducao = min(sinais.count(1), sinais.count(-1))
        if reducao:
            candidatas.append(SondaProposta(chave,custo,reducao))
    if not candidatas:
        return None
    return min(candidatas, key=lambda p: (-Fraction(p.eliminacao_garantida,p.custo),
                                          -p.eliminacao_garantida,p.custo,p.chave))


class Teia(Base):
    selecionar_sonda = staticmethod(selecionar_sonda)
