"""Composição de exceções aprendidas e sondas de transferência."""
from dataclasses import dataclass

from teia690 import _chave_relacional, _validar_textos
from teia740 import Premissa, Prova
from teia780 import ModeloMultimarcador
from teia790 import PlanoTransferencia, RegistroComTransferencia, Teia as Base


@dataclass(frozen=True)
class LeituraIntegrada:
    estado: str
    prova: Prova | None = None
    marcador: Premissa | None = None
    sonda: tuple[str, str, str, str] | None = None


class RegistroIntegrado(RegistroComTransferencia):
    def consultar_integrado(self, chave, modelo, plano):
        chave = _chave_relacional(chave)
        if (type(plano) is not PlanoTransferencia or type(modelo) is not ModeloMultimarcador
                or modelo.regra != plano.regra or chave[0] in plano.referencias
                or chave[1:] in plano.sondas
                or type(modelo.valores) is not tuple or len(modelo.valores) > 4):
            raise ValueError('Plano e modelo incompatíveis')
        _validar_textos(modelo.atributo, *modelo.valores)
        self._db.execute('BEGIN')
        try:
            leitura = self._marcadores_snapshot(chave, modelo)
            if leitura.estado == 'derivada':
                falha = self._falha_sondas_snapshot(chave[0], plano)
                if falha is not None:
                    return LeituraIntegrada(falha.estado, sonda=falha.falha)
            return LeituraIntegrada(leitura.estado, leitura.prova, leitura.marcador)
        finally:
            self._db.rollback()


class Teia(Base):
    abrir_registro_integrado = staticmethod(RegistroIntegrado)
