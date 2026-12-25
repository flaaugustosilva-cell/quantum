"""v27: compressed sparse associative snapshot. Same propagation as v26."""
from array import array
from bisect import bisect_left
import ctypes as ct
from pathlib import Path
from teia260 import Teia as Base,TeiaCompacta as Anterior

_INIBE=1<<31
_MASK=_INIBE-1

class TeiaCompacta(Anterior):
    def __init__(self,ids,offset,arestas,*,_transferir=False):
        if isinstance(ids,range) and ids.step==1:
            self._ids=ids
        else:
            self._ids=ids if _transferir and isinstance(ids,array) and ids.typecode=='q' else array('q',ids)
        def buf(a):
            return a if _transferir and isinstance(a,array) and a.typecode=='I' else array('I',a)
        self._offset=buf(offset); self._arestas=buf(arestas)
        n=len(self._ids);m=len(self._arestas)
        if not 1<=n<=1_000_000 or m>8_000_000:raise ValueError('Limite do grafo')
        if self._offset.itemsize!=4 or (isinstance(self._ids,array) and self._ids.itemsize!=8):
            raise RuntimeError('Tipos incompatíveis')
        if isinstance(self._ids,array) and any(self._ids[i]>=self._ids[i+1] for i in range(n-1)):
            raise ValueError('IDs não ordenados')
        if len(self._offset)!=n+1 or self._offset[0]!=0 or self._offset[-1]!=m:
            raise ValueError('CSR inválido')
        if any(self._offset[i]>self._offset[i+1] for i in range(n)) or any((a&_MASK)>=n for a in self._arestas):
            raise ValueError('Aresta inválida')
        self.n=n;self.m=m;self.tamanho=(n+3)//4
        self._motor=None
    @property
    def bytes_dados(self):
        # Payload. A contiguous ID interval needs no per-node ID array.
        return (len(self._ids)*self._ids.itemsize if isinstance(self._ids,array) else 0)+4*(len(self._offset)+len(self._arestas))+self.tamanho
    def indice(self,id_):
        if isinstance(self._ids,range):
            if type(id_)!=int or not self._ids.start<=id_<self._ids.stop:raise ValueError('ID ausente do snapshot')
            return id_-self._ids.start
        return super().indice(id_)
    def habilitar_nativo(self,caminho):
        lib=ct.CDLL(str(Path(caminho).resolve()))
        f=lib.rodada270
        f.argtypes=[ct.c_uint32,ct.POINTER(ct.c_uint32),ct.POINTER(ct.c_uint32),ct.c_char_p,ct.c_void_p,ct.c_int]
        f.restype=None
        ps=((ct.c_uint32*len(self._offset)).from_buffer(self._offset),
            (ct.c_uint32*len(self._arestas)).from_buffer(self._arestas))
        self._motor=(lib,f,ps)
    def rodada(self,x,trabalhadores=1,nativo=False):
        self._validar_estado(x)
        if type(trabalhadores)!=int or not 1<=trabalhadores<=8:raise ValueError('Limite de trabalhadores')
        if nativo:
            if self._motor is None:raise RuntimeError('Motor nativo não carregado')
            _,f,ps=self._motor
            y=ct.create_string_buffer(self.tamanho)
            f(self.n,*ps,x,y,trabalhadores)
            return y.raw
        if trabalhadores!=1:raise ValueError('Paralelismo requer motor nativo')
        y=bytearray(self.tamanho);nivel=self._nivel
        for i in range(self.n):
            s=nivel(x,i)-1
            for k in range(self._offset[i],self._offset[i+1]):
                a=self._arestas[k]
                s+=(1-2*(a>>31))*nivel(x,a&_MASK)
            y[i//4]|=max(0,min(3,s))<<(2*(i%4))
        return bytes(y)

class Teia(Base):
    def teia_compacta(self,max_n=1_000_000,max_m=8_000_000):
        if not 1<=max_n<=1_000_000 or not 0<=max_m<=8_000_000:raise ValueError('Limites inválidos')
        if self.db.in_transaction:raise ValueError('Transação aberta')
        self.db.execute('BEGIN')
        try:
            n,lo,hi=self.db.execute('SELECT count(*),min(id),max(id) FROM conceito').fetchone()
            if not 1<=n<=max_n:raise ValueError('Limite de conceitos')
            if hi-lo+1==n:
                ids=range(lo,hi+1)
                def indice(k):
                    if not lo<=k<=hi:raise ValueError('ID inconsistente')
                    return k-lo
            else:
                ids=array('q',(i for i, in self.db.execute('SELECT id FROM conceito ORDER BY id')))
                def indice(k):
                    i=bisect_left(ids,k)
                    if i>=n or ids[i]!=k:raise ValueError('ID inconsistente')
                    return i
            offset=array('I',[0]);arestas=array('I');dest=0
            for a,b,r in self.db.execute("""SELECT a,b,r FROM fato WHERE sinal=1
                  AND r IN ('influencia','inibe') ORDER BY b,a,r LIMIT ?""",(max_m+1,)):
                if len(arestas)>=max_m:raise ValueError('Limite de arestas')
                j=indice(b)
                while dest<j:offset.append(len(arestas));dest+=1
                arestas.append(indice(a)|(_INIBE if r=='inibe' else 0))
            while len(offset)<n+1:offset.append(len(arestas))
            return TeiaCompacta(ids,offset,arestas,_transferir=True)
        finally:self.db.rollback()
