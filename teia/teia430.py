"""v43: hierarchy of observed shared profiles, never universal classes."""
from teia420 import Teia as Base
class Teia(Base):
    def hierarquia_observada(self,limite=1000,minimo=2,max_grupos=128):
        if not 1<=max_grupos<=128:raise ValueError('Limite')
        d=self.descobrir_grupos(limite,minimo)
        if d['estado']!='observado' or len(d['grupos'])>max_grupos:
            return {'estado':'limite','grupos':[],'arestas':[]}
        g=d['grupos'];p=[set(x['atributos']) for x in g]
        # Keep only immediate observed subset relationships.
        menores=[{j for j in range(len(p)) if p[j]<s} for s in p]
        arestas=[(i,j) for i,js in enumerate(menores) for j in sorted(js)
                 if not any(j in menores[k] for k in js if k!=j)]
        return {'estado':'observado','grupos':g,'arestas':arestas}
