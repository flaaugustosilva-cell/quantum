"""v41: persistent, interned linguistic evidence; no promotion to facts."""
import re
from teia400 import Teia as Base
from teia240 import extrair_controlado,_EXCLUDED
from teia30 import normal,REL

RELACOES=tuple(sorted(REL))
def frase_nova(frase):
    p=normal(frase).removesuffix('?').removesuffix('.').split()
    if len(p)!=3 or any(not re.fullmatch(r'[^\W\d_][^\W_]{0,63}',x) or x in _EXCLUDED for x in p):
        raise ValueError('Use dois nomes e um conector explícitos')
    a,v,b=p
    if not v.isalpha():raise ValueError('Conector inválido')
    try:extrair_controlado(' '.join(p))
    except ValueError:return a,v,b
    raise ValueError('Construção canônica não pode ser redefinida')

class Teia(Base):
    def __init__(self,*a,**k):
        super().__init__(*a,**k)
        self.db.executescript("""
          CREATE TABLE IF NOT EXISTS lex410(id INTEGER PRIMARY KEY, texto TEXT UNIQUE NOT NULL);
          CREATE TABLE IF NOT EXISTS exemplo410(v INTEGER REFERENCES lex410(id), r INTEGER,
              a INTEGER REFERENCES lex410(id), b INTEGER REFERENCES lex410(id),
              PRIMARY KEY(v,r,a,b)) WITHOUT ROWID;
        """)
    def _lex(self,x,criar=False):
        row=self.db.execute('SELECT id FROM lex410 WHERE texto=?',(x,)).fetchone()
        if row:return row[0]
        if criar:return self.db.execute('INSERT INTO lex410(texto) VALUES(?)',(x,)).lastrowid
        return None
    def observar_parafrase(self,frase,referencia):
        a,v,b=frase_nova(frase)
        aa,r,bb,s=extrair_controlado(referencia)
        if (a,b)!=(aa,bb) or s!=1:raise ValueError('Exemplo incompatível')
        if self.db.in_transaction:raise ValueError('Transação aberta')
        with self.db:
            vid=self._lex(v)
            if vid is None and self.db.execute('SELECT count(DISTINCT v) FROM exemplo410').fetchone()[0]>=128:
                raise ValueError('Limite de conectores')
            vid=self._lex(v,True); rid=RELACOES.index(r)
            n=self.db.execute('SELECT count(*) FROM exemplo410 WHERE v=? AND r=?',(vid,rid)).fetchone()[0]
            if n<32:self.db.execute('INSERT OR IGNORE INTO exemplo410 VALUES(?,?,?,?)',
                (vid,rid,self._lex(a,True),self._lex(b,True)))
    def traducao_detalhada(self,frase):
        try:a,v,b=frase_nova(frase)
        except ValueError:return None
        uid=self._lex(v)
        if uid is None:return None
        rows=self.db.execute('SELECT r,count(*),count(DISTINCT a),count(DISTINCT b) FROM exemplo410 WHERE v=? GROUP BY r',(uid,)).fetchall()
        if len(rows)!=1:return None
        r,n,na,nb=rows[0]
        if min(na,nb)<2 or not 0<=r<len(RELACOES):return None
        q=f'{a} {RELACOES[r]} {b}'
        try:extrair_controlado(q)
        except ValueError:return None
        return {'pergunta':q+'?','pares':n,'estado':'interpretação sugerida'}
    def traduzir_parafrase(self,frase):
        m=self.traducao_detalhada(frase)
        return m['pergunta'] if m else None
