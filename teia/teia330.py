"""Controlled conjunctive questions; three-valued evaluation."""
from teia320 import Teia as Base
from teia240 import extrair_controlado
class Teia(Base):
    def compreender(self,texto):
        partes=texto.strip().rstrip('?').split(' e ')
        if not 1<=len(partes)<=8: raise ValueError('Limite de proposições')
        for p in partes: extrair_controlado(p)
        ms=[self.consultar_mensagem(p+'?') for p in partes]
        valores=[m['valor'] for m in ms]
        return {'valor':min(valores),'partes':ms}
