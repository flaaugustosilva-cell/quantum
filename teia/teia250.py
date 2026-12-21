"""v25: bounded, abstaining 1/2-property implication search.
All counts refer to entities, not the number of sources.
"""
from itertools import combinations
import sqlite3
from teia30 import normal
from teia240 import Teia as Base

class Teia(Base):
    def inferir_atributo(self,alvo,atributo,*,minimo=4,cobertura=0.8,
                        max_perfil=12,max_exemplos=4096,max_passos=2_000_000):
        """Find supported rules for one target attribute, excluding the target.
        No missing-value imputation; no persistence or promotion. On budget
        exhaustion no hypothesis is returned, even if some rules passed.
        """
        if not (2<=minimo<=1000 and 0.5<=cobertura<=1 and
                1<=max_perfil<=16 and minimo<=max_exemplos<=100_000 and
                1000<=max_passos<=20_000_000):
            raise ValueError('Limites inválidos')
        alvo,atributo=normal(alvo),normal(atributo)
        if not alvo or not atributo or len(alvo)>128 or len(atributo)>128:
            raise ValueError('Nome inválido')
        if self.db.in_transaction:raise ValueError('Transação aberta')
        self.db.execute('BEGIN')
        passos=0
        def progresso():
            nonlocal passos
            passos+=1000
            return passos>=max_passos
        self.db.set_progress_handler(progresso,1000)
        def vazio(estado):return {'estado':estado,'sinal':0,'regras':[]}
        try:
            if self.db.execute("SELECT 1 FROM alegacao WHERE a=? AND r='possui' AND b=? LIMIT 1",(alvo,atributo)).fetchone():
                return vazio('atributo já observado')
            perfil=[x[0] for x in self.db.execute("""SELECT b FROM alegacao
                WHERE a=? AND r='possui' AND b<>? GROUP BY b HAVING min(s)=1 AND max(s)=1
                ORDER BY b LIMIT ?""",(alvo,atributo,max_perfil+1))]
            if len(perfil)>max_perfil:return vazio('limite de perfil')
            regras=[]
            for tamanho in (1,2):
                for ante in combinations(perfil,tamanho):
                    grupo="""SELECT a FROM alegacao WHERE r='possui' AND b=? AND a<>?
                             GROUP BY a HAVING min(s)=1 AND max(s)=1"""
                    selecao=' INTERSECT '.join([grupo]*tamanho)
                    params=[v for b in ante for v in (b,alvo)]
                    # At most max_exemplos+1 entities are materialized; no estimate
                    # from a truncated sample is accepted.
                    sql=f"""WITH grupo AS ({selecao} LIMIT ?),
                        obs AS (SELECT g.a,min(x.s) lo,max(x.s) hi FROM grupo g
                        LEFT JOIN alegacao x ON x.a=g.a AND x.r='possui' AND x.b=?
                        GROUP BY g.a)
                        SELECT count(*),coalesce(sum(lo=1 AND hi=1),0),
                        coalesce(sum(lo=-1 AND hi=-1),0),coalesce(sum(lo<>hi),0)
                        FROM obs"""
                    total,p,n,c=self.db.execute(sql,(*params,max_exemplos+1,atributo)).fetchone()
                    if total>max_exemplos:return vazio('limite de exemplos')
                    if total<minimo or c or (p and n) or max(p,n)<minimo or (p+n)/total<cobertura:
                        continue
                    # Suppress redundant refinements with the same sign.
                    sinal=1 if p else -1
                    if any(r['sinal']==sinal and set(r['antecedentes'])<set(ante) for r in regras):
                        continue
                    regras.append({'antecedentes':list(ante),'sinal':sinal,'total':total,
                        'positivos':p,'negativos':n,'conflitos':c,'ausentes':total-p-n-c,
                        'cobertura':(p+n)/total})
            if not regras:return vazio('evidência insuficiente')
            sinais={r['sinal'] for r in regras}
            return {'estado':'hipótese' if len(sinais)==1 else 'hipóteses concorrentes',
                    'sinal':next(iter(sinais)) if len(sinais)==1 else 0,'regras':regras}
        except sqlite3.OperationalError as e:
            if getattr(e,'sqlite_errorcode',None)==sqlite3.SQLITE_INTERRUPT:
                return vazio('limite de operações')
            raise
        finally:
            self.db.set_progress_handler(None,0)
            self.db.rollback()

    def explicar_atributo(self,alvo,atributo,**limites):
        h=self.inferir_atributo(alvo,atributo,**limites)
        if not h['sinal']:return 'Não concluído: '+h['estado']+'.'
        enunciado=normal(alvo)+(' não possui ' if h['sinal']<0 else ' possui ')+normal(atributo)
        detalhes=[' + '.join(r['antecedentes'])+f": {r['positivos']+r['negativos']}/{r['total']} observados, {r['ausentes']} ausentes" for r in h['regras']]
        return 'Hipótese, não fato: '+enunciado+'; evidências: '+'; '.join(detalhes)+'.'
