"""Perfil pareado de sessão durável. Da raiz: python -B -S auditoria85/avaliar.py."""
import json
from pathlib import Path
import random
import resource
from statistics import median, quantiles
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter, process_time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from auditoria74.avaliar import inserir
from teia740 import RegraDeComposicao
from teia840 import RegistroAdaptativo

OUT=ROOT/'auditoria85/bruto.json'
REGRA=RegraDeComposicao('liga','pertence','alocado')
PERFIS={'intermitente':85103,'frequente':85121}
POLITICAS=('individual','lote_sql','lote_adaptativo')


def carga(perfil):
    rng=random.Random(PERFIS[perfil])
    eventos,consultas=[],[]
    for i in range(256):
        a, b = f'a{i:03}', f'b{i:03}'
        meio = i if perfil == 'intermitente' else i % 16
        x = f'x{meio:03}'
        consultas.append(('C',a,'alocado',b))
        eventos.extend([(f'R{i}',('C',a,'liga',x),1,'planta'),
                        (f'S{i}',('C',x,'pertence',b),1,'inventario')])
    eventos.extend((f'z{i}',('C',f'z{i}','controle','z'),1,'controle')
                   for i in range(4096-len(eventos)))
    rng.shuffle(eventos)
    rng.shuffle(consultas)
    return eventos,consultas


def ensaio(perfil,politica,path):
    eventos,consultas=carga(perfil)
    t, cpu=perf_counter(),process_time()
    db=RegistroAdaptativo(path)
    assert db._db.execute('PRAGMA synchronous').fetchone()==(2,)
    assert db._db.execute('PRAGMA journal_mode').fetchone()==('delete',)
    inserir(db,eventos)
    criacao=(perf_counter()-t,process_time()-cpu)
    consultar=db.consultar_lote_adaptativo if politica=='lote_adaptativo' else db.consultar_lote_sql
    escritas,leituras=[],[]
    refutadas=set()
    checagens=0
    for episodio in range(16):
        if perfil=='frequente' or episodio%4==0:
            novas=[(f'N{episodio}-{i}',k,-1,'auditoria')
                   for i,k in enumerate(consultas[16*episodio:16*(episodio+1)])]
            t,cpu=perf_counter(),process_time()
            if politica=='individual':
                resultado=tuple(db.observar(id_,k,s,fonte=f) for id_,k,s,f in novas)
            else:
                resultado=db.observar_lote(novas)
            escritas.append((perf_counter()-t,process_time()-cpu))
            assert resultado==(True,)*16
            refutadas.update(k for _,k,_,_ in novas)
        for i in range(4):
            ini=((episodio+i)*32)%256
            qs=consultas[ini:ini+32]
            t,cpu=perf_counter(),process_time()
            respostas=consultar('C',qs,(REGRA,))
            leituras.append((perf_counter()-t,process_time()-cpu))
            for k,resposta in zip(qs,respostas,strict=True):
                if k in refutadas:
                    assert resposta.estado=='refutada' and resposta.prova is None
                else:
                    i=k[1][1:]
                    assert resposta.estado=='derivada'
                    assert [(p.identificador,p.fonte) for p in resposta.prova.premissas]==[
                        (f'R{int(i)}','planta'),(f'S{int(i)}','inventario')]
                checagens+=1
    db.close()
    return dict(perfil=perfil,politica=politica,criacao_s=criacao,escrita_s=escritas,
                leitura_s=leituras,checagens=checagens,bytes=path.stat().st_size,
                rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def limitar():
    lim=256*1024*1024
    resource.setrlimit(resource.RLIMIT_AS,(lim,lim))


def main():
    if len(sys.argv)==3:
        with TemporaryDirectory(dir=OUT.parent) as tmp:
            print(json.dumps(ensaio(*sys.argv[1:],Path(tmp)/'db')))
        return
    rows=[]
    for i in range(3):
        for perfil in PERFIS:
            for p in POLITICAS[i:]+POLITICAS[:i]:
                run=subprocess.run([sys.executable,'-B','-S',__file__,perfil,p],check=True,text=True,
                                   capture_output=True,timeout=60,preexec_fn=limitar)
                row=json.loads(run.stdout)
                assert row['rss_kib']<=256*1024
                rows.append(dict(row,repeticao=i+1))
    OUT.write_text(json.dumps(dict(ensaios=rows),indent=2)+'\n')
    for perfil in PERFIS:
        for p in POLITICAS:
            g=[r for r in rows if (r['perfil'],r['politica'])==(perfil,p)]
            ms=[1000*t for r in g for t,_ in r['leitura_s'][1:]]
            total=[1000*(r['criacao_s'][0]+sum(t for t,_ in r['escrita_s']+r['leitura_s'])) for r in g]
            cpu=[1000*(r['criacao_s'][1]+sum(c for _,c in r['escrita_s']+r['leitura_s'])) for r in g]
            print(perfil,p,'sessao ms',median(total),'CPU ms',median(cpu),
                  'escrita',1000*median(sum(t for t,_ in r['escrita_s']) for r in g),
                  'p50/p95',median(ms),quantiles(ms,n=100,method='inclusive')[94],
                  'RSS',median(r['rss_kib'] for r in g),'bytes',median(r['bytes'] for r in g))


if __name__=='__main__':
    main()
