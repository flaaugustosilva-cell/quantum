"""Experimental incremental learning: source claims remain separate from facts."""
from teia210 import Teia as Base
from teia30 import normal
import re
class Teia(Base):
    def __init__(self, arquivo=':memory:'):
        super().__init__(arquivo)
        self.db.execute('CREATE TABLE IF NOT EXISTS alegacao(a TEXT,r TEXT,b TEXT,s INTEGER,fonte TEXT,PRIMARY KEY(a,r,b,s,fonte)) WITHOUT ROWID')
    def observar(self,texto,fonte):
        if not fonte.strip() or len(fonte)>256 or len(texto)>16000: raise ValueError('Entrada inválida')
        aceitas=[]; rejeitadas=[]
        for frase in re.split(r'[;\n]+|(?<=\.)\s+',texto):
            if not frase.strip():continue
            try:
                if '?' in frase or re.search(r'\b(talvez|pode|se|possivelmente|segundo)\b',normal(frase)):raise ValueError('Modalidade não suportada')
                aceitas.extend(self.extrair(frase))
            except ValueError:rejeitadas.append(frase)
        with self.db:self.db.executemany('INSERT OR IGNORE INTO alegacao VALUES (?,?,?,?,?)',((*x,fonte) for x in aceitas))
        return len(aceitas),rejeitadas
    def avaliar_alegacao(self,a,r,b):
        a,b=normal(a),normal(b)
        linhas=self.db.execute('SELECT s,count(*) FROM alegacao WHERE a=? AND r=? AND b=? GROUP BY s',(a,r,b)).fetchall()
        cont=dict(linhas);p,n=cont.get(1,0),cont.get(-1,0)
        return {'favoraveis':p,'contrarias':n,'estado':'conflito' if p and n else 'hipótese' if p or n else 'desconhecido'}
    def carregar_sintetico(self,n):
        """Benchmark ONLY: deterministic data, empty database, no text parser."""
        if not 1<=n<=1000000 or self.db.execute('SELECT 1 FROM conceito LIMIT 1').fetchone():raise ValueError('Base deve estar vazia')
        with self.db:
            self.db.execute("INSERT INTO conceito VALUES (1,'marcador')")
            self.db.executemany('INSERT INTO conceito VALUES (?,?)',((i+2,f'atributo{i}') for i in range(100)))
            self.db.execute("WITH RECURSIVE seq(i) AS (SELECT 0 UNION ALL SELECT i+1 FROM seq WHERE i+1<?) INSERT INTO conceito SELECT i+102,'obj'||i FROM seq",(n,))
            self.db.execute("INSERT INTO fato SELECT id,'possui',1,1,1 FROM conceito WHERE id>=102")
            self.db.execute("INSERT INTO fato SELECT id,'possui',2+(id-102)%100,1,1 FROM conceito WHERE id>=102")
            self.db.execute("INSERT INTO fonte SELECT a,r,b,'sintético' FROM fato")
