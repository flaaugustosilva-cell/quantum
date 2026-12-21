"""Incrementos 11–20, compatíveis com a base 10. Sem dependências externas."""
from teia100 import Teia as Base
from teia30 import normal, TRANS, REL
from array import array
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sqlite3, re

class V11(Base):
    def __init__(self, arquivo=':memory:'):
        super().__init__(arquivo)
        self.db.execute('PRAGMA cache_size=-2048')
        self.db.execute('PRAGMA temp_store=FILE')
    def carregar(self, frases, lote=100):
        if not 1<=lote<=1000: raise ValueError('Lote inválido')
        n=0; buf=[]
        for frase in frases:
            buf.append(frase)
            if len(buf)==lote: n+=self.aprender(';'.join(buf));buf.clear()
        if buf:n+=self.aprender(';'.join(buf))
        return n

class V12(V11):
    def candidatos_flexao(self, forma):
        forma=normal(forma); i=self.id(forma)
        if i is not None:return (i,)
        base=self.sugerir_base(forma)
        i=self.id(base) if base else None
        return (i,) if i is not None else ()
    def consultar_flexao(self, texto):
        a,r,b,s=self.parse(texto,True)
        aa,bb=self.candidatos_flexao(a),self.candidatos_flexao(b)
        if not aa or not bb:return 'Indeterminado: conceito não identificado.'
        return ('Interpretação morfológica hipotética. ' if self.id(a) is None or self.id(b) is None else '')+self.consulta_semantica((aa[0],r,bb[0],s))

class V13(V12):
    def perfil(self, nome):
        i=self.id(nome)
        if i is None:return array('Q')
        return array('Q',(b for b, in self.db.execute("SELECT b FROM fato WHERE a=? AND r='possui' AND sinal=1 ORDER BY b",(i,))))
    def similaridade(self,a,b):
        x,y=self.perfil(a),self.perfil(b);i=j=n=0
        while i<len(x) and j<len(y):
            if x[i]==y[j]:n+=1;i+=1;j+=1
            elif x[i]<y[j]:i+=1
            else:j+=1
        u=len(x)+len(y)-n
        return n/u if u else None

class V14(V13):
    def descobrir_grupos(self, minimo=2, limite=100):
        if not 2<=minimo or not 1<=limite<=1000:raise ValueError('Limites inválidos')
        return [(self.nome(b),n) for b,n in self.db.execute("SELECT b,count(*) n FROM fato WHERE r='possui' AND sinal=1 GROUP BY b HAVING n>=? ORDER BY n DESC,b LIMIT ?",(minimo,limite))]

class V15(V14):
    def avaliar_sem(self, sem):
        i,r,j,s=sem
        row=self.db.execute('SELECT sinal FROM fato WHERE a=? AND r=? AND b=?',(i,r,j)).fetchone()
        if row:return row[0]*s
        if r in TRANS:
            if i==j or self.caminho(j,r,i):return -s
            if self.caminho(i,r,j):return s
        return 0
    def comparar_interpretacoes(self, frases):
        if len(frases)>128:raise ValueError('Limite de interpretações')
        if self.db.in_transaction:raise ValueError('Transação aberta')
        self.db.execute('BEGIN')
        try:return [(f,self.atomica(f)) for f in frases]
        finally:self.db.rollback()

class V16(V15):
    def explicar(self, frase):
        a,r,b,s=self.parse(frase,True);i,j=self.id(a),self.id(b)
        if i is None or j is None:return {'estado':0,'tipo':'desconhecido','fontes':[]}
        v=self.avaliar_sem((i,r,j,s)); row=self.db.execute('SELECT sinal FROM fato WHERE a=? AND r=? AND b=?',(i,r,j)).fetchone()
        if row:
            fontes=[x[0] for x in self.db.execute('SELECT origem FROM fonte WHERE a=? AND r=? AND b=? ORDER BY origem',(i,r,j))]
            return {'estado':v,'tipo':'registro','fontes':fontes}
        trilha=(self.caminho(i,r,j) or self.caminho(j,r,i)) if r in TRANS else []
        return {'estado':v,'tipo':'dedução' if v else 'desconhecido','trilha':[self.nome(k) for k in trilha],'fontes':[]}

class V17(V16):
    def comparar_conceitos(self,a,b,limite=32):
        if not 1<=limite<=128:raise ValueError('Limite inválido')
        i,j=self.id(a),self.id(b)
        if i is None or j is None:return 'Conceito desconhecido.'
        comuns=self.db.execute("SELECT c.nome FROM fato f JOIN fato g ON f.b=g.b AND f.r=g.r JOIN conceito c ON c.id=f.b WHERE f.a=? AND g.a=? AND f.r='possui' AND f.sinal=1 AND g.sinal=1 ORDER BY c.nome LIMIT ?",(i,j,limite+1)).fetchall()
        return f'{self.nome(i)} e {self.nome(j)} compartilham: '+(', '.join(x[0] for x in comuns[:limite]) if comuns else 'nenhuma propriedade positiva registrada em comum')+('. Há mais.' if len(comuns)>limite else '.')

class V18(V17):
    def backup(self,destino):
        p=Path(destino)
        if self.db.in_transaction:raise ValueError('Transação aberta')
        if p.exists():raise FileExistsError(p)
        with p.open('xb'):pass
        try:
            from contextlib import closing
            with closing(sqlite3.connect(p)) as out:
                self.db.backup(out)
                if out.execute('PRAGMA integrity_check').fetchone()[0]!='ok':raise ValueError('Backup inválido')
        except BaseException:
            p.unlink(missing_ok=True);raise
        return p

class V19(V18):
    def lote_paralelo(self,frases,trabalhadores=2):
        # Snapshot imutável em memória; cada worker tem conexão independente.
        # Custo de cópia explícito: opção experimental, não padrão.
        if not 1<=trabalhadores<=4 or len(frases)>128:raise ValueError('Limites inválidos')
        if self.db.in_transaction:raise ValueError('Transação aberta')
        if not frases:return []
        dados=self.db.serialize()
        def tarefa(parte):
            t=V18()
            try:
                t.db.deserialize(dados);t.db.execute('PRAGMA query_only=ON')
                t.foco=self.foco
                return [t.atomica(f) for f in parte]
            finally:t.close()
        blocos=[frases[i:i+max(1,(len(frases)+trabalhadores-1)//trabalhadores)] for i in range(0,len(frases),max(1,(len(frases)+trabalhadores-1)//trabalhadores))]
        with ThreadPoolExecutor(max_workers=trabalhadores) as pool:return [v for bloco in pool.map(tarefa,blocos) for v in bloco]

class V20(V19):
    def responder(self,texto):
        q=normal(texto).rstrip('?')
        try:
            if q.startswith('comparar ') and ' com ' in q:return self.comparar_conceitos(*q[9:].split(' com ',1))
            if q.startswith('interpretar flexão '):return self.consultar_flexao(q[19:])
            if q.startswith('explicar '):
                e=self.explicar(q[9:]);return {1:'Confirmado',-1:'Refutado',0:'Indeterminado'}[e['estado']]+'. '+e['tipo']+'. '+', '.join(e.get('fontes',[]) or e.get('trilha',[]))
        except ValueError as e:return str(e)
        return super().responder(texto)

Teia=V20
