"""Teia 4.0 experimental. Grafo persistente, linguagem composicional restrita."""
from teia30 import Teia as Base, normal, TRANS, REL
import re
from collections import deque, defaultdict

class Teia(Base):
    def __init__(self,arquivo=':memory:'):
        super().__init__(arquivo)
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS fonte(a INTEGER,r TEXT,b INTEGER,origem TEXT NOT NULL,
          PRIMARY KEY(a,r,b,origem),FOREIGN KEY(a,r,b) REFERENCES fato(a,r,b) ON DELETE CASCADE);
        CREATE TABLE IF NOT EXISTS revisao(id INTEGER PRIMARY KEY,a INTEGER,r TEXT,b INTEGER,
          anterior INTEGER,novo INTEGER,origem TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS sentido(termo TEXT,id INTEGER REFERENCES conceito(id),
          PRIMARY KEY(termo,id));
        """)
    def id(self,nome,criar=False):
        nome=normal(nome)
        if not nome or len(nome)>128:raise ValueError('Nome inválido.')
        ids=self.db.execute('SELECT id FROM conceito WHERE nome=? UNION ALL SELECT id FROM alias WHERE nome=? UNION ALL SELECT id FROM sentido WHERE termo=? LIMIT 4',(nome,nome,nome)).fetchall()
        if len(set(ids))>1:raise ValueError('Termo ambíguo. Especifique o significado.')
        if ids:return ids[0][0]
        if criar:return self.db.execute('INSERT INTO conceito(nome) VALUES (?)',(nome,)).lastrowid
        return None
    def sentidos(self,termo,nomes):
        with self.db:
            if super().id(termo) is not None:raise ValueError('Termo já possui significado fixo.')
            for nome in nomes:
                self.db.execute('INSERT OR IGNORE INTO sentido VALUES (?,?)',(normal(termo),super().id(nome,True)))
    def caminho(self,a,r,b):
        if a==b:return []
        # BFS sobre relações indexadas. Nenhum fechamento denso armazenado.
        return super().caminho(a,r,b)
    def extrair(self,texto):
        """Gramática controlada: coordenação de objetos e sujeito elíptico."""
        saida=[]; sujeito=None
        for trecho in re.split(r'[;\n]+|(?<=\.)\s+',texto):
            if not trecho.strip():continue
            q=normal(trecho).rstrip('.')
            if q.startswith(('ele ','ela ')):
                if sujeito is None:raise ValueError('Pronome sem antecedente no texto.')
                q=sujeito+' '+q.split(' ',1)[1]
            a,r,b,s=self.parse(q)
            for art in ('o ','a ','os ','as '):
                if a.startswith(art) and len(a)>len(art):
                    a=a[len(art):];break
            sujeito=a
            # Listas explícitas de atributos; evitar dividir frases com outras relações.
            objetos=re.split(r',\s*|\s+e\s+',b) if r=='possui' else [b]
            for obj in objetos:
                if not obj or len(obj)>128 or re.search(r'\b(?:tem|possui|influencia|inibe|apresenta)\b',obj):
                    raise ValueError('Coordenação não reconhecida; reescreva a frase.')
                saida.append((a,r,obj,s))
        if not saida:raise ValueError('Sem registros.')
        return saida
    def validar(self,novos):
        for i,r,j,s in novos:
            if r in TRANS and s==1 and (i==j or self.caminho(j,r,i)):
                raise ValueError('Ciclo; lote recusado.')
        if any(r in TRANS for _,r,_,_ in novos):
            for i,r,j in self.db.execute("SELECT a,r,b FROM fato WHERE sinal=-1 AND r IN ('antes de','é um tipo de')"):
                if self.caminho(i,r,j):raise ValueError('Negativa contradiz dedução; lote recusado.')
    def aprender(self,texto,origem='usuário'):
        if not origem.strip() or len(origem)>256:raise ValueError('Fonte inválida.')
        fatos=self.extrair(texto); novos=[]
        with self.db:
            for a,r,b,s in fatos:
                i,j=self.id(a,True),self.id(b,True)
                anterior=self.db.execute('SELECT sinal FROM fato WHERE a=? AND r=? AND b=?',(i,r,j)).fetchone()
                if anterior and anterior[0]!=s:raise ValueError('Contradição; lote recusado.')
                self.db.execute('INSERT INTO fato VALUES (?,?,?,?,1) ON CONFLICT(a,r,b) DO UPDATE SET peso=min(3,peso+1)',(i,r,j,s))
                self.db.execute('INSERT OR IGNORE INTO fonte VALUES (?,?,?,?)',(i,r,j,origem))
                novos.append((i,r,j,s))
            self.validar(novos)
        return len(fatos)
    def corrigir(self,texto,origem='correção do usuário'):
        a,r,b,s=self.parse(texto)
        i,j=self.id(a),self.id(b)
        with self.db:
            old=self.db.execute('SELECT sinal FROM fato WHERE a=? AND r=? AND b=?',(i,r,j)).fetchone()
            if old is None:raise ValueError('Registro inexistente; ensine primeiro.')
            if old[0]==s:return 'Registro já está assim.'
            self.db.execute('UPDATE fato SET sinal=?,peso=1 WHERE a=? AND r=? AND b=?',(s,i,r,j))
            self.db.execute('INSERT INTO revisao(a,r,b,anterior,novo,origem) VALUES (?,?,?,?,?,?)',(i,r,j,old[0],s,origem))
            self.db.execute('DELETE FROM fonte WHERE a=? AND r=? AND b=?',(i,r,j))
            self.db.execute('INSERT INTO fonte VALUES (?,?,?,?)',(i,r,j,origem))
            self.validar([(i,r,j,s)])
        return 'Registro revisado. Deduções futuras usam a nova relação.'
    def consultar(self,texto):
        a,r,b,s=self.parse(texto,True)
        # Objetos coordenados: produzir uma decisão independente por relação.
        if r=='possui' and (',' in b or ' e ' in b):
            resultados=[self.consultar(a+' '+('não ' if s<0 else '')+r+' '+x)
                        for x in re.split(r',\s*|\s+e\s+',b)]
            return ' | '.join(x+': '+y for x,y in zip(re.split(r',\s*|\s+e\s+',b),resultados))
        i,j=self.id(a),self.id(b)
        self.foco=i
        if i is None or j is None:return 'Ainda não sei. Falta um conceito.'
        row=self.db.execute('SELECT sinal FROM fato WHERE a=? AND r=? AND b=?',(i,r,j)).fetchone()
        if row:
            fontes=[x[0] for x in self.db.execute('SELECT origem FROM fonte WHERE a=? AND r=? AND b=? ORDER BY origem LIMIT 5',(i,r,j))]
            return ('Sim.' if row[0]==s else 'Não.')+' Registro informado.'+(' Fonte: '+', '.join(fontes)+'.' if fontes else '')
        return super().consultar(a+' '+('não ' if s<0 else '')+r+' '+b+'?')
    def perguntas(self,texto):
        # Snapshot SQL único para cada lote; respostas não alteram o grafo.
        if self.db.in_transaction:raise ValueError('Transação em andamento.')
        self.db.execute('BEGIN')
        try:
            return '\n'.join(self.consultar(q.strip()) for q in texto.split(';') if q.strip())
        finally:self.db.rollback()
    def simular(self,nome,limite=64):
        """Propagação simultânea esparsa com duas áreas de estado e janela limitada."""
        inicio=self.id(nome)
        if inicio is None:return 'Conceito desconhecido.'
        viz=defaultdict(list); ids={inicio}; fila=deque([inicio])
        while fila:
            a=fila.popleft()
            for r,b in self.db.execute("SELECT r,b FROM fato WHERE a=? AND r IN ('influencia','inibe') AND sinal=1",(a,)):
                viz[a].append((b,1 if r=='influencia' else -1))
                if b not in ids:ids.add(b);fila.append(b)
        # Estado esparso: somente nós ativos. Ausência equivale a zero.
        anterior={inicio:2}; vistos={frozenset(anterior.items()):0}
        for rodada in range(1,limite+1):
            soma={a:v-1 for a,v in anterior.items()}
            for a,v in anterior.items():
                for b,sinal in viz[a]:soma[b]=soma.get(b,-1)+sinal*v
            seguinte={a:min(3,v) for a,v in soma.items() if v>0}
            marca=frozenset(seguinte.items())
            if marca in vistos:
                periodo=rodada-vistos[marca]
                return ('estável' if periodo==1 else 'oscilação'),periodo,seguinte,len(ids)
            vistos[marca]=rodada;anterior=seguinte
        return 'limite',None,anterior,len(ids)
    def responder(self,texto):
        q=normal(texto)
        try:
            if q.startswith('corrigir '):return self.corrigir(q[9:])
            if q.startswith('sentidos '):
                termo,nomes=q[9:].split(' = ',1);self.sentidos(termo,nomes.split('|'));return 'Sentidos registrados.'
            if q.startswith('consultar lote '):return self.perguntas(texto.strip()[15:])
            if q.startswith('simular '):
                r=self.simular(q[8:])
                if isinstance(r,str):return r
                tipo,p,ativos,n=r
                return f'Simulação: {tipo}; período {p}; {len(ativos)} ativos de {n} alcançáveis.'
            return super().responder(texto)
        except ValueError as e:return str(e)

if __name__=='__main__':
    import sys
    t=Teia(sys.argv[1] if len(sys.argv)>1 else ':memory:')
    try:
        print('Teia 4.0 experimental. Digite sair para encerrar.')
        for q in sys.stdin:
            if normal(q)=='sair':break
            print(t.responder(q))
    finally:t.close()
