"""Triagem opt-in da atividade inicial para CSR nativo."""
from teia680 import LoteRelacional
from teia700 import Teia as Base


class LoteTriado(LoteRelacional):
    """Reaproveita a política v68 quando a atividade inicial é baixa."""

    def _propagar(self, estado, rodadas, estrategia):
        if estrategia == 'adaptativa' and self._nativo:
            ocupados = len(estado) - estado.count(b'\x00')
            if ocupados > max(8, self._csr.n // 128):
                estrategia = 'csr'
        return super()._propagar(estado, rodadas, estrategia)


class Teia(Base):
    preparar_lote_triado = staticmethod(LoteTriado)
