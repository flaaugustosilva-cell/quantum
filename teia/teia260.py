"""v26: parallel, synchronous associative activation, not logical truth.
Packed state: two bits per activation (0..3). No dependency on language models.
"""
from array import array
from bisect import bisect_left
import ctypes as ct
from pathlib import Path
from teia250 import Teia as Base

class TeiaCompacta:
    """Snapshot of verified influence/inhibition relations. One immutable
    incoming CSR graph shared by workers. Python fallback, opt-in native code.
    """
    def __init__(self,ids,offset,origem,peso,*,_transferir=False):
        # These private arrays are never returned to client code; C reads only.
        if _transferir and all(isinstance(a,array) and a.typecode==c for a,c in zip((ids,offset,origem,peso),'qIIb')):
            self._ids,self._offset,self._origem,self._peso=ids,offset,origem,peso
        else:
            self._ids=array('q',ids);self._offset=array('I',offset)
            self._origem=array('I',origem);self._peso=array('b',peso)
        n=len(self._ids); m=len(self._origem)
        if self._ids.itemsize!=8 or self._offset.itemsize!=4:raise RuntimeError('Tipos incompatíveis')
        if not 1<=n<=1_000_000 or m>8_000_000:raise ValueError('Limite do grafo')
        if any(self._ids[i]>=self._ids[i+1] for i in range(n-1)):raise ValueError('IDs não ordenados')
        if len(self._offset)!=n+1 or len(self._peso)!=m or self._offset[0]!=0 or self._offset[-1]!=m:
            raise ValueError('CSR inválido')
        if any(self._offset[i]>self._offset[i+1] for i in range(n)) or any(i>=n for i in self._origem) or any(p not in (-1,1) for p in self._peso):
            raise ValueError('Aresta inválida')
        self.n=n; self.m=m; self.tamanho=(n+3)//4
        self._motor=None
    @property
    def bytes_dados(self):
        """Array payload + one packed state, excluding Python/allocator overhead."""
        return sum(len(a)*a.itemsize for a in (self._ids,self._offset,self._origem,self._peso))+self.tamanho
    def indice(self,id_):
        i=bisect_left(self._ids,id_)
        if i>=self.n or self._ids[i]!=id_:raise ValueError('ID ausente do snapshot')
        return i
    def estado(self,sementes):
        x=bytearray(self.tamanho)
        for id_,v in sementes.items():
            if not isinstance(v,int) or not 0<=v<=3:raise ValueError('Ativação inválida')
            i=self.indice(id_); x[i//4]|=v<<(2*(i%4))
        return bytes(x)
    @staticmethod
    def _nivel(x,i):return (x[i//4]>>(2*(i%4)))&3
    def nivel(self,x,id_):
        self._validar_estado(x)
        return self._nivel(x,self.indice(id_))
    def _validar_estado(self,x):
        if not isinstance(x,bytes) or len(x)!=self.tamanho or (self.n%4 and x[-1]>>(2*(self.n%4))):
            raise ValueError('Estado empacotado inválido')
    def habilitar_nativo(self,caminho):
        """Explicitly load only a locally built/trusted library; no auto-download."""
        lib=ct.CDLL(str(Path(caminho).resolve()))
        f=lib.rodada260
        f.argtypes=[ct.c_uint32,ct.POINTER(ct.c_uint32),ct.POINTER(ct.c_uint32),ct.POINTER(ct.c_int8),
                    ct.c_char_p,ct.c_void_p,ct.c_int]
        f.restype=None
        # from_buffer avoids rebuilding or copying the graph for each round.
        ponteiros=((ct.c_uint32*len(self._offset)).from_buffer(self._offset),
                   (ct.c_uint32*len(self._origem)).from_buffer(self._origem),
                   (ct.c_int8*len(self._peso)).from_buffer(self._peso))
        self._motor=(lib,f,ponteiros)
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
                s+=self._peso[k]*nivel(x,self._origem[k])
            y[i//4]|=max(0,min(3,s))<<(2*(i%4))
        return bytes(y)
    def propagar(self,x,rodadas,trabalhadores=1,nativo=False):
        if type(rodadas)!=int or not 1<=rodadas<=256:raise ValueError('Limite de rodadas')
        for _ in range(rodadas):x=self.rodada(x,trabalhadores,nativo)
        return x

class Teia(Base):
    def teia_compacta(self,max_n=1_000_000,max_m=8_000_000):
        """Build one snapshot from the SQLite graph, never from unverified claims."""
        if not 1<=max_n<=1_000_000 or not 0<=max_m<=8_000_000:raise ValueError('Limites inválidos')
        if self.db.in_transaction:raise ValueError('Transação aberta')
        self.db.execute('BEGIN')
        try:
            ids=array('q',(i for i, in self.db.execute('SELECT id FROM conceito ORDER BY id LIMIT ?',(max_n+1,))))
            if not ids or len(ids)>max_n:raise ValueError('Limite de conceitos')
            offset=array('I',[0]); origem=array('I');peso=array('b')
            dest=0
            for a,b,r in self.db.execute("""SELECT a,b,r FROM fato WHERE sinal=1
                  AND r IN ('influencia','inibe') ORDER BY b,a,r LIMIT ?""",(max_m+1,)):
                if len(origem)>=max_m:raise ValueError('Limite de arestas')
                j=bisect_left(ids,b);i=bisect_left(ids,a)
                if j>=len(ids) or ids[j]!=b or i>=len(ids) or ids[i]!=a:raise ValueError('ID inconsistente')
                while dest<j:offset.append(len(origem));dest+=1
                origem.append(i);peso.append(1 if r=='influencia' else -1)
            while len(offset)<len(ids)+1:offset.append(len(origem))
            return TeiaCompacta(ids,offset,origem,peso,_transferir=True)
        finally:self.db.rollback()
