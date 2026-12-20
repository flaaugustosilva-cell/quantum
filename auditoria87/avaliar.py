"""Da raiz: python -B -S auditoria87/avaliar.py."""
from collections import Counter
import json
from pathlib import Path
import random
import resource
from statistics import median, quantiles
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from auditoria74.avaliar import inserir
from teia870 import RegistroPorUnidades

OUT=ROOT/'auditoria87/bruto.json'
DOMINIOS={'inventario':87103,'ordens':87119}
MAPA={**{f'alias{i}':'espelho' for i in range(8)},'A':'A','B':'B','C':'C',
      'F-pos':'F','F-neg':'F','oculto1':'falso1','oculto2':'falso2'}
CASOS={
    'amplificacao':(20,[(f'alias{i}',-1) for i in range(8)]+[('A',1),('B',1)],1),
    'consenso':(12,[('A',1),('B',1),('C',1)],1),
    'empate':(8,[('A',1),('B',1),('C',-1),('F-neg',-1)],0),
    'conflito':(8,[('A',1),('F-pos',1),('F-neg',-1)],0),
    'sem_mapa':(4,[('sem1',1),('sem2',1),('sem3',1)],0),
    'correlacao_oculta':(4,[('A',1),('oculto1',-1),('oculto2',-1)],1),
}


def oracle(linhas,mapa):
    grupos={}
    desconhecidas=Counter()
    for fonte,sinal in linhas:
        if fonte in mapa:
            grupos.setdefault(mapa[fonte],[]).append(sinal)
        else:
            desconhecidas[fonte]+=1
    pos=tuple(sorted(u for u,v in grupos.items() if min(v)==1))
    neg=tuple(sorted(u for u,v in grupos.items() if max(v)==-1))
    conflito=tuple(sorted(set(grupos)-set(pos)-set(neg)))
    sinal=1 if len(pos)>=2 and len(pos)>len(neg) else -1 if len(neg)>=2 and len(neg)>len(pos) else 0
    return sinal,pos,neg,conflito,tuple(sorted(desconhecidas.items()))


def maioria(sinais):
    soma=sum(sinais)
    return (soma>0)-(soma<0)


def decodificar(a):
    return {'sustentada':1,'refutada':-1,'abstencao':0}[a.estado],a.favoraveis,a.contrarias,a.conflitos,a.fontes_sem_unidade


def semantica(d,path):
    rng=random.Random(DOMINIOS[d])
    ev,casos=[],[]
    for tipo,(n,linhas,verdade) in CASOS.items():
        for i in range(n):
            k=(f'{d}{i%3}',f'{tipo}-{i}','relacao',f'objeto-{i}')
            fator=rng.choice((-1,1))
            observacoes=[(f,s*fator) for f,s in linhas]
            ev.extend((f'{tipo}-{i}-{j}',k,s,f) for j,(f,s) in enumerate(observacoes))
            casos.append((tipo,k,observacoes,verdade*fator))
    rng.shuffle(ev)
    db=RegistroPorUnidades(path)
    inserir(db,ev)
    resultados=[]
    for tipo,k,linhas,verdade in casos:
        atual=db.consultar_unidades(k,MAPA.items())
        assert decodificar(atual)==oracle(linhas,MAPA)
        fontes={}
        for f,s in linhas:
            fontes.setdefault(f,set()).add(s)
        resultados.append(dict(tipo=tipo,chave=k,verdade=verdade,unidades=decodificar(atual),
                               observacoes=maioria(s for _,s in linhas),
                               fontes=maioria(next(iter(v)) for v in fontes.values() if len(v)==1)))
    k=next(q['chave'] for q in resultados if q['tipo']=='consenso')
    id_ = next(id_ for id_,ky,_,f in ev if ky==k and f=='A')
    sinal=next(s for idreg,_,s,_ in ev if idreg==id_)
    db.substituir('V',id_,'N',-sinal,autor='editor',motivo='controle')
    db.close()
    db=RegistroPorUnidades(path)
    linhas=[(f,s) for i,ky,s,f in ev if ky==k and i!=id_]+[('A',-sinal)]
    assert decodificar(db.consultar_unidades(k,MAPA.items()))==oracle(linhas,MAPA)
    db.revisar('off','N',ativa=False,autor='editor',motivo='controle')
    assert decodificar(db.consultar_unidades(k,MAPA.items()))==oracle(linhas[:-1],MAPA)
    db.close()
    return resultados


def escala(p,path):
    k=('escala','a','r','b')
    db=RegistroPorUnidades(path)
    observacoes=[(f'alias{i%8}',-1) if i<1000 else ('A' if i%2 else 'B',1) for i in range(1024)]
    inserir(db,[(str(i),k,s,f) for i,(f,s) in enumerate(observacoes)])
    esperado=oracle(observacoes,MAPA)
    tempos=[]
    for _ in range(129):
        t=perf_counter()
        a=db.consultar_unidades(k,MAPA.items()) if p=='v87' else db.consultar(k)
        tempos.append(perf_counter()-t)
        if p=='v87':
            assert decodificar(a)==esperado
        else:
            assert a.contrarias==1000 and a.favoraveis==24
    db.close()
    return dict(politica=p,tempos_s=tempos,rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def limitar():
    lim=256*1024*1024
    resource.setrlimit(resource.RLIMIT_AS,(lim,lim))


def main():
    if len(sys.argv)==2:
        with TemporaryDirectory(dir=OUT.parent) as tmp:
            print(json.dumps(escala(sys.argv[1],Path(tmp)/'db')))
        return
    with TemporaryDirectory(dir=OUT.parent) as tmp:
        dados={d:semantica(d,Path(tmp)/f'{d}.db') for d in DOMINIOS}
    rows=[]
    for i in range(3):
        for p in ('direto','v87')[::1 if i%2==0 else -1]:
            run=subprocess.run([sys.executable,'-B','-S',__file__,p],check=True,capture_output=True,
                               text=True,timeout=60,preexec_fn=limitar)
            row=json.loads(run.stdout)
            assert row['rss_kib']<=256*1024
            rows.append(dict(row,repeticao=i+1))
    OUT.write_text(json.dumps(dict(semantica=dados,escala=rows),ensure_ascii=False,indent=2)+'\n')
    for d,qs in dados.items():
        for campo in ('observacoes','fontes','unidades'):
            print(d,campo,Counter((q['verdade'],q[campo][0] if campo=='unidades' else q[campo]) for q in qs))
    for p in ('direto','v87'):
        ms=[1000*t for r in rows if r['politica']==p for t in r['tempos_s'][1:]]
        print(p,'p50/p95',median(ms),quantiles(ms,n=100,method='inclusive')[94])


if __name__=='__main__':
    main()
