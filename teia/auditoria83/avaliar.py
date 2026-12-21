"""Da raiz: python -B -S auditoria83/avaliar.py."""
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
from teia740 import RegraDeComposicao
from teia830 import RegistroComCache

OUT=ROOT/'auditoria83/bruto.json'
REGRA=RegraDeComposicao('R','S','T')
FLUXOS={'local':83103,'externo':83119}


def ensaio(fluxo,politica,path):
    rng=random.Random(FLUXOS[fluxo])
    db=RegistroComCache(path)
    db._db.execute('PRAGMA journal_mode=WAL')
    eventos,consultas=[],{}
    for c in ('C0','C1'):
        consultas[c]=[]
        for i in range(64):
            a,x,b=(f'{p}{i}' for p in 'axb')
            eventos.extend([(f'{c}R{i}',(c,a,'R',x),1,'F'),(f'{c}S{i}',(c,x,'S',b),1,'G')])
            consultas[c].append((c,a,'T',b))
        eventos.extend((f'{c}Z{i}',(c,f'z{i}','ruido','x'),1,'H') for i in range(4096-128))
        rng.shuffle(consultas[c])
    rng.shuffle(eventos)
    inserir(db,eventos)
    escritor=db if fluxo=='local' else RegistroComCache(path)
    tempos=[]
    ativa=True
    provas=0
    for i in range(33):
        if i and i%8==0:
            ativa=not ativa
            escritor.revisar(f'V{i}','C0S0',ativa=ativa,autor='A',motivo='M')
        c='C0' if i%3!=2 else 'C1'
        t=perf_counter()
        if politica=='cache':
            resultados=db.consultar_lote_atual(c,consultas[c],[REGRA])
        else:
            resultados=db.fotografar_contexto(c).consultar_lote(consultas[c],[REGRA])
        tempos.append(perf_counter()-t)
        referencia=db.fotografar_contexto(c).consultar_lote(consultas[c],[REGRA])
        assert resultados==referencia
        chave_alvo=(c,'a0','T','b0')
        assert resultados[consultas[c].index(chave_alvo)].estado==(
            'desconhecida' if c=='C0' and not ativa else 'derivada')
        assert len(db._cache_fotos)<=4
        provas+=len(resultados)
    if escritor is not db:
        escritor.close()
    db.close()
    return dict(fluxo=fluxo,politica=politica,tempos_s=tempos,comparacoes=provas,
                rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,bytes=path.stat().st_size)


def main():
    if len(sys.argv)==3:
        with TemporaryDirectory(dir=OUT.parent) as tmp:
            print(json.dumps(ensaio(*sys.argv[1:],Path(tmp)/'db')))
        return
    rows=[]
    for i in range(3):
        for fluxo in FLUXOS:
            for p in ('nova','cache')[::1 if i%2==0 else -1]:
                run=subprocess.run([sys.executable,'-B','-S',__file__,fluxo,p],check=True,
                                   capture_output=True,text=True,timeout=60)
                rows.append(dict(json.loads(run.stdout),repeticao=i+1))
    OUT.write_text(json.dumps(dict(ensaios=rows),indent=2)+'\n')
    for f in FLUXOS:
        for p in ('nova','cache'):
            g=[r for r in rows if (r['fluxo'],r['politica'])==(f,p)]
            ms=[1000*t for r in g for t in r['tempos_s'][1:]]
            print(f,p,'p50/p95',median(ms),quantiles(ms,n=100,method='inclusive')[94],
                  'frio',1000*median(r['tempos_s'][0] for r in g),
                  'RSS',median(r['rss_kib'] for r in g),'bytes',median(r['bytes'] for r in g))


if __name__=='__main__':
    main()
