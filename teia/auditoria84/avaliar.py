"""Da raiz: python -B -S auditoria84/avaliar.py."""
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
from teia840 import RegistroAdaptativo

OUT=ROOT/'auditoria84/bruto.json'
REGRA=RegraDeComposicao('R','S','T')
PERFIS={'estavel':84103,'revisoes':84119}
POLITICAS=('sql','cache','adaptativa')


def ensaio(perfil,politica,path):
    rng=random.Random(PERFIS[perfil])
    db=RegistroAdaptativo(path)
    eventos,qs=[],[]
    for i in range(64):
        a,x,b=(f'{p}{i}' for p in 'axb')
        qs.append(('C',a,'T',b))
        eventos.extend([(f'R{i}',('C',a,'R',x),1,'F'),(f'S{i}',('C',x,'S',b),1,'G')])
    eventos.extend((f'z{i}',('C',f'z{i}','R','z'),1,'Z') for i in range(8192-len(eventos)))
    rng.shuffle(eventos)
    rng.shuffle(qs)
    inserir(db,eventos)
    originais=db.consultar_lote_sql('C',qs,[REGRA])
    alternativa=list(originais)
    alvo=qs.index(('C','a0','T','b0'))
    from teia740 import Derivacao
    alternativa[alvo]=Derivacao('desconhecida')
    alternativa=tuple(alternativa)
    consultar={'sql':db.consultar_lote_sql,'cache':db.consultar_lote_atual,
               'adaptativa':db.consultar_lote_adaptativo}[politica]
    tempos=[]
    revisoes=[]
    ativa=True
    for i in range(128 if perfil=='estavel' else 32):
        if perfil=='revisoes':
            ativa=not ativa
            t=perf_counter()
            db.revisar(f'R{i}','S0',ativa=ativa,autor='A',motivo='M')
            revisoes.append(perf_counter()-t)
        t=perf_counter()
        respostas=consultar('C',qs,[REGRA])
        tempos.append(perf_counter()-t)
        assert respostas==(originais if ativa else alternativa)
    controles=[]
    for n in (0,1,31,32,64,128):
        chaves=(qs*2)[:n]
        assert db.consultar_lote_adaptativo('C',chaves,[REGRA])==db.consultar_lote_sql('C',chaves,[REGRA])
        controles.append(n)
    db.close()
    return dict(perfil=perfil,politica=politica,tempos_s=tempos,revisoes_s=revisoes,controles=controles,
                comparacoes=64*len(tempos),rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def main():
    if len(sys.argv)==3:
        with TemporaryDirectory(dir=OUT.parent) as tmp:
            print(json.dumps(ensaio(*sys.argv[1:],Path(tmp)/'db')))
        return
    rows=[]
    for i in range(3):
        for perfil in PERFIS:
            for p in POLITICAS[i:]+POLITICAS[:i]:
                run=subprocess.run([sys.executable,'-B','-S',__file__,perfil,p],check=True,
                                   capture_output=True,text=True,timeout=60)
                row=json.loads(run.stdout)
                assert row['rss_kib']<=256*1024
                rows.append(dict(row,repeticao=i+1))
    OUT.write_text(json.dumps(dict(ensaios=rows),indent=2)+'\n')
    for f in PERFIS:
        for p in POLITICAS:
            g=[r for r in rows if (r['perfil'],r['politica'])==(f,p)]
            ms=[1000*t for r in g for t in r['tempos_s'][1:]]
            print(f,p,'sessao ms',1000*median(sum(r['tempos_s'])+sum(r['revisoes_s']) for r in g),
                  'p50/p95',median(ms),quantiles(ms,n=100,method='inclusive')[94],
                  'frio',1000*median(r['tempos_s'][0] for r in g),'RSS',median(r['rss_kib'] for r in g))


if __name__=='__main__':
    main()
