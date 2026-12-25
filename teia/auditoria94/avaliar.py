"""Da raiz: PYTHONPATH=. python -B -S auditoria94/avaliar.py."""
import json
from pathlib import Path
import random
import resource
from statistics import median, quantiles
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

from teia740 import RegraDeComposicao
from teia820 import RegistroComFotografia

R=RegraDeComposicao('R','S','T')
MODOS=('direto','v74','v81','v82')


def executar(seed,modo,p):
    rng=random.Random(seed)
    ev,qs=[],[]
    for i in range(128):
        a,b,x=f'a{i}',f'b{i}',f'x{i}'
        k=('C',a,'T',b)
        esperado='derivada' if i<64 else 'refutada' if i<96 else 'desconhecida'
        qs.append((i,k,esperado))
        if i<64:
            ev.extend([(f'R{i}',('C',a,'R',x),1,'F'),(f'S{i}',('C',x,'S',b),1,'G')])
        elif i<96:
            ev.append((f'N{i}',k,-1,'F'))
    ev.extend((f'Z{i}',('C',f'z{i}','ruido','b'),1,'F') for i in range(8192-len(ev)))
    rng.shuffle(qs)
    rng.shuffle(ev)
    db=RegistroComFotografia(p)
    for i in range(0,len(ev),128):
        db.observar_lote(ev[i:i+128])
    ks=[k for _,k,_ in qs]
    t=perf_counter()
    foto=db.fotografar_contexto('C') if modo=='v82' else None
    construcao=perf_counter()-t
    def consulta():
        if modo=='v82':
            return foto.consultar_lote(ks,[R])
        if modo=='direto':
            return tuple(db.consultar(k) for k in ks)
        ler=db.consultar_derivacao if modo=='v74' else db.consultar_derivacao_indexada
        return tuple(ler(k,[R]) for k in ks)
    tempos=[]
    for _ in range(11):
        t=perf_counter()
        resp=consulta()
        tempos.append(perf_counter()-t)
        for (i,_,estado),r in zip(qs,resp,strict=True):
            assert r.estado==('desconhecida' if modo=='direto' and estado=='derivada' else estado)
            if modo!='direto' and r.prova:
                assert [(q.identificador,q.fonte) for q in r.prova.premissas]==[(f'R{i}','F'),(f'S{i}','G')]
    acertos=sum(r.estado==esperado for (_,_,esperado),r in zip(qs,resp,strict=True))
    db.close()
    return dict(seed=seed,modo=modo,construcao_s=construcao,tempos_s=tempos,acertos=acertos,
                bytes=p.stat().st_size,rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


if len(sys.argv)==3:
    with TemporaryDirectory() as tmp:
        print(json.dumps(executar(int(sys.argv[1]),sys.argv[2],Path(tmp)/'db')))
else:
    rows=[]
    for i in range(3):
        for seed in (94103,94119):
            for modo in MODOS[i:]+MODOS[:i]:
                r=subprocess.run([sys.executable,'-B','-S',__file__,str(seed),modo],check=True,
                                 capture_output=True,text=True,timeout=60)
                rows.append(json.loads(r.stdout))
    Path('auditoria94/bruto.json').write_text(json.dumps(rows,indent=2)+'\n')
    for modo in MODOS:
        g=[r for r in rows if r['modo']==modo]
        ms=[1000*t for r in g for t in r['tempos_s'][1:]]
        print(modo,'acertos',g[0]['acertos'],'p50/p95',median(ms),quantiles(ms,n=100,method='inclusive')[94],
              'construcao ms',1000*median(r['construcao_s'] for r in g),
              'RSS',median(r['rss_kib'] for r in g),'bytes',median(r['bytes'] for r in g))
