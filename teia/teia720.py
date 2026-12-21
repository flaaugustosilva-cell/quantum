"""Triagem nativa por atividade inicial e grau de saída."""
from teia710 import LoteTriado, Teia as Base


class LoteSensivelAoGrau(LoteTriado):
    def __init__(self, nos, arestas, *, biblioteca=None):
        super().__init__(nos, arestas, biblioteca=biblioteca)
        mascaras = {}
        if self._nativo:
            limiar = max(64, (self._csr.n + self._csr.m) // 128)
            for no, saidas in enumerate(self._saidas):
                if len(saidas) >= limiar:
                    byte, campo = divmod(no, 4)
                    mascaras[byte] = mascaras.get(byte, 0) | (3 << (2 * campo))
        self._mascaras_grau = tuple(mascaras.items())

    def _propagar(self, estado, rodadas, estrategia):
        if estrategia == 'adaptativa' and self._mascaras_grau:
            if any(estado[byte] & mascara for byte, mascara in self._mascaras_grau):
                estrategia = 'csr'
        return super()._propagar(estado, rodadas, estrategia)


class Teia(Base):
    preparar_lote_sensivel_ao_grau = staticmethod(LoteSensivelAoGrau)
