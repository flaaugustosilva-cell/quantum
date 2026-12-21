"""Evaluate competing hypotheses without mutating knowledge."""
from teia370 import Teia as Base
class Teia(Base):
    def avaliar_alternativas(self,alvo,atributos):
        atributos=list(dict.fromkeys(atributos))
        if not 1<=len(atributos)<=8:raise ValueError('Limite de alternativas')
        return [{'atributo':b,**self.inferir_atributo(alvo,b)} for b in atributos]
