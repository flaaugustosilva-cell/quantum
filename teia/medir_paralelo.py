from teia200 import Teia
from time import perf_counter
from statistics import median
with __import__('contextlib').closing(Teia()) as t:
 t.carregar((f'obj{i} possui marcador' for i in range(10000)))
 f=[f'obj{i} possui marcador' for i in range(128)]
 for nome,fn in [('snapshot sequencial',lambda:[v for _,v in t.comparar_interpretacoes(f)]),('threads 2',lambda:t.lote_paralelo(f,2)),('threads 4',lambda:t.lote_paralelo(f,4))]:
  tempos=[]
  for _ in range(7):
   s=perf_counter();assert fn()==[1]*128;tempos.append((perf_counter()-s)*1000)
  print(nome,round(median(tempos),3),'ms/lote')
