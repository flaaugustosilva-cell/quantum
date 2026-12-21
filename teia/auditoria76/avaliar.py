"""Executar da raiz: python -B -S auditoria76/avaliar.py."""
import json
from pathlib import Path
import random
import resource
from statistics import median, quantiles
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from auditoria74.avaliar import inserir
from teia740 import RegraDeComposicao
from teia750 import ModeloDeExcecao
from teia760 import RegistroComAlternativas

OUT = ROOT / 'auditoria76/bruto.json'
REGRA = RegraDeComposicao('R', 'S', 'T')
MODELO = ModeloDeExcecao(REGRA,'tipo','marcado',())


def caminho(chave, x, estado):
    c,a,_,b = chave
    id_ = f'{c}/{a}/{x}'
    linhas = [(id_+'r',(c,a,'R',x),1,'mapa'), (id_+'s',(c,x,'S',b),1,'inventario')]
    if estado in ('bloqueio','conflito'):
        linhas.append((id_+'m',(c,x,'tipo','marcado'),1,'fonte'))
    if estado == 'conflito':
        linhas.append((id_+'n',(c,x,'tipo','marcado'),-1,'outra'))
    return linhas


def oracle(eventos, chave, alternativas=True):
    c,a,_,b = chave
    mapa = {}
    for id_, k, sinal, fonte in eventos:
        if k[0] == c:
            mapa.setdefault(k,[]).append((sinal,id_,fonte))
    rel = {s for s,_,_ in mapa.get(chave,())}
    if rel:
        return ('contraditória' if len(rel)>1 else 'sustentada' if 1 in rel else 'refutada'), (), None
    prefixo = sorted(k for k,v in mapa.items() if k[:3]==(c,a,'R') and {s for s,_,_ in v}=={1})
    bloqueada = None
    for k1 in prefixo[:256]:
        x=k1[-1]
        k2=(c,x,'S',b)
        if {s for s,_,_ in mapa.get(k2,())}!={1}:
            continue
        prova=tuple((k,*min((i,f) for s,i,f in mapa[k] if s==1)) for k in (k1,k2))
        km=(c,x,'tipo','marcado')
        marcas=mapa.get(km,())
        positivas=[(i,f) for s,i,f in marcas if s==1]
        if not positivas:
            return 'derivada',prova,None
        if bloqueada is None:
            estado='marcador_contraditorio' if any(s==-1 for s,_,_ in marcas) else 'abstencao_excecao'
            bloqueada=estado,prova,(km,*min(positivas))
        if not alternativas:
            return bloqueada
    return ('limite',(),None) if len(prefixo)>256 else bloqueada or ('desconhecida',(),None)


def confrontar(x, esperado):
    prova=tuple((p.chave,p.identificador,p.fonte) for p in x.prova.premissas) if x.prova else ()
    m=x.marcador
    assert (x.estado,prova,(m.chave,m.identificador,m.fonte) if m else None)==esperado


def semantica(dominio,seed,caminho_db):
    rng=random.Random(seed)
    db=RegistroComAlternativas(caminho_db)
    eventos, casos=[],[]
    for tipo,n in [('alterna',24),('bloqueadas',16),('vizinho',8),('primeira',8),('direta',8)]:
        for i in range(n):
            c=f'{dominio}-{i%4}'
            a=f'{tipo}-{i}'
            chave=c,a,'T','B'
            eventos+=caminho(chave,a+'-0','limpo' if tipo=='primeira' else 'bloqueio')
            k2=('alheio',*chave[1:]) if tipo=='vizinho' else chave
            eventos+=caminho(k2,a+'-1','bloqueio' if tipo=='bloqueadas' else 'limpo')
            if tipo=='direta':
                eventos.append((a+'-direta',chave,-1,'contraprova'))
            casos.append((tipo,chave))
    rng.shuffle(eventos)
    rng.shuffle(casos)
    inserir(db,eventos)
    resultados=[]
    for tipo,chave in casos:
        saida=db.consultar_alternativas(chave,MODELO)
        antes=db.consultar_com_excecao(chave,MODELO)
        confrontar(saida,oracle(eventos,chave))
        confrontar(antes,oracle(eventos,chave,False))
        resultados.append(dict(tipo=tipo,chave=chave,v75=antes.estado,v76=saida.estado,
                               premissas=[p.identificador for p in saida.prova.premissas] if saida.prova else []))
    chave=next(k for t,k in casos if t=='alterna')
    prova=db.consultar_alternativas(chave,MODELO).prova
    alvo=prova.premissas[1].identificador
    db.revisar('off',alvo,ativa=False,autor='A',motivo='controle')
    retirada=db.consultar_alternativas(chave,MODELO)
    confrontar(retirada,oracle([e for e in eventos if e[0]!=alvo],chave))
    db.revisar('on',alvo,ativa=True,autor='A',motivo='controle')
    assert db.consultar_alternativas(chave,MODELO).prova==prova
    db.close()
    return dict(dominio=dominio,resultados=resultados,revisao=[retirada.estado,'derivada'])


def fronteira():
    resultados={}
    for indice in (255,256):
        db=RegistroComAlternativas()
        chave='limite','A','T','B'
        eventos=[e for i in range(257) for e in caminho(chave,f'{i:03}','limpo' if i==indice else 'bloqueio')]
        inserir(db,eventos)
        saida=db.consultar_alternativas(chave,MODELO)
        confrontar(saida,oracle(eventos,chave))
        resultados[str(indice+1)]=saida.estado
        db.close()
    db=RegistroComAlternativas()
    chave='conflito','A','T','B'
    eventos=caminho(chave,'0','conflito')
    inserir(db,eventos)
    saida=db.consultar_alternativas(chave,MODELO)
    confrontar(saida,oracle(eventos,chave))
    resultados['conflito']=saida.estado
    db.close()
    return resultados


def escala(politica,db_path):
    chave='escala','A','T','B'
    ev=[e for i in range(192) for e in caminho(chave,f'{i:03}','bloqueio' if i<191 else 'limpo')]
    ev.extend((f'ruido{i}',('escala',f'z{i}','tag','ruido'),1,'fonte') for i in range(8192-len(ev)))
    t=perf_counter()
    db=RegistroComAlternativas(db_path)
    inserir(db,ev)
    criacao=perf_counter()-t
    consultar=db.consultar_alternativas if politica=='v76' else db.consultar_com_excecao
    esperado=oracle(ev,chave,politica=='v76')
    tempos=[]
    for _ in range(129):
        t=perf_counter()
        resultado=consultar(chave,MODELO)
        tempos.append(perf_counter()-t)
        confrontar(resultado,esperado)
    db.close()
    return dict(politica=politica,tempos_s=tempos,criacao_s=criacao,disco=db_path.stat().st_size,
                rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def limitar():
    limite=256*1024*1024
    resource.setrlimit(resource.RLIMIT_AS,(limite,limite))


def main():
    if len(sys.argv)==2:
        with TemporaryDirectory(dir=OUT.parent) as tmp:
            print(json.dumps(escala(sys.argv[1],Path(tmp)/'db')))
        return
    with TemporaryDirectory(dir=OUT.parent) as tmp:
        sem=[semantica(d,s,Path(tmp)/f'{d}.db') for d,s in [('assemblagens',76103),('depositos',76129)]]
    escala_rows=[]
    for i in range(3):
        for p in ('v75','v76')[::1 if i%2==0 else -1]:
            cmd=[sys.executable,'-B','-S',__file__,p]
            r=subprocess.run(cmd,check=True,timeout=60,capture_output=True,text=True,preexec_fn=limitar)
            row=json.loads(r.stdout)
            assert row['rss_kib']<=256*1024
            escala_rows.append(dict(row,repeticao=i+1))
    OUT.write_text(json.dumps(dict(semantica=sem,fronteira=fronteira(),escala=escala_rows),
                              ensure_ascii=False,indent=2)+'\n')
    for p in ('v75','v76'):
        rows=[x for x in escala_rows if x['politica']==p]
        latencias=[t*1000 for row in rows for t in row['tempos_s'][1:]]
        print(p, 'p50',median(latencias),'p95',quantiles(latencias,n=100,method='inclusive')[94],
              'frio',1000*median(x['tempos_s'][0] for x in rows),
              'criação',1000*median(x['criacao_s'] for x in rows),
              'RSS',median(x['rss_kib'] for x in rows),'bytes',median(x['disco'] for x in rows))


if __name__=='__main__':
    main()
