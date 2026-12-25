import json,time,resource,random
from teia230 import Teia
rng=random.Random(230); t=Teia(); acertos=0; total=0; s=time.perf_counter()
for grupo in range(30):
    pista=f'pista{grupo}'; prop=f'propriedade{grupo}'; negativo=grupo%2==0
    for i in range(5):
        a=f'obj{grupo}x{i}'; t.observar(f'{a} possui {pista}; {a} '+('não ' if negativo else '')+f'possui {prop}','treino')
    a=f'novo{grupo}'; t.observar(f'{a} possui {pista}','teste'); h=t.induzir(a);total+=1
    acertos+=len(h)==1 and h[0]['atributo']==prop and h[0]['sinal']==(-1 if negativo else 1)
print(json.dumps({'acertos':acertos,'total':total,'tempo_total_ms':round((time.perf_counter()-s)*1000,2),'pico_RSS_MiB':round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,2)}));t.close()
