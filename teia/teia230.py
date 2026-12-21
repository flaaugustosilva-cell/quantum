"""Experimental rule induction over source-separated claims; no LLM."""
from teia220 import Teia as Base
from teia30 import normal, REL
import re
from collections import Counter

class Teia(Base):
    def __init__(self, arquivo=':memory:'):
        super().__init__(arquivo)
        self.db.execute('CREATE INDEX IF NOT EXISTS alegacao_perfil ON alegacao(r,b,a,s)')

    def perfil_alegado(self, a):
        return {b:s for b,s in self.db.execute("SELECT b,min(s) FROM alegacao WHERE a=? AND r='possui' GROUP BY b HAVING min(s)=max(s)",(normal(a),))}

    def induzir(self, alvo, minimo=3, limite=64):
        """Discover single-feature implications, excluding the target entity.
        All candidate statistics read one snapshot; conflicting claims excluded.
        No rule or prediction is promoted to a fact.
        """
        if not 2<=minimo<=100 or not 1<=limite<=128: raise ValueError('Limites inválidos')
        alvo=normal(alvo)
        if self.db.in_transaction: raise ValueError('Transação aberta')
        self.db.execute('BEGIN')
        try:
            perfil=self.perfil_alegado(alvo)
            conflitos={b for b, in self.db.execute("SELECT b FROM alegacao WHERE a=? AND r='possui' GROUP BY b HAVING min(s)<>max(s)",(alvo,))}
            votos=Counter(); regras={}
            for atributo in sorted(b for b,s in perfil.items() if s==1)[:limite]:
                rows=self.db.execute('''WITH exemplos AS (SELECT a FROM alegacao WHERE r='possui' AND b=? AND a<>? GROUP BY a HAVING min(s)=1),
                observacoes AS (SELECT x.a,x.b,min(x.s) s,max(x.s) mx FROM exemplos e JOIN alegacao x ON x.a=e.a WHERE x.r='possui' GROUP BY x.a,x.b)
                SELECT b,sum(s=1 AND mx=1),sum(s=-1 AND mx=-1),sum(s<>mx) FROM observacoes GROUP BY b ORDER BY b''',(atributo,alvo))
                for b,p,n,c in rows:
                    if b in perfil or b in conflitos or c or (p and n) or max(p,n)<minimo:continue
                    sinal=1 if p else -1
                    votos[b,sinal]+=1
                    regras.setdefault((b,sinal),[]).append((atributo,max(p,n)))
            return [{'atributo':b,'sinal':s,'regras':regras[b,s]} for b,s in sorted(votos) if not votos[b,-s]][:limite]
        finally:self.db.rollback()

    def explicar_hipoteses(self, alvo):
        hs=self.induzir(alvo)
        if not hs:return 'Não encontrei hipótese sem contraexemplos registrados.'
        return 'Hipóteses, não fatos: '+'; '.join(normal(alvo)+' '+('não ' if h['sinal']<0 else '')+'tem '+h['atributo']+' (pistas: '+', '.join(f'{a}: {n} exemplos' for a,n in h['regras'])+')' for h in hs)+'.'

    def observar_natural(self,texto,fonte):
        """Small conservative extension: explicit copula and property lists.
        Unsupported sentences rejected, never guessed.
        """
        if len(texto)>16000:raise ValueError('Texto longo')
        aceitas=0; rejeitadas=[]
        for frase in re.split(r'[;\n]+|(?<=\.)\s+',texto):
            q=normal(frase).rstrip('.')
            if not q:continue
            if re.search(r'\b(todo|toda|todos|todas|alguns|algumas|nenhum|nenhuma|nem|ou|mas|porque|quando|embora|não só|sem|que|talvez|pode|se|segundo)\b',q) or '?' in q:
                rejeitadas.append(frase);continue
            m=re.fullmatch(r'(.+?) (é|são) (?:um|uma) (.+)',q)
            if m:q=m[1]+' é um tipo de '+m[3]
            q=re.sub(r'^(o|a|os|as) ','',q)
            n,rej=self.observar(q,fonte)
            aceitas+=n
            if rej:rejeitadas.append(frase)
        return aceitas,rejeitadas
