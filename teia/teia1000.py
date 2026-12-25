"""Entrada pública para a consolidação experimental QUANTUM v100."""
from teia740 import RegraDeComposicao
from teia750 import ModeloDeExcecao
from teia780 import ModeloMultimarcador
from teia790 import PlanoTransferencia
from teia880 import Hipotese
from teia920 import Teia as Base

__all__ = [
    'Teia', 'Hipotese', 'RegraDeComposicao', 'ModeloDeExcecao',
    'ModeloMultimarcador', 'PlanoTransferencia',
]


class Teia(Base):
    """Entrada consolidada com políticas experimentais de adesão explícita."""
