"""Teia 5.0: indução supervisionada de construções relacionais, sem LLM."""
import re
from teia40 import Teia as Base
from teia30 import normal, REL, TRANS

MAX_REGRAS = 256
MAX_FRASE = 512
MAX_EXEMPLOS = 16

def posicoes(frase, nome):
    return [m.span() for m in re.finditer(r'(?<!\w)'+re.escape(nome)+r'(?!\w)', frase)]

def molde(frase, a, b):
    """Induz os trechos invariantes entre os dois argumentos identificados."""
    x,y=posicoes(frase,a),posicoes(frase,b)
    if a==b or len(x)!=1 or len(y)!=1:
        raise ValueError('Cada conceito deve aparecer uma única vez no exemplo.')
    x,y=x[0],y[0]
    ordem=0
    if x[0]>y[0]:
        x,y=y,x
        ordem=1
    if x[1]>=y[0]:
        raise ValueError('Conceitos sobrepostos ou sem conector.')
    p,m,s=frase[:x[0]],frase[x[1]:y[0]],frase[y[1]:]
    if not m.strip():
        raise ValueError('É necessário um conector entre conceitos.')
    return p,m,s,ordem

def encaixes(frase,p,m,s,ordem):
    if not frase.startswith(p) or not frase.endswith(s):
        return
    fim=len(frase)-len(s)
    interno=frase[len(p):fim]
    inicio=0
    while (i:=interno.find(m,inicio))>=0:
        x,y=interno[:i],interno[i+len(m):]
        inicio=i+1
        if x and y and x==x.strip() and y==y.strip():
            yield (y,x) if ordem else (x,y)

def limpar(frase):
    frase=normal(frase).removesuffix('?').removesuffix('.').strip()
    if not frase or len(frase)>MAX_FRASE or any(c in frase for c in ';!?\n'):
        raise ValueError('Use uma única frase de até 512 caracteres.')
    return frase

class Teia(Base):
    def __init__(self,arquivo=':memory:'):
        super().__init__(arquivo)
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS linguagem(
          id INTEGER PRIMARY KEY, prefixo TEXT NOT NULL, meio TEXT NOT NULL,
          sufixo TEXT NOT NULL, ordem INTEGER NOT NULL, rel TEXT NOT NULL,
          sinal INTEGER NOT NULL, UNIQUE(prefixo,meio,sufixo,ordem,rel,sinal));
        CREATE TABLE IF NOT EXISTS exemplo_linguagem(
          regra INTEGER REFERENCES linguagem(id), a TEXT NOT NULL,b TEXT NOT NULL,
          PRIMARY KEY(regra,a,b)) WITHOUT ROWID;
        """)
        self.ultima_semantica=None

    def ensinar_frase(self, frase, significado):
        """O exemplo ensina linguagem, não cria conceitos nem fatos."""
        frase=limpar(frase)
        a,r,b,s=self.parse(limpar(significado))
        if r not in REL or not a or not b or a in ('ele','ela','isso') or b in ('ele','ela','isso'):
            raise ValueError('Informe uma relação canônica com dois conceitos explícitos.')
        try:
            self.parse(frase)
        except ValueError:
            pass
        else:
            raise ValueError('A frase já usa uma construção canônica; ela não pode ser redefinida.')
        p,m,f,o=molde(frase,a,b)
        chave=(p,m,f,o,r,s)
        with self.db:
            row=self.db.execute('SELECT id FROM linguagem WHERE prefixo=? AND meio=? AND sufixo=? AND ordem=? AND rel=? AND sinal=?',chave).fetchone()
            if row:
                k=row[0]
            else:
                if self.db.execute('SELECT count(*) FROM linguagem').fetchone()[0]>=MAX_REGRAS:
                    raise ValueError('Limite de construções atingido.')
                k=self.db.execute('INSERT INTO linguagem(prefixo,meio,sufixo,ordem,rel,sinal) VALUES (?,?,?,?,?,?)',chave).lastrowid
            if self.db.execute('SELECT count(*) FROM exemplo_linguagem WHERE regra=?',(k,)).fetchone()[0]<MAX_EXEMPLOS:
                self.db.execute('INSERT OR IGNORE INTO exemplo_linguagem VALUES (?,?,?)',(k,a,b))
            n,na,nb=self.db.execute('SELECT count(*),count(DISTINCT a),count(DISTINCT b) FROM exemplo_linguagem WHERE regra=?',(k,)).fetchone()
        return f'Exemplo registrado. {n} pares distintos. '+('Construção habilitada.' if min(na,nb)>=2 else 'Falta variar os dois conceitos.')

    def interpretar(self,frase):
        frase=limpar(frase)
        candidatos={}
        encontrou=False
        # Mesmo estado de leitura; nenhuma construção recebe prioridade por ordem.
        rows=self.db.execute("""
            SELECT l.id,prefixo,meio,sufixo,ordem,rel,sinal FROM linguagem l
            WHERE substr(?,1,length(prefixo))=prefixo
              AND instr(?,meio)>0
        """,(frase,frase))
        for k,p,m,f,o,r,s in rows:
            pares=list(encaixes(frase,p,m,f,o))
            if not pares: continue
            encontrou=True
            n,na,nb=self.db.execute('SELECT count(*),count(DISTINCT a),count(DISTINCT b) FROM exemplo_linguagem WHERE regra=?',(k,)).fetchone()
            for a,b in pares:
                try:
                    i,j=self.id(a),self.id(b)
                except ValueError:
                    return 'ambígua',None,0
                if i is None or j is None: continue
                chave=(i,r,j,s)
                candidatos[chave]=max(candidatos.get(chave,0),n if min(na,nb)>=2 else 0)
        if len(candidatos)>1:return 'ambígua',None,0
        if candidatos:
            sem,n=next(iter(candidatos.items()))
            return ('aprendida',sem,n) if n else ('insuficiente',None,0)
        return ('desconhecida' if encontrou else 'sem construção'),None,0

    def consulta_semantica(self,sem):
        i,r,j,s=sem
        self.foco=i
        row=self.db.execute('SELECT sinal FROM fato WHERE a=? AND r=? AND b=?',(i,r,j)).fetchone()
        if row:
            fontes=[x[0] for x in self.db.execute('SELECT origem FROM fonte WHERE a=? AND r=? AND b=? ORDER BY origem LIMIT 5',(i,r,j))]
            return ('Sim.' if row[0]==s else 'Não.')+' Registro informado.'+(' Fonte: '+', '.join(fontes)+'.' if fontes else '')
        if r in TRANS:
            if i==j:
                return ('Não.' if s==1 else 'Sim.')+' Relação estrita.'
            caminho=self.caminho(i,r,j)
            if caminho:
                return ('Sim.' if s==1 else 'Não.')+' Dedução: '+ ' → '.join(map(self.nome,caminho))+'.'
            if self.caminho(j,r,i):
                return ('Não.' if s==1 else 'Sim.')+' Ordem inversa registrada ou deduzida.'
        if r=='possui':
            p,n,u=self.evidencias(i,j)
            status='Hipótese por consenso' if p>=2 and n==u==0 else 'Evidência insuficiente ou conflitante'
            return f'Ainda não sei. {status}. Apoios: {p}; contrários: {n}; sem informação: {u}.'
        return 'Ainda não sei.'

    def expressar(self,texto):
        a,r,b,s=self.parse(limpar(texto))
        i,j=self.id(a),self.id(b)
        if i is None or j is None:
            return 'Falta um conceito conhecido.'
        a,b=self.nome(i),self.nome(j)
        rows=self.db.execute("""
            SELECT prefixo,meio,sufixo,ordem,count(*) n
            FROM linguagem JOIN exemplo_linguagem ON linguagem.id=regra
            WHERE rel=? AND sinal=?
            GROUP BY linguagem.id
            HAVING count(DISTINCT exemplo_linguagem.a)>=2 AND count(DISTINCT exemplo_linguagem.b)>=2
            ORDER BY n DESC,prefixo,meio,sufixo,ordem
        """,(r,s))
        for p,m,f,o,n in rows:
            x,y=(b,a) if o else (a,b)
            frase=p+x+m+y+f
            try:
                self.parse(frase,True)
            except ValueError:
                pass
            else:
                continue
            estado,sem,_=self.interpretar(frase)
            if estado=='aprendida' and sem==(i,r,j,s):
                return 'Paráfrase (não verifica o fato): '+frase+'.'
        return 'Ainda não aprendi uma expressão inequívoca para essa relação.'

    def consultar(self,texto):
        # A gramática explícita da 4.0 não pode ser substituída por exemplos.
        try:
            a,r,b,s=self.parse(texto,True)
        except ValueError:
            pass
        else:
            self.ultima_semantica=None
            if r=='possui' and (',' in b or ' e ' in b):
                return super().consultar(texto)
            i,j=self.id(a),self.id(b)
            self.foco=i
            if i is None or j is None:
                return 'Ainda não sei. Falta um conceito.'
            return self.consulta_semantica((i,r,j,s))
        estado,sem,n=self.interpretar(texto)
        if estado=='sem construção':
            self.ultima_semantica=None
            return super().consultar(texto)
        if estado!='aprendida':
            self.ultima_semantica=None
            return {'ambígua':'Interpretação ambígua. Reformule com uma relação explícita.',
                    'insuficiente':'Preciso de mais exemplos distintos dessa construção.',
                    'desconhecida':'A construção foi reconhecida, mas falta um conceito conhecido.'}[estado]
        self.ultima_semantica=sem,n
        return self.consulta_semantica(sem)+' Construção aprendida por '+str(n)+' exemplos.'

    def responder(self,texto):
        q=normal(texto)
        try:
            if q.startswith('expressar '):
                self.ultima_semantica=None
                return self.expressar(q[10:])
            if q.startswith('ensinar frase '):
                self.ultima_semantica=None
                self.ultima=None
                a,b=q.removeprefix('ensinar frase ').split(' | ',1)
                return self.ensinar_frase(a,b)
            if q.rstrip('?.') in ('por quê','por que','explique') and self.ultima_semantica:
                sem,n=self.ultima_semantica
                i,r,j,s=sem
                return ('Interpretei como '+self.nome(i)+' '+('não ' if s<0 else '')+r+' '+self.nome(j)+
                        f', a partir de {n} exemplos linguísticos. '+self.consulta_semantica(sem))
            if not q.endswith('?'):
                self.ultima_semantica=None
                self.ultima=None
            return super().responder(texto)
        except ValueError as e:
            self.ultima_semantica=None
            return str(e)

if __name__=='__main__':
    import sys
    t=Teia(sys.argv[1] if len(sys.argv)>1 else ':memory:')
    try:
        print('Teia 5.0. Ensinar frase <expressão> | <relação>. Digite sair.')
        for q in sys.stdin:
            if normal(q)=='sair':break
            print(t.responder(q))
    finally:t.close()
