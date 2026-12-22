"""Teia 6.0: descoberta contextual de significados, com confirmação explícita."""
from teia50 import Teia as Base, limpar, molde, MAX_REGRAS, MAX_EXEMPLOS
from teia30 import normal, REL
import re

MIN_CONTEXTO=3
MAX_CONTEXTOS=16
MAX_TERMOS=512
MAX_CONECTORES=256

class Teia(Base):
    def __init__(self,arquivo=':memory:'):
        super().__init__(arquivo)
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS contexto_termo(
          termo TEXT, lado INTEGER, rel TEXT, ancora INTEGER REFERENCES conceito(id),
          sinal INTEGER, PRIMARY KEY(termo,lado,rel,ancora,sinal)) WITHOUT ROWID;
        CREATE TABLE IF NOT EXISTS contexto_conector(
          meio TEXT,a INTEGER REFERENCES conceito(id),b INTEGER REFERENCES conceito(id),
          PRIMARY KEY(meio,a,b)) WITHOUT ROWID;
        """)

    def observar_termo(self,frase):
        """Observa uso de um termo desconhecido em frase canônica, sem registrar fato."""
        if '?' in frase:raise ValueError('Observe uma declaração, não uma pergunta.')
        a,r,b,s=self.parse(limpar(frase))
        if any(x in ('ele','ela','isso') or ',' in x or ' e ' in x for x in (a,b)):
            raise ValueError('Informe dois conceitos explícitos, sem coordenação.')
        i,j=self.id(a),self.id(b)
        if (i is None)==(j is None):raise ValueError('Uma única expressão deve ser desconhecida.')
        termo,lado,ancora=(a,0,j) if i is None else (b,1,i)
        with self.db:
            n=self.db.execute('SELECT count(*) FROM contexto_termo WHERE termo=?',(termo,)).fetchone()[0]
            if n==0 and self.db.execute('SELECT count(DISTINCT termo) FROM contexto_termo').fetchone()[0]>=MAX_TERMOS:
                raise ValueError('Limite de termos em investigação.')
            if n>=MAX_CONTEXTOS:
                raise ValueError('Limite de contextos para este termo.')
            self.db.execute('INSERT OR IGNORE INTO contexto_termo VALUES (?,?,?,?,?)',(termo,lado,r,ancora,s))
        return self.descrever_termo(termo)

    def candidatos_termo(self,termo):
        aberta=self.db.in_transaction
        if not aberta:self.db.execute('BEGIN')
        try:return self._candidatos_termo(termo)
        finally:
            if not aberta:self.db.rollback()

    def _candidatos_termo(self,termo):
        termo=normal(termo)
        n,ancoras=self.db.execute('SELECT count(*),count(DISTINCT ancora) FROM contexto_termo WHERE termo=?',(termo,)).fetchone()
        if ancoras<MIN_CONTEXTO:return 'insuficiente',[],n
        ids=self._intersecao(termo,n)
        return ('única' if len(ids)==1 else 'ambígua' if ids else 'sem consenso'),ids,n

    def _intersecao(self,termo,n):
        # Amostra no máximo nove IDs por contexto. Se uma âncora for rara,
        # testar apenas seus candidatos no índice de fatos. Caso contrário
        # o banco agrupa as ocorrências sem materializar conjuntos em Python.
        dados=self.db.execute('SELECT lado,rel,ancora,sinal FROM contexto_termo WHERE termo=?',(termo,)).fetchall()
        melhor=None
        for lado,r,ancora,s in dados:
            candidatos=[i for (i,) in self.db.execute(
                'SELECT a FROM fato WHERE r=? AND b=? AND sinal=? LIMIT 9' if lado==0 else
                'SELECT b FROM fato WHERE r=? AND a=? AND sinal=? LIMIT 9',(r,ancora,s))]
            if len(candidatos)<9 and (melhor is None or len(candidatos)<len(melhor)):
                melhor=candidatos
                if len(melhor)<=1:break
        if melhor is None:return self._agrupado(termo,n)
        return sorted(i for i in melhor if all(self.db.execute(
            'SELECT 1 FROM fato WHERE a=? AND r=? AND b=? AND sinal=?',
            (i,r,ancora,s) if lado==0 else (ancora,r,i,s)).fetchone()
            for lado,r,ancora,s in dados))[:6]

    def _agrupado(self,termo,n):
        rows=self.db.execute("""
        WITH votos AS (
          SELECT f.a id FROM contexto_termo c JOIN fato f
          ON f.r=c.rel AND f.b=c.ancora AND f.sinal=c.sinal
          WHERE c.termo=? AND c.lado=0
          UNION ALL
          SELECT f.b id FROM contexto_termo c JOIN fato f
          ON f.r=c.rel AND f.a=c.ancora AND f.sinal=c.sinal
          WHERE c.termo=? AND c.lado=1
        )
        SELECT id FROM votos GROUP BY id HAVING count(*)=? ORDER BY id LIMIT 6
        """,(termo,termo,n))
        ids=[x[0] for x in rows]
        return ids

    def descrever_termo(self,termo):
        estado,ids,n=self.candidatos_termo(termo)
        if estado=='única':
            return f'Hipótese de significado: {normal(termo)} = {self.nome(ids[0])}. {n} contextos; confirme antes de usar.'
        if estado=='ambígua':
            return f'Significado ambíguo ({n} contextos): '+', '.join(self.nome(i) for i in ids[:5])+('…' if len(ids)>5 else '')+'.'
        return f'Evidência contextual {estado}. {n} observações distintas; nenhum significado confirmado.'

    def confirmar_termo(self,termo,nome):
        termo=normal(termo)
        self.db.execute('BEGIN IMMEDIATE')
        try:
            if self.id(termo) is not None:raise ValueError('Expressão já conhecida.')
            estado,ids,_=self.candidatos_termo(termo)
            if estado!='única' or self.id(nome)!=ids[0]:raise ValueError('Confirmação não coincide com hipótese única atual.')
            self.db.execute('INSERT INTO alias VALUES (?,?)',(termo,ids[0]))
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise
        return 'Significado confirmado. Nenhum fato novo foi criado.'

    def observar_conector(self,frase):
        """Descobre um conector entre dois conceitos já conhecidos, sem rótulo."""
        if '?' in frase:raise ValueError('Use uma declaração.')
        frase=limpar(frase)
        try:self.parse(frase)
        except ValueError:pass
        else:raise ValueError('Construção canônica já conhecida.')
        palavras=frase.split()
        if not 3<=len(palavras)<=12:raise ValueError('Use 3 a 12 palavras, com os conceitos nas extremidades.')
        pares=[]
        for k in range(1,len(palavras)-1):
            a=' '.join(palavras[:k]);i=self.id(a)
            if i is None:continue
            for h in range(k+1,len(palavras)):
                b=' '.join(palavras[h:]);j=self.id(b)
                if j is not None and i!=j:
                    pares.append((' '.join(palavras[k:h]),i,j))
        if len(pares)!=1:raise ValueError('Não encontrei dois conceitos inequívocos nas extremidades.')
        meio,i,j=pares[0]
        with self.db:
            n=self.db.execute('SELECT count(*) FROM contexto_conector WHERE meio=?',(meio,)).fetchone()[0]
            if n==0 and self.db.execute('SELECT count(DISTINCT meio) FROM contexto_conector').fetchone()[0]>=MAX_CONECTORES:
                raise ValueError('Limite de conectores em investigação.')
            if n>=MAX_CONTEXTOS:raise ValueError('Limite de contextos deste conector.')
            self.db.execute('INSERT OR IGNORE INTO contexto_conector VALUES (?,?,?)',(meio,i,j))
        return self.descrever_conector(meio)

    def candidatos_conector(self,meio):
        aberta=self.db.in_transaction
        if not aberta:self.db.execute('BEGIN')
        try:return self._candidatos_conector(meio)
        finally:
            if not aberta:self.db.rollback()

    def _candidatos_conector(self,meio):
        meio=normal(meio)
        n,na,nb=self.db.execute('SELECT count(*),count(DISTINCT a),count(DISTINCT b) FROM contexto_conector WHERE meio=?',(meio,)).fetchone()
        if min(na,nb)<MIN_CONTEXTO:return 'insuficiente',[],n
        # Todas as relações candidatas (incluindo polaridade e direção) são confrontadas juntas.
        rows=self.db.execute("""
        WITH votos AS (
          SELECT f.r,f.sinal,0 ordem FROM contexto_conector c JOIN fato f
          ON f.a=c.a AND f.b=c.b WHERE c.meio=?
          UNION ALL
          SELECT f.r,f.sinal,1 ordem FROM contexto_conector c JOIN fato f
          ON f.a=c.b AND f.b=c.a WHERE c.meio=?
        )
        SELECT r,sinal,ordem FROM votos GROUP BY r,sinal,ordem
        HAVING count(*)=? ORDER BY r,sinal,ordem
        """,(meio,meio,n))
        possibilidades=[x for x in rows if x[0] in REL]
        return ('única' if len(possibilidades)==1 else 'ambígua' if possibilidades else 'sem consenso'),possibilidades,n

    @staticmethod
    def rotulo(c):
        r,s,o=c
        return ('não ' if s<0 else '')+r+(' (inversa)' if o else ' (direta)')

    def descrever_conector(self,meio):
        estado,cs,n=self.candidatos_conector(meio)
        if estado=='única':return f'Hipótese de construção: {normal(meio)} = {self.rotulo(cs[0])}. {n} pares; confirme antes de usar.'
        if estado=='ambígua':return f'Construção ambígua ({n} pares): '+', '.join(map(self.rotulo,cs))+'.'
        return f'Evidência contextual {estado}. {n} pares distintos; nenhuma construção confirmada.'

    def confirmar_conector(self,meio,rotulo):
        meio=normal(meio)
        self.db.execute('BEGIN IMMEDIATE')
        try:
            estado,cs,_=self.candidatos_conector(meio)
            if estado!='única' or normal(rotulo)!=self.rotulo(cs[0]):
                raise ValueError('Confirmação não coincide com hipótese única atual.')
            r,s,o=cs[0]
            exemplos=[]
            for i,j in self.db.execute('SELECT a,b FROM contexto_conector WHERE meio=? ORDER BY a,b',(meio,)):
                x,y=self.nome(i),self.nome(j)
                a,b=(y,x) if o else (x,y)
                frase=x+' '+meio+' '+y
                try:self.parse(frase)
                except ValueError:pass
                else:raise ValueError('Expressão conflita com gramática canônica.')
                if molde(frase,a,b)!=('', ' '+meio+' ', '', o):
                    raise ValueError('Não foi possível reconstruir a construção com segurança.')
                exemplos.append((a,b))
            chave=('', ' '+meio+' ', '', o,r,s)
            row=self.db.execute('SELECT id FROM linguagem WHERE prefixo=? AND meio=? AND sufixo=? AND ordem=? AND rel=? AND sinal=?',chave).fetchone()
            # Não promover silenciosamente um conector já ensinado com outro significado.
            if self.db.execute("SELECT count(*) FROM linguagem WHERE prefixo='' AND meio=? AND sufixo='' AND (ordem<>? OR rel<>? OR sinal<>?)",(chave[1],o,r,s)).fetchone()[0]:
                raise ValueError('Conflito com construção anteriormente ensinada.')
            if row:k=row[0]
            else:
                if self.db.execute('SELECT count(*) FROM linguagem').fetchone()[0]>=MAX_REGRAS:raise ValueError('Limite de construções atingido.')
                k=self.db.execute('INSERT INTO linguagem(prefixo,meio,sufixo,ordem,rel,sinal) VALUES (?,?,?,?,?,?)',chave).lastrowid
            for a,b in exemplos:
                if self.db.execute('SELECT count(*) FROM exemplo_linguagem WHERE regra=?',(k,)).fetchone()[0]>=MAX_EXEMPLOS:break
                self.db.execute('INSERT OR IGNORE INTO exemplo_linguagem VALUES (?,?,?)',(k,a,b))
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise
        return 'Construção confirmada. Nenhum fato novo foi criado.'

    def responder(self,texto):
        q=normal(texto)
        try:
            for prefixo,metodo in [('observar termo ',self.observar_termo),('observar conector ',self.observar_conector),
                                    ('investigar termo ',self.descrever_termo),('investigar conector ',self.descrever_conector)]:
                if q.startswith(prefixo):
                    self.ultima_semantica=None;self.ultima=None
                    return metodo(q[len(prefixo):])
            for prefixo,metodo in [('confirmar termo ',self.confirmar_termo),('confirmar conector ',self.confirmar_conector)]:
                if q.startswith(prefixo):
                    self.ultima_semantica=None;self.ultima=None
                    a,b=q[len(prefixo):].split(' = ',1)
                    return metodo(a,b)
            return super().responder(texto)
        except ValueError as e:return str(e)

if __name__=='__main__':
    import sys
    t=Teia(sys.argv[1] if len(sys.argv)>1 else ':memory:')
    try:
        print('Teia 6.0. Observar termo/conector, investigar, confirmar. Digite sair.')
        for q in sys.stdin:
            if normal(q)=='sair':break
            print(t.responder(q))
    finally:t.close()
