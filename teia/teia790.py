"""Transferência experimental condicionada a sondas concordantes."""
from dataclasses import dataclass

from teia690 import _chave_relacional, _validar_textos
from teia740 import Prova, RegraDeComposicao
from teia780 import RegistroMultimarcador, Teia as Base


@dataclass(frozen=True)
class PlanoTransferencia:
    regra: RegraDeComposicao
    referencias: tuple[str, ...]
    sondas: tuple[tuple[str, str, str], ...]

    def __post_init__(self):
        if (type(self.regra) is not RegraDeComposicao or type(self.referencias) is not tuple
                or not 2 <= len(self.referencias) <= 8 or type(self.sondas) is not tuple
                or not 1 <= len(self.sondas) <= 8):
            raise ValueError('Plano inválido')
        _validar_textos(*self.referencias)
        for sonda in self.sondas:
            if type(sonda) is not tuple or len(sonda) != 3:
                raise ValueError('Sonda inválida')
            _validar_textos(*sonda)
        if len(set(self.referencias)) != len(self.referencias) or len(set(self.sondas)) != len(self.sondas):
            raise ValueError('Referência ou sonda duplicada')


@dataclass(frozen=True)
class Transferencia:
    estado: str
    prova: Prova | None = None
    falha: tuple[str, str, str, str] | None = None


class RegistroComTransferencia(RegistroMultimarcador):
    def consultar_transferencia(self, chave, plano):
        chave = _chave_relacional(chave)
        if type(plano) is not PlanoTransferencia or chave[0] in plano.referencias or chave[1:] in plano.sondas:
            raise ValueError('Transferência requer alvo distinto da referência e das sondas')
        self._db.execute('BEGIN')
        try:
            resultado = self._derivar_snapshot(chave, (plano.regra,))
            if resultado.prova is None:
                return Transferencia(resultado.estado)
            return self._falha_sondas_snapshot(chave[0], plano) or Transferencia('derivada', resultado.prova)
        finally:
            self._db.rollback()


    def _falha_sondas_snapshot(self, alvo, plano):
        for sonda in plano.sondas:
            referencia = (plano.referencias[0], *sonda)
            esperado = self.consultar(referencia).estado
            if esperado not in ('sustentada', 'refutada'):
                return Transferencia('referencia_indeterminada', falha=referencia)
            for contexto in plano.referencias[1:]:
                k = (contexto, *sonda)
                if self.consultar(k).estado != esperado:
                    return Transferencia('referencia_divergente', falha=k)
            destino = (alvo, *sonda)
            observado = self.consultar(destino).estado
            if observado != esperado:
                estado = ('alvo_indeterminado' if observado in ('desconhecida', 'contraditória')
                          else 'alvo_divergente')
                return Transferencia(estado, falha=destino)
        return None


class Teia(Base):
    abrir_registro_com_transferencia = staticmethod(RegistroComTransferencia)
