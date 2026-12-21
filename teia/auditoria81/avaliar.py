"""Da raiz: python -B -S auditoria81/avaliar.py."""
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
from teia800 import RegistroIntegrado
from teia810 import RegistroIndexado

OUT=ROOT/'auditoria81/bruto.json'
REGRA=RegraDeComposicao('R','S','T')
CHAVE=('C','A','T','B')
SEEDS={'negativas':81103,'mistas':81119,'controle':81131}


def carga(tipo):
    rng=random.Random(SEEDS[tipo])
    if tipo=='controle':
        ev=[(f'P{i}',('C','A','R',f'p{i:05}'),1,'F') for i in range(384)]
        ev.append(('S',('C','p00383','S','B'),1,'G'))
    else:
        ev=[]
        for i in range(16384):
            k=('C','A','R',f'n{i:05}')
            ev.append((f'N{i}',k,-1,'F'))
            if tipo=='mistas' and rng.randrange(3)!=0:
                ev.append((f'X{i}',k,1,'G'))
        ev.extend((f'P{i}',('C','A','R',f'p{i:05}'),1,'F') for i in range(16))
        ev.append(('S',('C','p00015','S','B'),1,'G'))
    rng.shuffle(ev)
    return ev


def ensaio(tipo,politica,path):
    ev=carga(tipo)
    db=RegistroIntegrado(path)
    t=perf_counter()
    inserir(db,ev)
    carga_s=perf_counter()-t
    db.close()
    t=perf_counter()
    db=(RegistroIndexado if politica=='v81' else RegistroIntegrado)(path)
    abertura=perf_counter()-t
    consultar=db.consultar_derivacao_indexada if politica=='v81' else db.consultar_derivacao
    esperado='limite' if tipo=='controle' else 'derivada'
    medidas=[]
    for _ in range(129):
        t=perf_counter()
        r=consultar(CHAVE,(REGRA,))
        medidas.append(perf_counter()-t)
        assert r.estado==esperado
        if r.prova:
            assert [(p.identificador,p.fonte) for p in r.prova.premissas]==[('P15','F'),('S','G')]
    passos=0
    def contar():
        nonlocal passos
        passos+=100
        return 0
    db._db.set_progress_handler(contar,100)
    try:
        assert consultar(CHAVE,(REGRA,)).estado==esperado
    finally:
        db._db.set_progress_handler(None,0)
    disco=path.stat().st_size
    t=perf_counter()
    db.observar_lote([(f'Q{i}',('C','A','ruido',f'z{i}'),1,'Q') for i in range(128)])
    escrita=perf_counter()-t
    if tipo!='controle':
        db.revisar('off','P15',ativa=False,autor='A',motivo='M')
        assert consultar(CHAVE,(REGRA,)).estado=='desconhecida'
        db.revisar('on','P15',ativa=True,autor='A',motivo='M')
        assert consultar(CHAVE,(REGRA,)).estado=='derivada'
    db.close()
    return dict(tipo=tipo,politica=politica,n=len(ev),tempos_s=medidas,passos=passos,bytes=disco,
                carga_s=carga_s,abertura_s=abertura,escrita_s=escrita,
                rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def main():
    if len(sys.argv)==3:
        with TemporaryDirectory(dir=OUT.parent) as tmp:
            print(json.dumps(ensaio(*sys.argv[1:],Path(tmp)/'db')))
        return
    linhas=[]
    for i in range(3):
        for tipo in SEEDS:
            for p in ('v80','v81')[::1 if i%2==0 else -1]:
                result=subprocess.run([sys.executable,'-B','-S',__file__,tipo,p],check=True,
                                      capture_output=True,text=True,timeout=60)
                linhas.append(dict(json.loads(result.stdout),repeticao=i+1))
    OUT.write_text(json.dumps(dict(ensaios=linhas),indent=2)+'\n')
    for tipo in SEEDS:
        for p in ('v80','v81'):
            g=[r for r in linhas if (r['tipo'],r['politica'])==(tipo,p)]
            ms=[1000*t for r in g for t in r['tempos_s'][1:]]
            print(tipo,p,'p50/p95',median(ms),quantiles(ms,n=100,method='inclusive')[94],
                  {k:median(r[k] for r in g) for k in ('passos','bytes','abertura_s','escrita_s','rss_kib')})


if __name__=='__main__':
    main()
