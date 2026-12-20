"""Da raiz: python -B -S auditoria86/avaliar.py."""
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
from teia690 import RegistroContinuo
from teia860 import RegistroComSubstituicao

OUT=ROOT/'auditoria86/bruto.json'
DOMINIOS={'setores':86103,'linhas':86119}
POLITICAS=('append','sequencial','atomica')


def ensaio(dominio,politica,path):
    rng=random.Random(DOMINIOS[dominio])
    db=RegistroComSubstituicao(path)
    chaves=[(dominio,f'A{i}','relacao',f'B{i}') for i in range(128)]
    mudou=set(rng.sample(range(128),32))
    independentes=set(sorted(mudou)[::2])
    sinais=[rng.choice((-1,1)) for _ in chaves]
    registros=[(f'O{i}',k,sinais[i],'origem') for i,k in enumerate(chaves)]
    registros.extend((f'G{i}',chaves[i],sinais[i],'outra') for i in sorted(independentes))
    inserir(db,registros)
    estados={id_:(k,s,True) for id_,k,s,_ in registros}
    tempos,retries=[],[]
    janelas=[]
    def trocar(i):
        old,new=f'O{i}',f'N{i}'
        sinal=-sinais[i]
        if politica=='atomica':
            return db.substituir(f'V{i}',old,new,sinal,autor='A',motivo='deriva')
        if politica=='sequencial':
            revisou=db.revisar(f'V{i}',old,ativa=False,autor='A',motivo='deriva')
            if revisou:
                janelas.append(db.consultar(chaves[i]).estado)
        return db.observar(new,chaves[i],sinal,fonte='origem')

    for i in sorted(mudou):
        t=perf_counter()
        assert trocar(i)
        tempos.append(perf_counter()-t)
        if politica!='append':
            estados[f'O{i}']=(chaves[i],sinais[i],False)
        estados[f'N{i}']=(chaves[i],-sinais[i],True)
    novas=[(f'Z{i}',(dominio,f'Z{i}','nova',f'Y{i}'),rng.choice((-1,1)),'origem') for i in range(32)]
    inserir(db,novas)
    estados.update({id_:(k,s,True) for id_,k,s,_ in novas})
    for i in sorted(mudou):
        t=perf_counter()
        assert not trocar(i)
        retries.append(perf_counter()-t)
    db.close()
    db=RegistroContinuo(path)
    resultados=[]
    for i,chave in enumerate(chaves+[k for _,k,_,_ in novas]):
        ativa=[s for k,s,on in estados.values() if k==chave and on]
        esperado=(ativa.count(1),ativa.count(-1))
        q=db.consultar(chave)
        assert (q.favoraveis,q.contrarias)==esperado
        if i<128 and i not in mudou:
            assert q.favoraveis+q.contrarias==1
        if i in independentes and politica!='append':
            assert q.estado=='contraditória'
        resultados.append(dict(chave=chave,estado=q.estado,contagens=esperado))
    db.close()
    return dict(dominio=dominio,politica=politica,tempos_s=tempos,retries_s=retries,
                janelas=janelas,resultados=resultados,bytes=path.stat().st_size,
                rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def limitar():
    lim=256*1024*1024
    resource.setrlimit(resource.RLIMIT_AS,(lim,lim))


def main():
    if len(sys.argv)==3:
        with TemporaryDirectory(dir=OUT.parent) as tmp:
            print(json.dumps(ensaio(*sys.argv[1:],Path(tmp)/'db'),ensure_ascii=False))
        return
    rows=[]
    for i in range(3):
        for d in DOMINIOS:
            for p in POLITICAS[i:]+POLITICAS[:i]:
                run=subprocess.run([sys.executable,'-B','-S',__file__,d,p],check=True,
                                   capture_output=True,text=True,timeout=60,preexec_fn=limitar)
                rows.append(dict(json.loads(run.stdout),repeticao=i+1))
    for d in DOMINIOS:
        for i in range(1,4):
            seq,atom=[next(r for r in rows if (r['dominio'],r['politica'],r['repeticao'])==(d,p,i))
                      for p in ('sequencial','atomica')]
            assert seq['resultados']==atom['resultados']
    OUT.write_text(json.dumps(dict(ensaios=rows),ensure_ascii=False,indent=2)+'\n')
    for d in DOMINIOS:
        for p in POLITICAS:
            g=[r for r in rows if (r['dominio'],r['politica'])==(d,p)]
            ms=[1000*t for r in g for t in r['tempos_s']]
            print(d,p,'p50/p95',median(ms),quantiles(ms,n=100,method='inclusive')[94],
                  'janelas',sum(len(r['janelas']) for r in g),
                  'RSS',median(r['rss_kib'] for r in g),'bytes',median(r['bytes'] for r in g))


if __name__=='__main__':
    main()
