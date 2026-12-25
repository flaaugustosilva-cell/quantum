import resource
from time import perf_counter_ns
from statistics import median
from teia90 import Teia
t=Teia()
# Lotes limitados evitam materializar toda a base durante a ingestão.
for inicio in range(0,10000,10000):
 t.aprender(';'.join(f'obj{i} possui marcador;obj{i} possui atributo{i%100}' for i in range(inicio,min(inicio+10000,10000))))
a=[]
for _ in range(5):
 s=perf_counter_ns()
 for i in range(1000):t.descrever(f'obj{i}')
 a.append((perf_counter_ns()-s)/1e6)
print('Descrição µs:',median(a),'RSS KiB:',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
t.close()
