"""Compare v5/v6 in separate Linux processes with identical factual graph."""
import sys,resource
from time import perf_counter_ns
from statistics import median
from pathlib import Path
from tempfile import TemporaryDirectory
from teia50 import Teia as V5
from teia60 import Teia as V6
from corpus60 import FATOS,TERMOS,CONECTORES,AVALIACAO,semantica

def medir(f,n):
    tempos=[]
    for _ in range(7):
        inicio=perf_counter_ns()
        for i in range(n):f(i)
        tempos.append((perf_counter_ns()-inicio)/n/1000)
    return round(median(tempos),2)

v=sys.argv[1] if len(sys.argv)>1 else '6'
with TemporaryDirectory() as d:
    path=Path(d)/'teia.db';t=(V5 if v=='5' else V6)(path)
    t.aprender(';'.join(f'obj{i} possui marcador;obj{i} possui atributo{i%100}' for i in range(10000)))
    t.aprender(FATOS)
    print('versão',v,'conceitos',t.db.execute('SELECT count(*) FROM conceito').fetchone()[0],
          'fatos',t.db.execute('SELECT count(*) FROM fato').fetchone()[0])
    if v=='6':
        inicio=perf_counter_ns()
        for termo,(nome,fs) in TERMOS.items():
            for f in fs:t.observar_termo(f)
        for meio,(r,fs) in CONECTORES.items():
            for f in fs:t.observar_conector(f)
        print('24 observações sem rótulo, ms',round((perf_counter_ns()-inicio)/1e6,2))
        print('hipótese lexical us',medir(lambda i:t.candidatos_termo('bichano'),1000))
        print('hipótese conector us',medir(lambda i:t.candidatos_conector('é dotado de'),1000))
        print('hipóteses corretas',sum(t.candidatos_termo(a)==('única',[t.id(b)],3) for a,(b,_) in TERMOS.items())+
            sum((lambda x:x[0]=='única' and t.rotulo(x[1][0])==r)(t.candidatos_conector(m)) for m,(r,_) in CONECTORES.items()),'/ 8')
        for a,(b,_) in TERMOS.items():t.confirmar_termo(a,b)
        for m,(r,_) in CONECTORES.items():t.confirmar_conector(m,r)
    acertos=sum(semantica(t,q)==sem and t.responder(q).startswith(r) for q,sem,r in AVALIACAO)
    print('teste de interpretação e resposta',acertos,'/',len(AVALIACAO))
    print('consulta canônica us',medir(lambda i:t.consultar(f'obj{i%10000} possui marcador?'),2000))
    if v=='6':
        print('consulta aprendida us',medir(lambda i:t.consultar(f'obj{i%10000} é dotado de marcador?'),2000))
        print('contextos',t.db.execute('SELECT count(*) FROM contexto_termo').fetchone()[0]+t.db.execute('SELECT count(*) FROM contexto_conector').fetchone()[0])
    t.close()
    print('disco bytes',path.stat().st_size)
    print('pico RSS KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
