"""Compose whole semantic clauses, no token prediction."""
from teia330 import Teia as Base
class Teia(Base):
    def responder_composto(self,texto):
        m=self.compreender(texto)
        estado={-1:'Refutado localmente',0:'Indeterminado',1:'Confirmado localmente'}[m['valor']]
        return estado+': '+ ' '.join(self.compor_mensagem(p) for p in m['partes'])
