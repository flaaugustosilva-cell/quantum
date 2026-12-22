import sys,tempfile,time,statistics,os
from teia210 import Teia
n=int(sys.argv[1]);
with tempfile.TemporaryDirectory() as d:
 t=Teia(d+'/base.db');start=time.perf_counter()
 t.carregar((f'obj{i} possui {a}' for i in range(n) for a in ('marcador',f'atributo{i%100}')))
 carga=time.perf_counter()-start
 ids=[t.id(f'obj{i}') for i in range(1000)];b=t.id('marcador')
 def medir(fn):
  vals=[]
  for _ in range(7):
   s=time.perf_counter_ns()
   for i in range(1000):fn(i)
   vals.append((time.perf_counter_ns()-s)/1e6)
  return round(statistics.median(vals),3)
 print(dict(n=n,conceitos=t.db.execute('select count(*) from conceito').fetchone()[0],relacoes=t.db.execute('select count(*) from fato').fetchone()[0],carga_s=round(carga,3),texto_us=medir(lambda i:t.consultar(f'obj{i} possui marcador')),ids_us=medir(lambda i:t.consultar_ids(ids[i],'possui',b)),ram_MiB=round(int(next(x for x in open('/proc/self/status') if x.startswith('VmHWM:')).split()[1])/1024,2),disco_bytes=os.path.getsize(d+'/base.db')),flush=True)
 t.close()
