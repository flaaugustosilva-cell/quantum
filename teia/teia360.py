"""Bounded discovery of shared positive profiles; no fact promotion."""
from collections import defaultdict
from teia350 import Teia as Base
class Teia(Base):
    def descobrir_grupos(self, limite=1000, minimo=2):
        if not 2<=limite<=10000 or not 2<=minimo<=limite: raise ValueError('Limites inválidos')
        rows=self.db.execute("SELECT a,b FROM alegacao WHERE r='possui' GROUP BY a,b HAVING min(s)=1 AND max(s)=1 ORDER BY a,b LIMIT ?",(limite+1,)).fetchall()
        if len(rows)>limite: return {'estado':'limite','grupos':[]}
        perfis=defaultdict(list)
        for a,b in rows: perfis[a].append(b)
        grupos=defaultdict(list)
        for a,p in perfis.items(): grupos[tuple(p)].append(a)
        return {'estado':'observado','grupos':[{'atributos':list(p),'membros':m} for p,m in sorted(grupos.items()) if len(m)>=minimo]}
