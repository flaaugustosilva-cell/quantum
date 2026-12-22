"""Da raiz: python -B -S auditoria82/avaliar.py."""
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
from auditoria74.avaliar import inserir, oraculo
from teia740 import RegraDeComposicao
from teia820 import RegistroComFotografia

OUT=ROOT/'auditoria82/bruto.json'
REGRA=RegraDeComposicao('R','S','T')
DOMINIOS={'local':82109,'fanout':82121}


def carga(dominio):
    rng=random.Random(DOMINIOS[dominio])
    eventos,consultas=[],[]
    for i in range(64):
        a=f'a{i}' if dominio=='local' else f'a{i%4}'
        b=f'b{i}'
        chave='C',a,'T',b
        consultas.append(chave)
        x=f'x{i}'
        if dominio=='local':
            eventos.append((f'R{i}',('C',a,'R',x),1,'A'))
        else:
            x=f'x{(173*i)%384:03}'
        if i%4!=0:
            eventos.append((f'S{i}',('C',x,'S',b),1,'B'))
        if i%7==0:
            eventos.append((f'N{i}',chave,-1,'C'))
    if dominio=='fanout':
        eventos.extend((f'R{a}/{i}',('C',f'a{a}','R',f'x{i:03}'),1,'A')
                       for a in range(4) for i in range(384))
    eventos.extend((f'ruido-{i}',('C',f'z{i}','R','Z'),1,'C') for i in range(8192-len(eventos)))
    rng.shuffle(eventos)
    rng.shuffle(consultas)
    return eventos,consultas


def ensaio(dominio,politica,path):
    ev,qs=carga(dominio)
    db=RegistroComFotografia(path)
    inserir(db,ev)
    criacao=None
    if politica=='foto':
        t=perf_counter()
        foto=db.fotografar_contexto('C')
        criacao=perf_counter()-t
        ler=lambda: foto.consultar_lote(qs,(REGRA,))
    else:
        ler=lambda: tuple(db.consultar_derivacao_indexada(q,(REGRA,)) for q in qs)
    tempos=[]
    for _ in range(17):
        t=perf_counter()
        respostas=ler()
        tempos.append(perf_counter()-t)
    esperado=tuple(db.consultar_derivacao_indexada(q,(REGRA,)) for q in qs)
    assert respostas==esperado
    for q,resposta in zip(qs,respostas,strict=True):
        estado,prova=oraculo(ev,q,REGRA)
        assert resposta.estado==estado
        if resposta.prova:
            assert tuple((p.chave,p.identificador,p.fonte) for p in resposta.prova.premissas)==prova
    db.close()
    return dict(dominio=dominio,politica=politica,tempos_s=tempos,criacao_s=criacao,
                bytes=path.stat().st_size,rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def main():
    if len(sys.argv)==3:
        with TemporaryDirectory(dir=OUT.parent) as tmp:
            print(json.dumps(ensaio(*sys.argv[1:],Path(tmp)/'db')))
        return
    rows=[]
    for i in range(3):
        for d in DOMINIOS:
            for p in ('sql','foto')[::1 if i%2==0 else -1]:
                run=subprocess.run([sys.executable,'-B','-S',__file__,d,p],check=True,capture_output=True,
                                   text=True,timeout=60)
                row=json.loads(run.stdout)
                assert row['rss_kib']<=256*1024
                rows.append(dict(row,repeticao=i+1))
    OUT.write_text(json.dumps(dict(ensaios=rows),indent=2)+'\n')
    for d in DOMINIOS:
        for p in ('sql','foto'):
            g=[r for r in rows if (r['dominio'],r['politica'])==(d,p)]
            ms=[1000*t for r in g for t in r['tempos_s'][1:]]
            print(d,p,'p50/p95',median(ms),quantiles(ms,n=100,method='inclusive')[94],
                  'criacao ms', None if p=='sql' else 1000*median(r['criacao_s'] for r in g),
                  'RSS',median(r['rss_kib'] for r in g),'bytes',median(r['bytes'] for r in g))


if __name__=='__main__':
    main()
