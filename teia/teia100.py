"""Experimental: supervised morphology with abstention, no autoregression."""
from teia90 import Teia as Base
from teia30 import normal
import re

class Teia(Base):
    def __init__(self, arquivo=':memory:'):
        super().__init__(arquivo)
        self.db.execute('CREATE TABLE IF NOT EXISTS flexao (forma TEXT PRIMARY KEY, base TEXT NOT NULL) WITHOUT ROWID')
        self.db.commit()

    def observar_flexao(self, forma, base):
        forma,base=normal(forma),normal(base)
        if any(not re.fullmatch(r'[^\W\d_]{1,64}',x) for x in (forma,base)) or forma==base:
            raise ValueError('Exemplo inválido.')
        with self.db:
            old=self.db.execute('SELECT base FROM flexao WHERE forma=?',(forma,)).fetchone()
            if old and old[0]!=base: raise ValueError('Exemplo contraditório.')
            self.db.execute('INSERT OR IGNORE INTO flexao VALUES (?,?)',(forma,base))

    def sugerir_base(self, forma):
        forma=normal(forma)
        direto=self.db.execute('SELECT base FROM flexao WHERE forma=?',(forma,)).fetchone()
        if direto:return direto[0]
        candidatos={}
        for f,b in self.db.execute('SELECT forma,base FROM flexao'):
            n=0
            while n<min(len(f),len(b)) and f[n]==b[n]:n+=1
            if n<2:continue
            suf,rep=f[n:],b[n:]
            if not suf or not forma.endswith(suf) or len(forma)-len(suf)<2:continue
            c=forma[:-len(suf)]+rep
            candidatos.setdefault(c,set()).add(b[:n])
        validos=[c for c,e in candidatos.items() if len(e)>=2]
        return validos[0] if len(validos)==1 else None

    def responder(self,texto):
        q=normal(texto).rstrip('?')
        if q.startswith('sugira base de '):
            self.ultima_semantica=None;self.ultima=None
            b=self.sugerir_base(q[15:])
            return 'Hipótese de forma base: '+b+'.' if b else 'Forma base indeterminada.'
        return super().responder(texto)
