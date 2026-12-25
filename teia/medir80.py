import resource,sys
from time import perf_counter_ns
from statistics import median
from teia70 import Teia as V7
from teia80 import Teia as V8
v=sys.argv[1];t=(V8 if v=='8' else V7)();t.aprender(';'.join(f'obj{i} possui marcador;obj{i} possui atributo{i%100}' for i in range(10000)))
if v=='8':
    t.observar_logico('além disso',1,1,1);t.observar_logico('além disso',1,-1,-1)
def medir(f):
    ts=[]
    for _ in range(5):
        a=perf_counter_ns()
        for i in range(1000):f(i)
        ts.append((perf_counter_ns()-a)/1e6)
    return round(median(ts),2)
print(v,'consulta composta µs',medir(lambda i:t.compor(f'obj{i} possui marcador e também obj{i} possui atributo{i%100}')))
if v=='8':print('aprendida µs',medir(lambda i:t.compor_aprendido(f'obj{i} possui marcador [além disso] obj{i} possui atributo{i%100}')))
print('RSS KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss);t.close()
