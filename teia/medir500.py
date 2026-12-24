"""Measure end-to-end compound questions and batch induction in separate processes."""
import sys,time,statistics,json,tempfile,resource,random
from pathlib import Path
from teia400 import Teia as V40
from teia500 import Teia as V50

def pico():return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024
def med(f,rep):
    v=[];r=None
    for _ in range(rep):
        ini=time.perf_counter();r=f();v.append(time.perf_counter()-ini)
    return r,statistics.median(v),v

def consulta(versao,n,lib):
    C=V40 if versao==40 else V50
    with tempfile.TemporaryDirectory() as d:
        t=C(str(Path(d)/'db'))
        with t.db:
            t.db.execute("""WITH RECURSIVE seq(i) AS (SELECT 1 UNION ALL SELECT i+1 FROM seq WHERE i<?)
              INSERT INTO conceito SELECT i,'no'||i FROM seq""",(n,))
            for salto,r in [(1,'influencia'),(13,'influencia'),(97,'inibe'),(211,'influencia')]:
                t.db.execute("INSERT INTO fato SELECT 1+((id-1+?)%?),?,id,1,1 FROM conceito",(salto,n,r))
            t.db.execute("INSERT INTO fato VALUES (1,'possui',2,1,1)")
        q=' e '.join(['no1 possui no2','no2 influencia no1','no14 influencia no1','no98 inibe no1'])+'?'
        if versao==40:f=lambda:t.ciclo(q)
        elif lib:f=lambda:t.ciclo(q,biblioteca=lib,trabalhadores=4)
        else:f=lambda:t.ciclo(q)
        r,frio,_=med(f,1)
        assert 'Confirmado localmente' in r['resposta'],r
        r,quent,amostras=med(f,5)
        d={'versao':versao,'motor':'C4' if lib else 'Python','nos':n,'arestas':4*n,'proposicoes':4,
            'frio_s':frio,'quente_mediana_s':quent,'amostras_s':amostras,'pico_rss_mib':pico(),
            'contexto':r['contexto']}
        t.close();return d

def inducao(versao,n,lib):
    C=V40 if versao==40 else V50
    t=C();rng=random.Random(455);perfil=['x'+str(i) for i in range(8)];alvos=['z'+str(i) for i in range(8)]
    rows=[]
    for i in range(n):
        for j,b in enumerate(perfil):
            if (i+j)%3!=0:rows.append((f'a{i}','possui',b,1,'a'))
        for j,b in enumerate(alvos):
            s=1 if (i+j)%3!=0 else -1;rows.append((f'a{i}','possui',b,s,'a'))
    rows.extend(('alvo','possui',b,1,'a') for b in perfil)
    with t.db:t.db.executemany('INSERT INTO alegacao VALUES (?,?,?,?,?)',rows)
    if versao==40:f=lambda:[{'atributo':b,**t.inferir_atributo('alvo',b,max_passos=20_000_000)} for b in alvos]
    elif lib:f=lambda:t.avaliar_alternativas('alvo',alvos,max_passos=20_000_000,biblioteca=lib,trabalhadores=4,max_exemplos=4096)
    else:f=lambda:t.avaliar_alternativas('alvo',alvos,max_passos=20_000_000)
    r,_,_=med(f,1)
    r,m,amostras=med(f,3)
    d={'versao':versao,'motor':'C4' if lib else 'Python','entidades':n,'atributos':len(perfil),'alvos':len(alvos),
       'mediana_s':m,'amostras_s':amostras,'rss_mib':pico(),'resultados':r}
    t.close();return d
if __name__=='__main__':
    tipo,versao,n=sys.argv[1:4];lib=sys.argv[4] if len(sys.argv)>4 else None
    r=(consulta if tipo=='consulta' else inducao)(int(versao),int(n),lib)
    with open(f'resultados500-{tipo}-{versao}-{n}-{r["motor"]}.json','w') as f:json.dump(r,f,indent=2,ensure_ascii=False)
    print({k:v for k,v in r.items() if k not in ('resultados','contexto')})
