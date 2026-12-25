import sys, tempfile, resource, time, statistics, os
from teia100 import Teia as V10
from teia200 import *
v=int(sys.argv[1]); n=int(sys.argv[2]); cls=V10 if v==10 else globals()['V'+str(v)]
with tempfile.TemporaryDirectory() as d:
 t=cls(d+'/base.db'); start=time.perf_counter()
 for k in range(0,n,100):t.aprender(';'.join(f'obj{i} possui marcador;obj{i} possui atributo{i%100}' for i in range(k,min(n,k+100))))
 carga=time.perf_counter()-start
 def medir(fn):
  tempos=[]
  for _ in range(5):
   s=time.perf_counter_ns()
   for i in range(1000):fn(i%n)
   tempos.append((time.perf_counter_ns()-s)/1e6)
  return statistics.median(tempos)
 print(f'{v},{n},{t.db.execute("select count(*) from conceito").fetchone()[0]},{t.db.execute("select count(*) from fato").fetchone()[0]},{carga:.3f},{medir(lambda i:t.consultar(f"obj{i} possui marcador")):.3f},{medir(lambda i:t.descrever(f"obj{i}")):.3f},{int(next(x for x in open('/proc/self/status') if x.startswith('VmHWM:')).split()[1])/1024:.2f},{os.path.getsize(d+"/base.db")}',flush=True)
 t.close()
