"""Da raiz: python -B -S auditoria79/avaliar.py."""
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
from teia790 import PlanoTransferencia, RegistroComTransferencia

OUT=ROOT/'auditoria79/bruto.json'
DOMINIOS={'expedicao':79107,'sensores':79133}
REGRA=RegraDeComposicao('R','S','T')
PLANO=PlanoTransferencia(REGRA,('origem-a','origem-b'),(('P','sonda','1'),('P','sonda','2')))
CASOS=(('compativel',24),('divergente',12),('ausente',8),('conflito',8),('latente',4))


def corpus(dominio):
    ev,qs=[],[]
    rng=random.Random(DOMINIOS[dominio])
    for ref in PLANO.referencias:
        for i, sonda in enumerate(PLANO.sondas):
            ev.append((f'{ref}{i}',(ref,*sonda),1 if i==0 else -1,'instrumento'))
    for tipo,n in CASOS:
        for j in range(n):
            c=f'{dominio}-{tipo}-{j}'
            x=f'x{rng.randrange(8)}'
            ev+= [(c+'r',(c,'a','R',x),1,'mapa'),(c+'s',(c,x,'S','b'),1,'mapa')]
            ev.append((c+'p',(c,*PLANO.sondas[0]),1,'instrumento'))
            if tipo!='ausente':
                ev.append((c+'q',(c,*PLANO.sondas[1]),1 if tipo=='divergente' else -1,'instrumento'))
            if tipo=='conflito':
                ev.append((c+'x',(c,*PLANO.sondas[1]),1,'outra'))
            esperado={'divergente':'alvo_divergente','ausente':'alvo_indeterminado',
                      'conflito':'alvo_indeterminado'}.get(tipo,'derivada')
            qs.append(dict(chave=(c,'a','T','b'),tipo=tipo,esperado=esperado,x=x))
    rng.shuffle(ev)
    rng.shuffle(qs)
    return ev,qs


def verificar(saida,q):
    assert saida.estado==q['esperado']
    c=q['chave'][0]
    if saida.prova:
        assert [(p.chave,p.identificador,p.fonte) for p in saida.prova.premissas]==[
            ((c,'a','R',q['x']),c+'r','mapa'),((c,q['x'],'S','b'),c+'s','mapa')]
    else:
        assert saida.falha==(c,*PLANO.sondas[1])


def ensaio(dominio, politica, escala, path):
    ev,qs=corpus(dominio)
    if escala:
        ev.extend((f'Z{i}',('ruido',f'z{i}','tag','Z'),1,'F') for i in range(8192-len(ev)))
    t=perf_counter()
    db=RegistroComTransferencia(path)
    inserir(db,ev)
    criacao=perf_counter()-t
    tempos=[]
    n=129 if escala else len(qs)
    for i in range(n):
        q=qs[i%len(qs)]
        t=perf_counter()
        r=db.consultar_transferencia(q['chave'],PLANO) if politica=='v79' else db.consultar_derivacao(q['chave'],(REGRA,))
        tempos.append(perf_counter()-t)
        if politica=='v79':
            verificar(r,q)
        else:
            assert r.estado=='derivada'
        q[politica]=r.estado
    if not escala:
        q=next(q for q in qs if q['tipo']=='compativel')
        if politica=='v79':
            db.revisar('off','origem-b1',ativa=False,autor='A',motivo='M')
            assert db.consultar_transferencia(q['chave'],PLANO).estado=='referencia_divergente'
            db.revisar('on','origem-b1',ativa=True,autor='A',motivo='M')
            verificar(db.consultar_transferencia(q['chave'],PLANO),q)
            db.observar('N',q['chave'],-1,fonte='direta')
            assert db.consultar_transferencia(q['chave'],PLANO).estado=='refutada'
    db.close()
    return dict(dominio=dominio,politica=politica,consultas=qs if not escala else None,
                tempos_s=tempos,criacao_s=criacao,bytes=path.stat().st_size,
                rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def limitar():
    limite=256*1024*1024
    resource.setrlimit(resource.RLIMIT_AS,(limite,limite))


def main():
    if len(sys.argv)==3:
        with TemporaryDirectory(dir=OUT.parent) as tmp:
            print(json.dumps(ensaio(*sys.argv[1:],True,Path(tmp)/'db')))
        return
    sem=[]
    with TemporaryDirectory(dir=OUT.parent) as tmp:
        for d in DOMINIOS:
            for p in ('v74','v79'):
                sem.append(ensaio(d,p,False,Path(tmp)/f'{d}-{p}'))
    rows=[]
    for i in range(3):
        for d in DOMINIOS:
            for p in ('v74','v79')[::1 if i%2==0 else -1]:
                run=subprocess.run([sys.executable,'-B','-S',__file__,d,p],check=True,capture_output=True,
                                   text=True,timeout=60,preexec_fn=limitar)
                row=json.loads(run.stdout)
                assert row['rss_kib']<=256*1024
                rows.append(dict(row,repeticao=i+1))
    OUT.write_text(json.dumps(dict(semantica=sem,escala=rows),ensure_ascii=False,indent=2)+'\n')
    for s in sem:
        p=s['politica']
        print(s['dominio'],p,'TP',sum(q[p]=='derivada' and q['tipo']=='compativel' for q in s['consultas']),
              'FP',sum(q[p]=='derivada' and q['tipo']!='compativel' for q in s['consultas']))
    for d in DOMINIOS:
        for p in ('v74','v79'):
            g=[r for r in rows if (r['dominio'],r['politica'])==(d,p)]
            ms=[1000*t for r in g for t in r['tempos_s'][1:]]
            print(d,p,'p50/p95',median(ms),quantiles(ms,n=100,method='inclusive')[94],
                  'RSS',median(r['rss_kib'] for r in g),'bytes',median(r['bytes'] for r in g))


if __name__=='__main__':
    main()
