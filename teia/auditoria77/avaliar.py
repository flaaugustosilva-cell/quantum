"""Da raiz: python -B -S auditoria77/avaliar.py."""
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
from teia750 import ModeloDeExcecao
from teia770 import RegistroConservador

OUT=ROOT/'auditoria77/bruto.json'
DOMINIOS={'logistica':77101,'montagem':77117}
CASOS={'negado':24,'positivo_ausente':8,'excecao_oculta':12,'positivo_marcador':8,
       'contraditorio':8,'alternativa':8}
MODELO=ModeloDeExcecao(RegraDeComposicao('R','S','T'),'atributo','excecao',())


def corpus(dominio):
    rng=random.Random(DOMINIOS[dominio])
    eventos, consultas=[],[]
    for tipo,n in CASOS.items():
        for i in range(n):
            c,a,b=f'{dominio}-{i%3}',f'{tipo}-{i}',f'b{i}'
            chave=(c,a,'T',b)
            x=f'{a}-0'
            def caminho(x):
                eventos.extend([(x+'R',(c,a,'R',x),1,'F'),(x+'S',(c,x,'S',b),1,'G')])
            caminho(x)
            if tipo in ('negado','positivo_marcador','contraditorio'):
                sinal=-1 if tipo=='negado' else 1
                eventos.append((x+'M',(c,x,'atributo','excecao'),sinal,'H'))
            if tipo=='contraditorio':
                eventos.append((x+'N',(c,x,'atributo','excecao'),-1,'I'))
            if tipo=='excecao_oculta':
                eventos.append((x+'N',('alheio',x,'atributo','excecao'),-1,'I'))
            if tipo=='alternativa':
                x=f'{a}-1'
                caminho(x)
                eventos.append((x+'M',(c,x,'atributo','excecao'),-1,'H'))
            esperado={'negado':'derivada','alternativa':'derivada',
                      'positivo_marcador':'abstencao_excecao',
                      'contraditorio':'marcador_contraditorio'}.get(tipo,'abstencao_marcador_ausente')
            consultas.append(dict(tipo=tipo,chave=chave,esperado=esperado,intermediario=x,
                                  positiva=tipo in ('negado','alternativa','positivo_ausente')))
    rng.shuffle(eventos)
    rng.shuffle(consultas)
    return eventos,consultas


def verificar(resultado, consulta):
    assert resultado.estado==consulta['esperado']
    if resultado.estado=='derivada':
        c,a,_,b=consulta['chave']
        x=consulta['intermediario']
        assert [p.chave for p in resultado.prova.premissas]==[(c,a,'R',x),(c,x,'S',b)]
        assert resultado.marcador.chave==(c,x,'atributo','excecao')
        assert resultado.marcador.identificador==x+'M' and resultado.marcador.fonte=='H'


def semantica(dominio,db_path):
    eventos,consultas=corpus(dominio)
    db=RegistroConservador(db_path)
    inserir(db,eventos)
    for q in consultas:
        a=db.consultar_alternativas(q['chave'],MODELO)
        b=db.consultar_conservador(q['chave'],MODELO)
        verificar(b,q)
        q.update(v76=a.estado,v77=b.estado)
    q=next(q for q in consultas if q['tipo']=='negado')
    db.revisar('off',q['intermediario']+'M',ativa=False,autor='A',motivo='controle')
    assert db.consultar_conservador(q['chave'],MODELO).estado=='abstencao_marcador_ausente'
    db.revisar('on',q['intermediario']+'M',ativa=True,autor='A',motivo='controle')
    verificar(db.consultar_conservador(q['chave'],MODELO),q)
    db.close()
    return consultas


def escala(dominio,politica,path):
    eventos,consultas=corpus(dominio)
    eventos.extend((f'Z{i}',('ruido',f'z{i}','ruido','Z'),1,'F') for i in range(8192-len(eventos)))
    t=perf_counter()
    db=RegistroConservador(path)
    inserir(db,eventos)
    criacao=perf_counter()-t
    consultar=db.consultar_alternativas if politica=='v76' else db.consultar_conservador
    tempos=[]
    for i in range(129):
        q=consultas[i%len(consultas)]
        t=perf_counter()
        r=consultar(q['chave'],MODELO)
        tempos.append(perf_counter()-t)
        if politica=='v77':
            verificar(r,q)
    db.close()
    return dict(dominio=dominio,politica=politica,tempos_s=tempos,criacao_s=criacao,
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
            for p in ('v76','v77')[::1 if i%2==0 else -1]:
                cmd=[sys.executable,'-B','-S',__file__,d,p]
                r=subprocess.run(cmd,check=True,timeout=60,capture_output=True,text=True,preexec_fn=limitar)
                row=json.loads(r.stdout)
                assert row['rss_kib']<=256*1024
                rows.append(dict(row,repeticao=i+1))
    OUT.write_text(json.dumps(dict(semantica=sem,escala=rows),ensure_ascii=False,indent=2)+'\n')
    for d, qs in sem.items():
        for p in ('v76','v77'):
            g=[r for r in rows if (r['dominio'],r['politica'])==(d,p)]
            ms=[1000*t for r in g for t in r['tempos_s'][1:]]
            tp=sum(q['positiva'] and q[p]=='derivada' for q in qs)
            fp=sum(not q['positiva'] and q[p]=='derivada' for q in qs)
            print(d,p,'TP/FP',tp,fp,'p50/p95',median(ms),quantiles(ms,n=100,method='inclusive')[94],
                  'RSS',median(r['rss_kib'] for r in g),'bytes',median(r['bytes'] for r in g))


if __name__=='__main__':
    main()
