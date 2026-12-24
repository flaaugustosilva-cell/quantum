"""Bounded integrated entry point; explicit writes only."""
from teia340 import Teia as Base
class Teia(Base):
    def ciclo(self,texto):
        if texto.startswith(':documento '):
            fonte,doc=texto[11:].split('|',1)
            n,r=self.aprender_documento(doc,fonte)
            return {'resposta':f'{n} alegações aceitas; {len(r)} recusadas.','contexto':[]}
        if texto.endswith('?'):
            try:
                resposta=self.responder_composto(texto)
                contexto=[]
                for p in texto.rstrip('?').split(' e '):
                    contexto.extend(self.contexto_relacional(p+'?')['contexto_associativo'])
                return {'resposta':resposta,'contexto':contexto}
            except ValueError as e: return {'resposta':'Não interpretado: '+str(e),'contexto':[]}
        return {'resposta':self.conversar(texto),'contexto':[]}
