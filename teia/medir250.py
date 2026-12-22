"""Measure abstention budget on an oversized synthetic claim group."""
import json,time,resource,tempfile
from pathlib import Path
from teia250 import Teia
if __name__=='__main__':
    resultados=[]
    for n in (10000,100000,500000):
        with tempfile.TemporaryDirectory() as d:
            t=Teia(str(Path(d)/'alegacoes.db'))
            with t.db:
                t.db.execute("""WITH RECURSIVE seq(i) AS (SELECT 1 UNION ALL SELECT i+1 FROM seq WHERE i<?)
                    INSERT INTO alegacao SELECT 'e'||i,'possui','x',1,'synt' FROM seq""",(n,))
                t.db.execute("""INSERT INTO alegacao SELECT a,'possui','z',1,'synt' FROM alegacao WHERE b='x'""")
            t.observar('alvo possui x','synt')
            ini=time.perf_counter()
            r=t.inferir_atributo('alvo','z',max_exemplos=4096)
            resultados.append({'entidades_treino':n,'alegacoes':2*n+1,'duracao_s':time.perf_counter()-ini,
                'estado':r['estado'],'sinal':r['sinal'],'pico_rss_mib_acumulado':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024})
            assert r['sinal']==0 and r['estado'] in ('limite de exemplos','limite de operações')
            t.close()
    with open('resultados250-limites.json','w') as f:json.dump(resultados,f,indent=2)
    print(json.dumps(resultados,indent=2))
