"""Integrated controlled-language experimental interface."""
from teia390 import Teia as Base
class Teia(Base):
    def ciclo(self,texto):
        if texto.endswith('?'):
            q=self.traduzir_parafrase(texto)
            if q:
                resultado=super().ciclo(q)
                resultado['interpretacao_hipotetica']=q
                resultado['resposta']='Interpretação sugerida, não confirmada: '+resultado['resposta']
                return resultado
        return super().ciclo(texto)
