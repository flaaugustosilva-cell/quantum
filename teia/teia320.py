"""Shared observed properties, not universal class assertions."""
from teia310 import Teia as Base
class Teia(Base):
    def abstrair(self,nomes):
        nomes=list(dict.fromkeys(nomes))
        if not 2<=len(nomes)<=64: raise ValueError('Grupo inválido')
        perfis=[self.perfil_alegado(n) for n in nomes]
        comuns=set.intersection(*(set(b for b,s in p.items() if s==1) for p in perfis))
        return {'estado':'perfil observado','amostra':nomes,'atributos':sorted(comuns)}
