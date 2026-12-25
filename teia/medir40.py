from teia40 import Teia
from tempfile import TemporaryDirectory
from pathlib import Path
from time import perf_counter
from statistics import median
import resource
with TemporaryDirectory() as d:
    p=Path(d)/'teia.db';t=Teia(p)
    inicio=perf_counter()
    t.aprender(';'.join(f'n{i} possui marcador;n{i} possui atributo{i%100}' for i in range(10000)),origem='sintético')
    print('treino s',round(perf_counter()-inicio,3))
    print('conceitos',t.db.execute('select count(*) from conceito').fetchone()[0])
    print('relações',t.db.execute('select count(*) from fato').fetchone()[0])
    tempos=[]
    for _ in range(7):
        inicio=perf_counter()
        for i in range(1000):assert t.consultar(f'n{i} tem marcador?').startswith('Sim.')
        tempos.append((perf_counter()-inicio)*1000)
    print('mediana us/consulta',round(median(tempos),2))
    t.aprender(';'.join(f'n{i} influencia n{(i+1)%10000}' for i in range(10000)))
    inicio=perf_counter();resultado=t.simular('n0');print('simulação cadeia circular',resultado[0],resultado[3],round((perf_counter()-inicio)*1000,2),'ms')
    t.close();print('disco bytes após adicionar influências',p.stat().st_size)
    print('pico RSS KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
