"""Diagnóstico reversível de previsões relacionais assinadas."""
from dataclasses import dataclass
from itertools import islice

from teia690 import _chave_relacional, _validar_textos
from teia870 import RegistroPorUnidades, Teia as Base


@dataclass(frozen=True)
class Hipotese:
    nome: str
    previsoes: tuple

    def __post_init__(self):
        _validar_textos(self.nome)
        if type(self.previsoes) is not tuple or not 1 <= len(self.previsoes) <= 16:
            raise ValueError('Limite de previsões')
        chaves = []
        for chave, sinal in self.previsoes:
            if type(chave) is not tuple or type(sinal) is not int or sinal not in (-1, 1):
                raise ValueError('Previsão inválida')
            chaves.append(_chave_relacional(chave))
        if len(set(chaves)) != len(chaves) or len({k[0] for k in chaves}) != 1:
            raise ValueError('Previsões repetidas ou de contextos distintos')


@dataclass(frozen=True)
class Diagnostico:
    nome: str
    estado: str
    apoios: tuple
    contradicoes: tuple
    indefinidas: tuple


class RegistroComHipoteses(RegistroPorUnidades):
    def diagnosticar_hipoteses(self, hipoteses, atribuicoes):
        hipoteses = tuple(islice(hipoteses, 17))
        atribuicoes = tuple(islice(atribuicoes, 129))
        if (not 1 <= len(hipoteses) <= 16 or len(atribuicoes) > 128
                or any(type(h) is not Hipotese for h in hipoteses)
                or len({h.nome for h in hipoteses}) != len(hipoteses)):
            raise ValueError('Limite, tipo ou nome de hipótese inválido')
        chaves = dict.fromkeys(k for h in hipoteses for k, _ in h.previsoes)
        self._db.execute('BEGIN')
        try:
            return self._diagnosticar_snapshot(hipoteses, atribuicoes, chaves)
        finally:
            self._db.rollback()

    def _diagnosticar_snapshot(self, hipoteses, atribuicoes, chaves):
        codigos = {'sustentada': 1, 'refutada': -1}
        observados = {k: codigos.get(self.consultar_unidades(k, atribuicoes).estado, 0) for k in chaves}
        resultados = []
        for h in hipoteses:
            apoios, contradicoes, indefinidas = [], [], []
            for k, sinal in h.previsoes:
                observado = observados[k]
                destino = indefinidas if not observado else apoios if observado == sinal else contradicoes
                destino.append(k)
            estado = 'contradita' if contradicoes else 'indeterminada' if indefinidas else 'sustentada'
            resultados.append(Diagnostico(h.nome, estado, tuple(apoios),
                                          tuple(contradicoes), tuple(indefinidas)))
        return tuple(resultados)


class Teia(Base):
    abrir_registro_com_hipoteses = staticmethod(RegistroComHipoteses)
