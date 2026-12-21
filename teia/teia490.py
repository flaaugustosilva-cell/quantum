"""v49: one consistent evaluation snapshot, one union-seeded propagation per question."""
from array import array
from bisect import bisect_left
import heapq
from pathlib import Path
from teia480 import Teia as Base
from teia270 import TeiaCompacta,_INIBE
from teia240 import extrair_controlado
from teia30 import normal

class Teia(Base):
    def _consultar_snapshot(self,pergunta):
        """Read-only snapshot. Distinguishes registered facts from source claims.
        Truth is relative to the local database, not verification of the world.
        """
        if len(pergunta)>512:raise ValueError('Pergunta longa')
        q=normal(pergunta)
        if q.endswith('?'):q=q[:-1]
        a,r,b,s=extrair_controlado(q)
        # Use exactly the same proposition for fact and claim evaluation.
        try:i,j=self.id(a),self.id(b)
        except ValueError:
            return {'proposicao':(a,r,b,s),'estado':'ambíguo','valor':0,'origem':None,
                    'alegacoes':None,'fontes':[],'total_fontes':0}
        # Query once for both counts; claim keys are literal, not alias-folded.
        cont=dict(self.db.execute("SELECT s,count(*) FROM alegacao WHERE a=? AND r=? AND b=? GROUP BY s",(a,r,b)))
        p,n=cont.get(s,0),cont.get(-s,0)
        info={'favoraveis':p,'contrarias':n}
        valor=0;origem=None;fontes=[];total_fontes=0
        if i is not None and j is not None:
            row=self.db.execute('SELECT sinal FROM fato WHERE a=? AND r=? AND b=?',(i,r,j)).fetchone()
            if row is not None:
                valor=row[0]*s;origem='registro'
                total_fontes=self.db.execute('SELECT count(*) FROM fonte WHERE a=? AND r=? AND b=?',(i,r,j)).fetchone()[0]
                fontes=[f for f, in self.db.execute('SELECT origem FROM fonte WHERE a=? AND r=? AND b=? ORDER BY origem LIMIT 8',(i,r,j))]
            elif i!=j:
                # Reflexive interpretation varies by relation: abstain on
                # self-reference unless explicitly recorded.
                valor=self.consultar_ids(i,r,j,s)
                if valor:origem='dedução local'
        estado=('confirmado localmente' if valor==1 else 'refutado localmente' if valor==-1 else
                'alegações conflitantes' if p and n else 'somente alegações' if p or n else 'desconhecido')
        return {'proposicao':(a,r,b,s),'estado':estado,'valor':valor,'origem':origem,
                'alegacoes':info,'fontes':fontes,'total_fontes':total_fontes}

    def _compacta_snapshot(self,max_n=1_000_000,max_m=8_000_000):
        if not 1<=max_n<=1_000_000 or not 0<=max_m<=8_000_000:raise ValueError('Limites inválidos')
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
    def consultar_mensagem(self,pergunta):
        if self.db.in_transaction:raise ValueError('Transação aberta')
        self.db.execute('BEGIN')
        try:return self._consultar_snapshot(pergunta)
        finally:self.db.rollback()
    def avaliar_integrado(self,texto,*,rodadas=2,limite=8,biblioteca=None,trabalhadores=1):
        if type(rodadas)!=int or not 1<=rodadas<=8 or type(limite)!=int or not 1<=limite<=32:
            raise ValueError('Limites inválidos')
        if self.db.in_transaction:raise ValueError('Transação aberta')
        if type(trabalhadores)!=int or not 1<=trabalhadores<=8 or (biblioteca is None and trabalhadores!=1):
            raise ValueError('Configuração de trabalhadores inválida')
        if biblioteca is not None:biblioteca=str(Path(biblioteca).resolve())
        marca=(self.db.total_changes,self.db.execute('PRAGMA data_version').fetchone()[0],biblioteca)
        self.db.execute('BEGIN')
        novo_estado=None;g=None
        try:
            grupos=self.interpretar_pergunta(texto)
            sementes=set()
            for grupo in grupos:
                for item in grupo:
                    msg=self._consultar_snapshot(item['pergunta']);item['mensagem']=msg
                    if msg['estado']!='ambíguo':
                        a,r,b,s=msg['proposicao']
                        for nome in (a,b):
                            i=self.id(nome)
                            if i is not None:sementes.add(i)
            m={'valor':max(min(i['mensagem']['valor'] for i in grupo) for grupo in grupos),'grupos':grupos,
               'hipotetica':any(i['interpretacao'] for g2 in grupos for i in g2)}
            contexto=[]
            if sementes:
                g=self._snapshot if self._marca==marca else self._compacta_snapshot()
                if self._marca!=marca and biblioteca is not None:g.habilitar_nativo(biblioteca)
                x=bytearray(self._estado if self._marca==marca and self._estado is not None else bytes(g.tamanho))
                for id_ in sementes:
                    k=g.indice(id_);x[k//4]|=3<<(2*(k%4))
                novo_estado=g.propagar(bytes(x),rodadas,trabalhadores,nativo=biblioteca is not None)
                # Avoid ranking millions of inactive entries individually when possible.
                def candidatos():
                    for j,v in enumerate(novo_estado):
                        if not v:continue
                        for k in range(j*4,min(j*4+4,g.n)):
                            id_=g._ids[k];val=(v>>(2*(k%4)))&3
                            if val and id_ not in sementes:yield val,id_
                contexto=[{'conceito':self.nome(i),'ativacao':v} for v,i in heapq.nlargest(limite,candidatos())]
        finally:self.db.rollback()
        # If an external writer committed during the operation, conservatively
        # refuse this result instead of reusing a possibly mismatched cache.
        depois=(self.db.total_changes,self.db.execute('PRAGMA data_version').fetchone()[0],biblioteca)
        if depois!=marca:
            self.limpar_contexto();raise ValueError('Base modificada durante consulta; tente novamente')
        if g is not None:self._snapshot=g;self._marca=marca;self._estado=novo_estado
        return {'semantica':m,'resposta':self.compor_flexivel(m),'contexto':contexto}
