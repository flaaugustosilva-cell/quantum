import resource,sys
from time import perf_counter_ns
from statistics import median
from teia60 import Teia as V6
from teia70 import Teia as V7
from corpus60 import preparar
v=sys.argv[1];t=(V7 if v=='7' else V6)();preparar(t)
t.aprender(';'.join(f'obj{i} possui marcador;obj{i} possui atributo{i%100}' for i in range(10000)))
def medir(f):
    ts=[]
    for _ in range(7):
        a=perf_counter_ns()
        for i in range(1000):f(i)
        ts.append((perf_counter_ns()-a)/1000/1000)
    return round(median(ts),2)
print('versão',v,'conceitos',t.db.execute('select count(*) from conceito').fetchone()[0])
print('consulta simples µs',medir(lambda i:t.consultar(f'obj{i} possui marcador?')))
if v=='7':print('composta 2 proposições µs',medir(lambda i:t.compor(f'obj{i} possui marcador e também obj{i} possui atributo{i%100}')))
print('pico RSS KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
t.close()
