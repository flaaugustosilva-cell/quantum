from teia50 import Teia
from time import perf_counter_ns
from statistics import median
import resource
t=Teia()
t.aprender('gato possui pelos')
for k in range(256):
    t.ensinar_frase(f'peixe conector{k} escamas','peixe possui escamas')
    t.ensinar_frase(f'ave conector{k} penas','ave possui penas')
    if k+1 in (1,16,64,256):
        tempos=[]
        for _ in range(7):
            inicio=perf_counter_ns()
            for j in range(1000):
                assert t.consultar(f'gato conector{j%(k+1)} pelos?').startswith('Sim.')
            tempos.append((perf_counter_ns()-inicio)/1e6)
        print(k+1,'construções',round(median(tempos),2),'us por consulta; pico RSS KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
t.close()
