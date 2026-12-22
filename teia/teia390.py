"""Recompute hypotheses against current evidence; explicit revision report."""
from teia380 import Teia as Base
class Teia(Base):
    def revisar_alternativas(self,alvo,anteriores):
        atuais=self.avaliar_alternativas(alvo,[h['atributo'] for h in anteriores])
        return [{'atributo':n['atributo'],'antes':a['sinal'],'agora':n['sinal'],'mudou':a['sinal']!=n['sinal'],'avaliacao':n} for a,n in zip(anteriores,atuais)]
