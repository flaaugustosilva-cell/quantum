"""Independent brute-force reference algorithm, synthetic holdout examples.
Not an independent linguistic corpus or third-party evaluation."""
import random,json,time
from itertools import combinations
from teia500 import Teia
def referencia(exemplos,perfil,atributos,minimo=4,cobertura=.8):
    saida=[]
    for alvo in atributos:
        regras=[]
        for k in (1,2):
            for ante in combinations(sorted(perfil),k):
                grupo=[x for x in exemplos if all(x.get(a)==1 for a in ante)]
                total=len(grupo);p=sum(x.get(alvo)==1 for x in grupo);n=sum(x.get(alvo)==-1 for x in grupo)
                c=sum(x.get(alvo)==2 for x in grupo)
                if total<minimo or c or (p and n) or max(p,n)<minimo or (p+n)/total<cobertura:continue
                sinal=1 if p else -1
                if any(x[1]==sinal and set(x[0])<set(ante) for x in regras):continue
                regras.append((ante,sinal,total,p,n,c))
        sinais={x[1] for x in regras}
        saida.append((next(iter(sinais)) if len(sinais)==1 else 0,regras))
    return saida
def forma(hs):
    return [(h['sinal'],[(tuple(r['antecedentes']),r['sinal'],r['total'],r['positivos'],r['negativos'],r['conflitos']) for r in h['regras']]) for h in hs]
def ensaio(lib):
    rng=random.Random(501991);resultados=[];origem=time.perf_counter()
    for k in range(150):
        t=Teia()
        try:
            perfil=['x'+str(i) for i in range(rng.randrange(1,7))]
            atributos=['z'+str(i) for i in range(4)]
            exemplos=[];rows=[]
            for i in range(rng.randrange(12,80)):
                e={p:rng.choices([0,1,-1,2],[2,6,1,1])[0] for p in perfil}
                for j,b in enumerate(atributos):
                    if k%3==0:e[b]=rng.choices([0,1,-1,2],[3,4,2,1])[0]
                    elif k%3==1:e[b]=(1 if j%2==0 else -1) if e[perfil[j%len(perfil)]]==1 else 0
                    else:e[b]=1 if all(e[p]==1 for p in perfil[:2]) else -1
                exemplos.append(e)
                for b,v in e.items():
                    if v==2:rows.extend([(f'a{i}','possui',b,1,'a'),(f'a{i}','possui',b,-1,'b')])
                    elif v:rows.append((f'a{i}','possui',b,v,'a'))
            rows.extend(('alvo','possui',b,1,'a') for b in perfil)
            with t.db:t.db.executemany('INSERT INTO alegacao VALUES (?,?,?,?,?)',rows)
            ref=referencia(exemplos,perfil,atributos);py=forma(t.avaliar_alternativas('alvo',atributos))
            nat=forma(t.avaliar_alternativas('alvo',atributos,biblioteca=lib,trabalhadores=4))
            resultados.append({'caso':k,'entidades':len(exemplos),'caracteristicas':len(perfil),'igual_py':ref==py,'igual_nativo':ref==nat,'hipoteses_ref':sum(bool(x[0]) for x in ref)})
            assert ref==py==nat,(k,ref,py,nat)
        finally:t.close()
    return {'casos':len(resultados),'alvos_por_caso':4,'iguais_py':sum(x['igual_py'] for x in resultados),
            'iguais_nativo':sum(x['igual_nativo'] for x in resultados),'segundos':time.perf_counter()-origem,'detalhes':resultados}
if __name__=='__main__':
    import sys
    d=ensaio(sys.argv[1])
    with open('resultados500-validacao.json','w') as f:json.dump(d,f,indent=2)
    print({k:v for k,v in d.items() if k!='detalhes'})
