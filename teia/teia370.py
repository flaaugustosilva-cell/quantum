"""Supervised relation paraphrases, kept in session, not facts."""
import re
from teia360 import Teia as Base
from teia240 import extrair_controlado
from teia30 import normal
class Teia(Base):
    def __init__(self,*a,**k):
        super().__init__(*a,**k); self.parafrases={}
    def observar_parafrase(self,frase,referencia):
        a,r,b,s=extrair_controlado(referencia)
        m=re.fullmatch(re.escape(a)+r' ([^\W\d_]+) '+re.escape(b),normal(frase))
        if not m or s!=1: raise ValueError('Exemplo inválido')
        verbo=m[1]
        try: extrair_controlado(frase)
        except ValueError: pass
        else: raise ValueError('Relação já reconhecida')
        if verbo in ('não','talvez','pode','deve','ou','e','sem'): raise ValueError('Verbo inválido')
        if verbo not in self.parafrases and len(self.parafrases)>=128: raise ValueError('Limite')
        exemplos=self.parafrases.setdefault(verbo,{})
        if r not in exemplos: exemplos[r]=set()
        if len(exemplos[r])<32: exemplos[r].add((a,b))
    def traduzir_parafrase(self,frase):
        q=normal(frase).rstrip('?'); partes=q.split()
        if len(partes)!=3:return None
        a,v,b=partes; e=self.parafrases.get(v,{})
        if len(e)!=1:return None
        r,pares=next(iter(e.items()))
        if len({x for x,y in pares})<2 or len({y for x,y in pares})<2:return None
        candidata=f'{a} {r} {b}'
        try:extrair_controlado(candidata)
        except ValueError:return None
        return candidata+'?'
