"""v45: shared bitset induction with optional actual OpenMP execution."""
from array import array
from itertools import combinations
import ctypes as ct
import sqlite3,sys
from pathlib import Path
from teia30 import normal
from teia440 import Teia as Base

def contar(perfis,obs,n,*,biblioteca=None,trabalhadores=1):
    """Masks are Python nonnegative ints; native implementation uses u64 words."""
    if type(trabalhadores)!=int or not 1<=trabalhadores<=8:raise ValueError('Limite de trabalhadores')
    if type(n)!=int or not 0<=n<=16384 or not 1<=len(perfis)<=16 or not 1<=len(obs)<=8:
        raise ValueError('Dimensões inválidas')
    if any(len(t)!=3 for t in obs) or any(type(v)!=int or v<0 or v.bit_length()>n for v in [*perfis,*(v for t in obs for v in t)]):
        raise ValueError('Máscaras inválidas')
    if any((p&neg) or (p&c) or (neg&c) for p,neg,c in obs):
        raise ValueError('Observações sobrepostas')
    regras=[(i,len(perfis)) for i in range(len(perfis))]+list(combinations(range(len(perfis)),2))
    if not regras:return regras,[[] for _ in obs]
    if biblioteca is None:
        if trabalhadores!=1:raise ValueError('Paralelismo requer biblioteca local')
        masks=[perfis[a] if b==len(perfis) else perfis[a]&perfis[b] for a,b in regras]
        return regras, [[(m.bit_count(),*((m&v).bit_count() for v in t)) for m in masks] for t in obs]
    if sys.byteorder!='little':raise ValueError('Motor requer little-endian')
    w=max(1,(n+63)//64)
    def words(xs):
        buf=array('Q')
        for v in xs:buf.frombytes(v.to_bytes(8*w,'little'))
        return buf
    p=words(perfis);o=words(v for t in obs for v in t)
    rs=array('I',(v for r in regras for v in r));y=array('I',[0])*(4*len(obs)*len(regras))
    if p.itemsize!=8 or rs.itemsize!=4:raise RuntimeError('ABI incompatível')
    lib=ct.CDLL(str(Path(biblioteca).resolve()));f=lib.contar450
    u32=ct.c_uint32;u64=ct.c_uint64
    f.argtypes=[u32,u32,u32,u32,ct.POINTER(u64),ct.POINTER(u64),ct.POINTER(u32),ct.POINTER(u32),ct.c_int]
    f.restype=None
    f(len(perfis),len(obs),len(regras),w,
      (u64*len(p)).from_buffer(p),(u64*len(o)).from_buffer(o),
      (u32*len(rs)).from_buffer(rs),(u32*len(y)).from_buffer(y),trabalhadores)
    return regras,[[tuple(y[j:j+4]) for j in range(t*4*len(regras),(t+1)*4*len(regras),4)] for t in range(len(obs))]

class Teia(Base):
    def avaliar_alternativas(self,alvo,atributos,*,minimo=4,cobertura=.8,max_exemplos=4096,
                            max_perfil=12,max_passos=2_000_000,biblioteca=None,trabalhadores=1):
        alvo=normal(alvo); atributos=list(dict.fromkeys(normal(b) for b in atributos))
        if not 1<=len(atributos)<=8 or any(not x or len(x)>128 for x in [alvo,*atributos]):raise ValueError('Limites inválidos')
        if not (2<=minimo<=1000 and .5<=cobertura<=1 and 1<=max_perfil<=16 and minimo<=max_exemplos<=16384 and 1000<=max_passos<=20_000_000):raise ValueError('Limites inválidos')
        if self.db.in_transaction:raise ValueError('Transação aberta')
        def vazio(estado):return [{'atributo':b,'estado':estado,'sinal':0,'regras':[]} for b in atributos]
        self.db.execute('BEGIN');passos=0
        def progresso():
            nonlocal passos
            passos+=1000
            return passos>=max_passos
        self.db.set_progress_handler(progresso,1000)
        try:
            linhas=self.db.execute("""SELECT b,min(s),max(s) FROM alegacao WHERE a=? AND r='possui' GROUP BY b LIMIT ?""",(alvo,max_perfil+len(atributos)+1)).fetchall()
            if len(linhas)>max_perfil+len(atributos):return vazio('limite de perfil')
            vistos={b for b,_,_ in linhas}
            perfil=sorted(b for b,lo,hi in linhas if lo==hi==1)
            if len(perfil)>max_perfil:return vazio('limite de perfil')
            if not perfil:return vazio('evidência insuficiente')
            q=','.join('?' for _ in perfil)
            ids=[a for a, in self.db.execute(f"""SELECT DISTINCT a FROM
                (SELECT a,b FROM alegacao WHERE r='possui' AND b IN ({q}) AND a<>?
                GROUP BY a,b HAVING min(s)=1 AND max(s)=1) LIMIT ?""",(*perfil,alvo,max_exemplos+1))]
            if len(ids)>max_exemplos:return vazio('limite de exemplos')
            idx={a:i for i,a in enumerate(ids)}
            nomes=list(dict.fromkeys(perfil+atributos));qi=','.join('?' for _ in nomes)
            pm={b:0 for b in perfil};om={b:[0,0,0] for b in atributos}
            for start in range(0,len(ids),256):
                lote=ids[start:start+256];qq=','.join('?' for _ in lote)
                for a,b,lo,hi in self.db.execute(f"""SELECT a,b,min(s),max(s) FROM alegacao WHERE
                    a IN ({qq}) AND r='possui' AND b IN ({qi}) GROUP BY a,b""",(*lote,*nomes)):
                    bit=1<<idx[a]
                    if b in pm and lo==hi==1:pm[b]|=bit
                    if b in om:om[b][0 if lo==hi==1 else 1 if lo==hi==-1 else 2]|=bit
        except sqlite3.OperationalError as e:
            if getattr(e,'sqlite_errorcode',None)==sqlite3.SQLITE_INTERRUPT:return vazio('limite de operações')
            raise
        finally:
            self.db.set_progress_handler(None,0);self.db.rollback()
        regras,contagens=contar([pm[b] for b in perfil],[om[b] for b in atributos],len(ids),biblioteca=biblioteca,trabalhadores=trabalhadores)
        out=[]
        for b,ctg in zip(atributos,contagens):
            aceitas=[]
            if b in vistos:out.append({'atributo':b,'estado':'atributo já observado','sinal':0,'regras':[]});continue
            for (i,j),(total,p,n,c) in zip(regras,ctg):
                ante=sorted([perfil[i]]+([perfil[j]] if j<len(perfil) else []))
                if total<minimo or c or (p and n) or max(p,n)<minimo or (p+n)/total<cobertura:continue
                s=1 if p else -1
                if any(x['sinal']==s and set(x['antecedentes'])<set(ante) for x in aceitas):continue
                aceitas.append({'antecedentes':ante,'sinal':s,'total':total,'positivos':p,'negativos':n,'conflitos':c,'ausentes':total-p-n-c,'cobertura':(p+n)/total})
            sinais={r['sinal'] for r in aceitas}
            out.append({'atributo':b,'estado':'hipótese' if len(sinais)==1 else 'hipóteses concorrentes' if sinais else 'evidência insuficiente',
                        'sinal':next(iter(sinais)) if len(sinais)==1 else 0,'regras':aceitas})
        return out
