import resource,sys
from time import perf_counter_ns
from statistics import median
from teia90 import Teia as V9
from teia100 import Teia as V10
v=sys.argv[1];t=(V9 if v=='9' else V10)()
for inicio in range(0,10000,100):
 t.aprender(';'.join(f'obj{i} possui marcador;obj{i} possui atributo{i%100}' for i in range(inicio,inicio+100)))
if v=='10':
 for f,b in [('gatos','gato'),('patos','pato')]:t.observar_flexao(f,b)
def medir(fn):
 a=[]
 for _ in range(5):
  s=perf_counter_ns()
  for i in range(1000):fn(i)
  a.append((perf_counter_ns()-s)/1e6)
 return median(a)
print(v,'descrição µs',medir(lambda i:t.descrever(f'obj{i}')))
if v=='10':print('flexão µs',medir(lambda i:t.sugerir_base('lobos')))
print('RSS KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss);t.close()
