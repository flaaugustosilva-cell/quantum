"""Da raiz: python -B -S auditoria78/avaliar.py."""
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
from teia780 import RegistroMultimarcador

OUT=ROOT/'auditoria78/bruto.json'
DOMINIOS={'entregas':78103,'colecoes':78119}
REGRA=RegraDeComposicao('intermedia','autoriza','disponivel')


def corpus(dominio):
    rng=random.Random(DOMINIOS[dominio])
    eventos,treino,teste=[],[],[]
    for fase,tamanhos in (
        ('treino',{'positivo':12,'A':8,'B':8}),
        ('teste',{'positivo':24,'A':12,'B':12,'oculto':4,'alternativa':8}),
    ):
        for tipo,n in tamanhos.items():
            for i in range(n):
                a=f'{fase}/{tipo}/{i:02}'
                c=f'{dominio}/{fase}/{i%3}'
                b=f'{a}/alvo'
                chave=c,a,'disponivel',b
                x=f'{a}/0'
                def caminho(x):
                    eventos.extend([(x+'r',(c,a,'intermedia',x),1,'mapa'),
                                    (x+'s',(c,x,'autoriza',b),1,'manual')])
                caminho(x)
                if tipo in ('A','B','alternativa'):
                    valor='A' if tipo=='alternativa' else tipo
                    eventos.append((x+'m',(c,x,'tipo',valor),1,'fonte'))
                if fase=='treino' and tipo=='A':
                    eventos.append((x+'z',(c,x,'tipo','Z-redundante'),1,'fonte'))
                if tipo in ('positivo','A') and i%2==0:
                    eventos.append((x+'i',(c,x,'tipo','incidental'),1,'fonte'))
                if tipo=='alternativa':
                    x=f'{a}/1'
                    caminho(x)
                positiva=tipo in ('positivo','alternativa')
                if fase=='treino':
                    treino.append((chave,positiva))
                else:
                    teste.append(dict(chave=chave,tipo=tipo,positiva=positiva,intermediario=x))
    rng.shuffle(eventos)
    rng.shuffle(treino)
    rng.shuffle(teste)
    return eventos,treino,teste


def oraculo(eventos,chave,valores):
    c,a,_,b=chave
    dados={}
    for id_, k, s,f in eventos:
        if k[0]==c:
            dados.setdefault(k,[]).append((s,id_,f))
    caminhos=[]
    for k, linhas in dados.items():
        if k[:3]!=(c,a,'intermedia') or {s for s,_,_ in linhas}!={1}:
            continue
        x=k[3]
        k2=(c,x,'autoriza',b)
        if {s for s,_,_ in dados.get(k2,())}=={1}:
            bloqueios=[v for v in valores if any(s==1 for s,_,_ in dados.get((c,x,'tipo',v),()))]
            caminhos.append((x,k,k2,bloqueios))
    caminhos.sort()
    if not caminhos:
        return 'desconhecida',(),None
    escolhido=next((p for p in caminhos if not p[3]),caminhos[0])
    x,k1,k2,bloqueios=escolhido
    prova=tuple((k,*min((i,f) for s,i,f in dados[k] if s==1)) for k in (k1,k2))
    if bloqueios:
        k=(c,x,'tipo',bloqueios[0])
        return 'abstencao_excecao',prova,(k,*min((i,f) for s,i,f in dados[k] if s==1))
    return 'derivada',prova,None


def checar(x,esperado):
    m=x.marcador
    prova=tuple((p.chave,p.identificador,p.fonte) for p in x.prova.premissas) if x.prova else ()
    assert (x.estado,prova,(m.chave,m.identificador,m.fonte) if m else None)==esperado


def semantica(dominio,path):
    ev,treino,qs=corpus(dominio)
    db=RegistroMultimarcador(path)
    inserir(db,ev)
    base=db.ajustar_excecao(REGRA,'tipo',treino)
    nova=db.ajustar_marcadores(REGRA,'tipo',treino)
    assert base.valor=='A' and nova.valores==('A','B')
    for valor,suporte in zip(nova.valores,nova.suportes,strict=True):
        assert set(suporte)=={k for k,y in treino if not y and k[1].startswith(f'treino/{valor}/')}
    for q in qs:
        k=q['chave']
        a=db.consultar_alternativas(k,base)
        b=db.consultar_marcadores(k,nova)
        checar(a,oraculo(ev,k,(base.valor,)))
        checar(b,oraculo(ev,k,nova.valores))
        q.update(v76=a.estado,v78=b.estado)
    db.close()
    return qs


def escala(dominio,politica,path):
    ev,treino,qs=corpus(dominio)
    ev.extend((f'z{i}',('ruido',f'z{i}','tipo','z'),1,'ruido') for i in range(8192-len(ev)))
    db=RegistroMultimarcador(path)
    inserir(db,ev)
    t=perf_counter()
    if politica=='v78':
        modelo=db.ajustar_marcadores(REGRA,'tipo',treino)
        consultar=db.consultar_marcadores
        valores=modelo.valores
    else:
        modelo=db.ajustar_excecao(REGRA,'tipo',treino)
        consultar=db.consultar_alternativas
        valores=(modelo.valor,)
    ajuste=perf_counter()-t
    tempos=[]
    for i in range(129):
        chave=qs[i%len(qs)]['chave']
        t=perf_counter()
        x=consultar(chave,modelo)
        tempos.append(perf_counter()-t)
        checar(x,oraculo(ev,chave,valores))
    db.close()
    return dict(dominio=dominio,politica=politica,ajuste_s=ajuste,tempos_s=tempos,
                bytes=path.stat().st_size,rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def limitar():
    limite=256*1024*1024
    resource.setrlimit(resource.RLIMIT_AS,(limite,limite))


def main():
    if len(sys.argv)==3:
        with TemporaryDirectory(dir=OUT.parent) as tmp:
            print(json.dumps(escala(*sys.argv[1:],Path(tmp)/'db')))
        return
    with TemporaryDirectory(dir=OUT.parent) as tmp:
        sem={d:semantica(d,Path(tmp)/f'{d}.db') for d in DOMINIOS}
    rows=[]
    for i in range(3):
        for d in DOMINIOS:
            for p in ('v76','v78')[::1 if i%2==0 else -1]:
                run=subprocess.run([sys.executable,'-B','-S',__file__,d,p],check=True,timeout=60,
                                   capture_output=True,text=True,preexec_fn=limitar)
                row=json.loads(run.stdout)
                assert row['rss_kib']<=256*1024
                rows.append(dict(row,repeticao=i+1))
    OUT.write_text(json.dumps(dict(semantica=sem,escala=rows),ensure_ascii=False,indent=2)+'\n')
    for d,qs in sem.items():
        for p in ('v76','v78'):
            g=[r for r in rows if (r['dominio'],r['politica'])==(d,p)]
            ms=[1000*t for r in g for t in r['tempos_s'][1:]]
            tp=sum(q['positiva'] and q[p]=='derivada' for q in qs)
            fp=sum(not q['positiva'] and q[p]=='derivada' for q in qs)
            print(d,p,'TP/FP',tp,fp,'p50/p95',median(ms),quantiles(ms,n=100,method='inclusive')[94],
                  'ajuste',1000*median(r['ajuste_s'] for r in g),
                  'RSS',median(r['rss_kib'] for r in g),'bytes',median(r['bytes'] for r in g))


if __name__=='__main__':
    main()
