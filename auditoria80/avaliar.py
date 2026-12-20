"""Da raiz: python -B -S auditoria80/avaliar.py."""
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
from teia740 import RegraDeComposicao
from teia780 import ModeloMultimarcador
from teia790 import PlanoTransferencia
from teia800 import RegistroIntegrado

OUT=ROOT/'auditoria80/bruto.json'
DOMINIOS={'laboratorio':80103,'municipal':80123}
REGRA=RegraDeComposicao('R','S','T')
MODELO=ModeloMultimarcador(REGRA,'tipo',('A','B'),())
PLANO=PlanoTransferencia(REGRA,('r1','r2'),(('p','sonda','v'),))
POLITICAS=('v74','v78','v79','v80')


def corpus(dominio):
    rng=random.Random(DOMINIOS[dominio])
    ev=[(r,(r,'p','sonda','v'),1,'medicao') for r in PLANO.referencias]
    qs=[]
    for tipo,n in [('simples',12),('alternativa',12),('excecao',12),('mudanca',12),
                   ('oculta',4),('latente',4)]:
        for i in range(n):
            c=f'{dominio}/{tipo}/{i}'
            chave=c,'a','T','b'
            x=f'{rng.randrange(1, 100):03}'
            ev.extend([(c+'R',(c,'a','R',x),1,'mapa'),(c+'S',(c,x,'S','b'),1,'mapa'),
                       (c+'P',(c,'p','sonda','v'),-1 if tipo=='mudanca' else 1,'medicao')])
            if tipo in ('alternativa','excecao'):
                ev.append((c+'M',(c,x,'tipo','A' if i%2==0 else 'B'),1,'atributo'))
            if tipo=='alternativa':
                ev.extend([(c+'R2',(c,'a','R','zz'),1,'manual'),(c+'S2',(c,'zz','S','b'),1,'manual')])
            respostas=dict(v74='derivada',
                           v78='abstencao_excecao' if tipo=='excecao' else 'derivada',
                           v79='alvo_divergente' if tipo=='mudanca' else 'derivada',
                           v80={'excecao':'abstencao_excecao','mudanca':'alvo_divergente'}.get(tipo,'derivada'))
            qs.append(dict(chave=chave,tipo=tipo,positiva=tipo in ('simples','alternativa'),
                           respostas=respostas,intermediario='zz' if tipo=='alternativa' else x))
    rng.shuffle(ev)
    rng.shuffle(qs)
    return ev,qs


def consultar(db,p,q):
    k=q['chave']
    if p=='v74':
        r=db.consultar_derivacao(k,(REGRA,))
    elif p=='v78':
        r=db.consultar_marcadores(k,MODELO)
    elif p=='v79':
        r=db.consultar_transferencia(k,PLANO)
    else:
        r=db.consultar_integrado(k,MODELO,PLANO)
    return r


def checar(p,r,q):
    assert r.estado==q['respostas'][p]
    c=q['chave'][0]
    if r.estado=='derivada' and p in ('v78','v80'):
        x=q['intermediario']
        ids=[c+'R2',c+'S2'] if q['tipo']=='alternativa' else [c+'R',c+'S']
        fonte='manual' if q['tipo']=='alternativa' else 'mapa'
        assert [(w.chave,w.identificador,w.fonte) for w in r.prova.premissas]==[
            ((c,'a','R',x),ids[0],fonte),((c,x,'S','b'),ids[1],fonte)]
    if p=='v80' and q['tipo']=='excecao':
        assert r.marcador.identificador==c+'M'
    if p=='v80' and q['tipo']=='mudanca':
        assert r.sonda==(c,'p','sonda','v')


def semantica(d,path):
    ev,qs=corpus(d)
    db=RegistroIntegrado(path/'um.db')
    outro=RegistroIntegrado(path/'dois.db')
    inserir(db,ev)
    inserir(outro,list(reversed(ev)))
    for q in qs:
        for p in POLITICAS:
            r=consultar(db,p,q)
            checar(p,r,q)
            assert consultar(outro,p,q)==r
            q[p]=r.estado
    assert not any(db.observar_lote(ev[:32]))
    for q in qs:
        checar('v80',consultar(db,'v80',q),q)
    q=next(q for q in qs if q['tipo']=='simples')
    id_=q['chave'][0]+'P'
    db.revisar('off',id_,ativa=False,autor='A',motivo='controle')
    assert consultar(db,'v80',q).estado=='alvo_indeterminado'
    db.revisar('on',id_,ativa=True,autor='A',motivo='controle')
    checar('v80',consultar(db,'v80',q),q)
    db.close()
    outro.close()
    return qs


def escala(d,path):
    ev,qs=corpus(d)
    ev.extend((f'z{i}',('ruido',f'z{i}','ruido','Z'),1,'controle') for i in range(8192-len(ev)))
    db=RegistroIntegrado(path)
    inserir(db,ev)
    tempos=[]
    for i in range(129):
        q=qs[i%len(qs)]
        t=perf_counter()
        r=consultar(db,'v80',q)
        tempos.append(perf_counter()-t)
        checar('v80',r,q)
    db.close()
    return dict(dominio=d,tempos_s=tempos,rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def main():
    if len(sys.argv)==2:
        with TemporaryDirectory(dir=OUT.parent) as tmp:
            print(json.dumps(escala(sys.argv[1],Path(tmp)/'escala.db')))
        return
    sem={}
    rows=[]
    for d in DOMINIOS:
        with TemporaryDirectory(dir=OUT.parent) as tmp:
            sem[d]=semantica(d,Path(tmp))
        for _ in range(3):
            run=subprocess.run([sys.executable,'-B','-S',__file__,d],check=True,text=True,capture_output=True,timeout=60)
            rows.append(json.loads(run.stdout))
        for p in POLITICAS:
            confusao=Counter((q['positiva'],q[p]=='derivada') for q in sem[d])
            print(d,p,confusao)
        ms=[1000*t for r in rows if r['dominio']==d for t in r['tempos_s'][1:]]
        print(d,'p50/p95',median(ms),quantiles(ms,n=100,method='inclusive')[94])
    OUT.write_text(json.dumps(dict(semantica=sem,escala=rows),ensure_ascii=False,indent=2)+'\n')


if __name__=='__main__':
    main()
