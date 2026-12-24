import tempfile,time,statistics,os,sys,json,resource,random
from teia220 import Teia
n=int(sys.argv[1]);rng=random.Random(87)
with tempfile.TemporaryDirectory() as d:
 t=Teia(d+'/base.db');s=time.perf_counter();t.carregar_sintetico(n);carga=time.perf_counter()-s
 ids=[rng.randrange(102,n+102) for _ in range(1000)]
 def medir(fn):
  vals=[]
  for _ in range(5):
   s=time.perf_counter_ns()
   for i in ids:fn(i)
   vals.append((time.perf_counter_ns()-s)/1e6)
  return round(statistics.median(vals),3)
 def consulta(i):assert t.consultar_ids(i,'possui',1)==1
 def texto(i):assert t.consultar(f'obj{i-102} possui marcador').startswith('Sim.')
 print(json.dumps(dict(n=n,conceitos=t.db.execute('select count(*) from conceito').fetchone()[0],relacoes=t.db.execute('select count(*) from fato').fetchone()[0],carga_s=round(carga,3),ids_us=medir(consulta),texto_us=medir(texto),ram_MiB=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,2),disco_bytes=os.path.getsize(d+'/base.db'))));t.close()
