"""Experimental semantic graph. Python 3.10+, no external dependencies."""
import sqlite3
import re
import unicodedata
from collections import defaultdict, deque

REL = {'possui':'tem','é um tipo de':'é um tipo de','antes de':'vem antes de',
       'influencia':'influencia','faz parte de':'faz parte de','inibe':'inibe'}
VAR = {'tem':'possui','apresenta':'possui','possui':'possui',
       'é um tipo de':'é um tipo de','vem antes de':'antes de','antes de':'antes de',
       'acontece antes de':'antes de','influencia':'influencia','faz parte de':'faz parte de','inibe':'inibe'}
TRANS = {'antes de','é um tipo de'}
PAT = re.compile(r'(.+?) (não )?('+'|'.join(sorted(VAR,key=len,reverse=True))+r') (.+)')
def normal(s):
    return ' '.join(unicodedata.normalize('NFC',s).casefold().strip().split())

class Teia:
    def __init__(self, arquivo=':memory:'):
        self.db=sqlite3.connect(arquivo)
        self.db.executescript("""
        PRAGMA foreign_keys=ON;
        CREATE TABLE IF NOT EXISTS conceito(id INTEGER PRIMARY KEY, nome TEXT UNIQUE NOT NULL);
        CREATE TABLE IF NOT EXISTS alias(nome TEXT PRIMARY KEY, id INTEGER NOT NULL REFERENCES conceito(id));
        CREATE TABLE IF NOT EXISTS fato(a INTEGER REFERENCES conceito(id), r TEXT, b INTEGER REFERENCES conceito(id),
        sinal INTEGER NOT NULL CHECK(sinal IN(-1,1)), peso INTEGER NOT NULL CHECK(peso BETWEEN 1 AND 3), PRIMARY KEY(a,r,b));
        CREATE INDEX IF NOT EXISTS inverso ON fato(r,b,a);
        """)
        self.foco=None
        self.ultima=None
    def close(self):
        self.db.close()
    def id(self,nome,criar=False):
        nome=normal(nome)
        if not nome or len(nome)>128:
            raise ValueError('Nome inválido.')
        row=self.db.execute('SELECT id FROM alias WHERE nome=? UNION ALL SELECT id FROM conceito WHERE nome=?',(nome,nome)).fetchone()
        if row: return row[0]
        if criar: return self.db.execute('INSERT INTO conceito(nome) VALUES (?)',(nome,)).lastrowid
        return None
    def nome(self,i):
        return self.db.execute('SELECT nome FROM conceito WHERE id=?',(i,)).fetchone()[0]
    def sinonimo(self,alias,nome):
        with self.db:
            k=self.id(nome)
            if k is None or self.id(alias) not in (None,k): raise ValueError('Sinônimo conflitante ou conceito desconhecido.')
            self.db.execute('INSERT OR REPLACE INTO alias VALUES (?,?)',(normal(alias),k))
    def parse(self,texto,contexto=False):
        s=normal(texto).rstrip('.?')
        s=re.sub(r'^(?:e |será que |é verdade que )+','',s)
        if (m:=re.fullmatch(r'(.+?) (não )?voa',s)):
            s=m[1]+' '+(m[2] or '')+'possui voo'
        m=PAT.fullmatch(s)
        if not m: raise ValueError('Relação não reconhecida.')
        a,b=m[1],m[4]
        for art in ('o ','a ','os ','as '):
            if contexto and a.startswith(art) and self.id(a) is None and self.id(a[len(art):]) is not None:
                a=a[len(art):]
                break
        if contexto and a in ('ele','ela','isso'):
            if self.foco is None: raise ValueError('De quem você está falando?')
            a=self.nome(self.foco)
        if any(c in a+b for c in ';!?') or len(a)>128 or len(b)>128:
            raise ValueError('Frase inválida.')
        return a,VAR[m[3]],b,-1 if m[2] else 1
    def caminho(self,a,r,b):
        if a==b: return []
        pais={a:None}; fila=deque([a])
        while fila:
            k=fila.popleft()
            for (j,) in self.db.execute('SELECT b FROM fato WHERE a=? AND r=? AND sinal=1',(k,r)):
                if j in pais: continue
                pais[j]=k
                if j==b:
                    trilha=[j]
                    while pais[trilha[-1]] is not None: trilha.append(pais[trilha[-1]])
                    return trilha[::-1]
                fila.append(j)
        return []
    def aprender(self,texto):
        # Lote atômico, validação antes de qualquer commit.
        frases=[self.parse(f) for f in re.split(r'[;\n]+|(?<=\.)\s+',texto) if f.strip()]
        if not frases: raise ValueError('Sem registros.')
        with self.db:
            for a,r,b,s in frases:
                i,j=self.id(a,True),self.id(b,True)
                anterior=self.db.execute('SELECT sinal FROM fato WHERE a=? AND r=? AND b=?',(i,r,j)).fetchone()
                if anterior and anterior[0]!=s: raise ValueError('Contradição explícita; lote recusado.')
                self.db.execute('INSERT INTO fato VALUES (?,?,?,?,1) ON CONFLICT(a,r,b) DO UPDATE SET peso=min(3,peso+1)',(i,r,j,s))
            for a,r,b,s in frases:
                if r not in TRANS: continue
                i,j=self.id(a),self.id(b)
                if s==1 and (i==j or self.caminho(j,r,i)): raise ValueError('Ciclo; lote recusado.')
            # Negativas não podem contradizer transitividade, inclusive fatos anteriores.
            for i,r,j in self.db.execute("SELECT a,r,b FROM fato WHERE sinal=-1 AND r IN ('antes de','é um tipo de')"):
                if self.caminho(i,r,j): raise ValueError('Negativa contradiz dedução; lote recusado.')
        return len(frases)
    def esquecer(self):
        # Força de lembrança, sem apagar conteúdo factual.
        with self.db:self.db.execute('UPDATE fato SET peso=max(1,peso-1)')
    def evidencias(self,i,j):
        # Pares com duas ou mais propriedades positivas compartilhadas.
        rows=self.db.execute("""
        SELECT f.sinal, count(*) FROM (
        SELECT p.a FROM fato p JOIN fato q ON p.b=q.b AND p.r=q.r
        WHERE q.a=? AND p.a<>? AND q.r='possui' AND p.sinal=1 AND q.sinal=1
        GROUP BY p.a HAVING count(*)>=2
        ) t LEFT JOIN fato f ON f.a=t.a AND f.r='possui' AND f.b=? GROUP BY f.sinal
        """,(i,i,j))
        d=dict(rows)
        return d.get(1,0),d.get(-1,0),d.get(None,0)
    def hipoteses(self,nome):
        i=self.id(nome)
        if i is None:return 'Conceito desconhecido.'
        # Uma consulta relacional avalia todas as hipóteses candidatas.
        rows=self.db.execute("""
        WITH pares AS (
          SELECT p.a FROM fato p JOIN fato q ON p.b=q.b AND p.r=q.r
          WHERE q.a=? AND p.a<>? AND q.r='possui' AND p.sinal=1 AND q.sinal=1
          GROUP BY p.a HAVING count(*)>=2
        )
        SELECT f.b, SUM(f.sinal=1), SUM(f.sinal=-1), (SELECT COUNT(*) FROM pares)-COUNT(*)
        FROM pares JOIN fato f ON f.a=pares.a AND f.r='possui'
        WHERE NOT EXISTS (SELECT 1 FROM fato k WHERE k.a=? AND k.r='possui' AND k.b=f.b)
        GROUP BY f.b HAVING SUM(f.sinal=1)>0
        ORDER BY SUM(f.sinal=1) DESC, f.b LIMIT 32
        """,(i,i,i))
        resultado=[]
        for j,p,n,u in rows:
            estado='hipótese por consenso' if p>=2 and n==u==0 else 'incerta'
            resultado.append(f'{self.nome(j)} — {estado}; apoios {p}, contrários {n}, desconhecidos {u}')
        return '\n'.join(resultado) if resultado else 'Sem hipóteses com apoio registrado.'
    def simular(self,nome):
        # Usa o motor sincronizado da 2.0 numa vizinhança com até 256 nós.
        from quantum_teia_v20 import Teia as Motor, simular
        i=self.id(nome)
        if i is None:return 'Conceito desconhecido.'
        ids={i}
        fila=deque([i])
        while fila:
            k=fila.popleft()
            for (j,) in self.db.execute("SELECT b FROM fato WHERE a=? AND r IN ('influencia','inibe') AND sinal=1",(k,)):
                if j not in ids:
                    ids.add(j);fila.append(j)
                    if len(ids)>256:return 'Vizinhança excede o limite do motor dinâmico.'
        ordem=sorted(ids)
        motor=Motor()
        motor.responder('aprender '+','.join(f'n{x}' for x in ordem)) if len(ids)>1 else None
        if len(ids)==1:motor.base=(('n'+str(i),),{})
        fatos=[]
        for k in ordem:
            for r,j in self.db.execute("SELECT r,b FROM fato WHERE a=? AND r IN ('influencia','inibe') AND sinal=1",(k,)):
                fatos.append(f'n{k} {r} n{j}')
        if fatos:motor.responder(';'.join(fatos))
        tipo,periodo,trilha=simular(motor,['n'+str(i)])
        ult=trilha[-1]
        ativos=[self.nome(int(x[1:])) for x,v in zip(motor.base[0],ult) if v]
        return f'Simulação: {tipo}; período {periodo}; ativos finais: '+(', '.join(ativos) or 'nenhum')+'.'
    def consultar(self,texto):
        a,r,b,s=self.parse(texto,True)
        i,j=self.id(a),self.id(b)
        self.foco=i
        if i is None or j is None:return 'Ainda não sei. Falta um conceito.'
        row=self.db.execute('SELECT sinal FROM fato WHERE a=? AND r=? AND b=?',(i,r,j)).fetchone()
        if row:return ('Sim.' if row[0]==s else 'Não.')+' Registro informado.'
        if r in TRANS:
            if i==j:return ('Não.' if s==1 else 'Sim.')+' Relação estrita.'
            if caminho:=self.caminho(i,r,j):
                return ('Sim.' if s==1 else 'Não.')+' Dedução: '+' → '.join(map(self.nome,caminho))+'.'
            if self.caminho(j,r,i):return ('Não.' if s==1 else 'Sim.')+' Ordem inversa registrada ou deduzida.'
        if r=='possui':
            p,n,u=self.evidencias(i,j)
            status='Hipótese por consenso' if p>=2 and n==u==0 else 'Evidência insuficiente ou conflitante'
            return f'Ainda não sei. {status}. Apoios: {p}; contrários: {n}; sem informação: {u}.'
        return 'Ainda não sei.'
    def resumo(self,nome):
        i=self.id(nome)
        if i is None:return 'Conceito desconhecido.'
        self.foco=i
        grupos=defaultdict(list)
        for r,s,b in self.db.execute('SELECT r,sinal,b FROM fato WHERE a=? ORDER BY r,sinal,b',(i,)):
            grupos[r,s].append(self.nome(b))
        frases=[self.nome(i)+' '+('não ' if s==-1 else '')+REL[r]+' '+', '.join(v)
                for (r,s),v in grupos.items()]
        return '. '.join(frases)+'.' if frases else 'Sem registros.'
    def responder(self,texto):
        try:
            q=normal(texto)
            if q.rstrip('?.') in ('por quê','por que','explique'):
                return self.ultima or 'Qual pergunta você quer explicar?'
            if q.startswith('hipóteses '):return self.hipoteses(q[10:])
            if q.startswith('simular '):return self.simular(q[8:])
            if q.startswith('sinônimo '):
                a,b=q[8:].split(' = ',1);self.sinonimo(a,b);return 'Sinônimo registrado.'
            if q.startswith('resumir '):return self.resumo(q[8:])
            if q.startswith('o que sabemos sobre ') and q.endswith('?'):return self.resumo(q.removeprefix('o que sabemos sobre ').removesuffix('?').removeprefix('o ').removeprefix('a '))
            if q.endswith('?'):
                self.ultima=self.consultar(q)
                return self.ultima
            return f'{self.aprender(texto)} registros aceitos.'
        except ValueError as e:return str(e)

if __name__=='__main__':
    import sys
    t=Teia(sys.argv[1] if len(sys.argv)>1 else ':memory:')
    print('Teia 3.0 experimental. Ensine relações; pergunte com ?. Digite sair.')
    try:
        for texto in sys.stdin:
            if normal(texto)=='sair':break
            print(t.responder(texto))
    finally:t.close()
