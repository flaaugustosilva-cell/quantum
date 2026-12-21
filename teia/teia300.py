"""v30: bounded session context; invalidate snapshots on database changes."""
from teia290 import Teia as Base
import heapq

class Teia(Base):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw)
        self.limpar_contexto()
    def limpar_contexto(self):
        self._snapshot=None; self._marca=None; self._estado=None
    def contexto_relacional(self,pergunta,rodadas=2,limite=8,biblioteca=None,trabalhadores=1):
        if type(rodadas) is not int or not 1<=rodadas<=8 or type(limite) is not int or not 1<=limite<=32:
            raise ValueError('Limites inválidos')
        m=self.consultar_mensagem(pergunta); m['contexto_associativo']=[]
        if m['estado']=='ambíguo':return m
        a,r,b,s=m['proposicao']
        sementes={i:3 for nome in (a,b) if (i:=self.id(nome)) is not None}
        if not sementes:return m
        marca=(self.db.total_changes,self.db.execute('PRAGMA data_version').fetchone()[0],biblioteca)
        if marca!=self._marca:
            self.limpar_contexto(); g=self.teia_compacta()
            if biblioteca is not None:g.habilitar_nativo(biblioteca)
            self._snapshot=g; self._marca=marca
        g=self._snapshot
        x=bytearray(self._estado or bytes(g.tamanho))
        for i in sementes:
            k=g.indice(i); x[k//4]|=3<<(2*(k%4))
        x=bytes(x)
        for _ in range(rodadas):x=g.rodada(x,trabalhadores,nativo=biblioteca is not None)
        self._estado=x
        candidatos=((g._nivel(x,k),i) for k,i in enumerate(g._ids) if i not in sementes and g._nivel(x,k)>0)
        m['contexto_associativo']=[{'conceito':self.nome(i),'ativacao':v} for v,i in heapq.nlargest(limite,candidatos)]
        return m
