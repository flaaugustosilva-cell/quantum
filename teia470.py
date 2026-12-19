"""v47: explicit, bounded prediction ledger and evaluation by later observations."""
from teia460 import Teia as Base
from teia30 import normal
class Teia(Base):
    def __init__(self,*a,**k):
        super().__init__(*a,**k)
        self.db.executescript("""CREATE TABLE IF NOT EXISTS previsao470(
            id INTEGER PRIMARY KEY, a TEXT NOT NULL,b TEXT NOT NULL,s INTEGER NOT NULL CHECK(s IN(-1,1)),
            estado TEXT NOT NULL DEFAULT 'pendente', UNIQUE(a,b,s));""")
    def registrar_previsoes(self,alvo,atributos,**opcoes):
        alvo=normal(alvo);hs=self.avaliar_alternativas(alvo,atributos,**opcoes)
        with self.db:
            total=self.db.execute('SELECT count(*) FROM previsao470').fetchone()[0]
            novos=0
            for h in hs:
                if not h['sinal']:continue
                if total+novos>=4096:raise ValueError('Limite do registro de previsões')
                novos+=self.db.execute('INSERT OR IGNORE INTO previsao470(a,b,s) VALUES(?,?,?)',
                    (alvo,h['atributo'],h['sinal'])).rowcount
        return hs
    def auditar_previsoes(self):
        if self.db.in_transaction:raise ValueError('Transação aberta')
        # Only local observations, not external ground truth.
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            rows=self.db.execute("""SELECT p.id,p.s,p.estado,min(x.s),max(x.s)
            FROM previsao470 p LEFT JOIN alegacao x ON x.a=p.a AND x.r='possui' AND x.b=p.b
            GROUP BY p.id ORDER BY p.id""").fetchall()
            out=[]
            for i,s,old,lo,hi in rows:
                estado='pendente' if lo is None else 'conflitante' if lo!=hi else 'compatível' if lo==s else 'contraexemplo'
                if old!=estado:
                    self.db.execute('UPDATE previsao470 SET estado=? WHERE id=?',(estado,i))
                    out.append({'id':i,'antes':old,'agora':estado})
        return out
