"""Bitset conversion + counting only (no SQLite), same masks and output."""
import time,statistics,json,random,sys
from teia450 import contar
rng=random.Random(450500);n=16384
p=[rng.getrandbits(n) for _ in range(16)];obs=[]
for _ in range(8):
 a=rng.getrandbits(n);b=rng.getrandbits(n)&~a;c=rng.getrandbits(n)&~(a|b);obs.append((a,b,c))
ref=contar(p,obs,n);out=[]
for th in (0,1,4):
 kw={} if th==0 else {'biblioteca':sys.argv[1],'trabalhadores':th}
 assert contar(p,obs,n,**kw)==ref
 ts=[]
 for i in range(11):
  ini=time.perf_counter();r=contar(p,obs,n,**kw);ts.append(time.perf_counter()-ini);assert r==ref
 out.append({'motor':'Python' if not th else f'C{th}','mediana_s':statistics.median(ts),'amostras_s':ts})
with open('resultados450-kernel.json','w') as f:json.dump({'entidades':n,'atributos':len(p),'alvos':len(obs),'regras':len(ref[0]),'dados':out},f,indent=2)
print(out)
