"""Fast structured lookup, preserving the V20 database and semantics."""
from teia200 import Teia as Base
from teia30 import TRANS

class Teia(Base):
    def consultar_ids(self,a,r,b,s=1):
        if s not in (-1,1): raise ValueError('Polaridade inválida')
        # One indexed SQL query; no text parsing or Python object graph.
        row=self.db.execute('SELECT sinal FROM fato WHERE a=? AND r=? AND b=?',(a,r,b)).fetchone()
        if row is not None:return row[0]*s
        if r in TRANS:
            if a==b:return -s
            if self.caminho(a,r,b):return s
            if self.caminho(b,r,a):return -s
        return 0
