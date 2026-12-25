"""Da raiz: PYTHONPATH=. python -B -S auditoria98/avaliar.py."""
import json
from pathlib import Path
import resource
from statistics import median,quantiles
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

from teia740 import RegraDeComposicao
from teia840 import RegistroAdaptativo

R=RegraDeComposicao('R','S','T')


def executar(perfil,politica,p):
    total,n=(32768,512) if perfil=='estavel' else (65537,256)
    t=perf_counter()
    db=RegistroAdaptativo(p)
    ev=[(f'{l}{j}',('C',f'a{j}',l,f'x{j}') if l=='R' else ('C',f'x{j}',l,f'b{j}'),1,'F')
        for j in range(32) for l in 'RS']
    ev.extend((f'Z{i}',('C',f'z{i}','ruido','b'),1,'G') for i in range(total-len(ev)))
    for i in range(0,len(ev),128):
        db.observar_lote(ev[i:i+128])
    criacao=perf_counter()-t
    if perfil=='deriva':
        try:
            db.fotografar_contexto('C')
        except ValueError as e:
            assert e.args==('Limite de chaves da fotografia',)
        else:
            raise AssertionError('Limite de fotografia ignorado')
    k=[('C',f'a{j}','T',f'b{j}') for j in range(32)]
    ler=db.consultar_lote_sql if politica=='sql' else db.consultar_lote_adaptativo
    ativa=True
    tempos=[]
    fallback=0
    for i in range(n):
        if perfil=='deriva' and i and i%32==0:
            ativa=not ativa
            db.revisar(f'V{i}','S0',ativa=ativa,autor='A',motivo='controle')
        t=perf_counter()
        resp=ler('C',k,(R,))
        tempos.append(perf_counter()-t)
        for j,r in enumerate(resp):
            if j==0 and not ativa:
                assert r.estado=='desconhecida'
            else:
                assert r.estado=='derivada'
                assert [w.identificador for w in r.prova.premissas]==[f'R{j}',f'S{j}']
        fallback+=politica=='adaptativo' and db._demanda.get('C',0) is None
    assert perfil!='deriva' or politica!='adaptativo' or fallback>0
    db.close()
    return dict(perfil=perfil,politica=politica,tempos_s=tempos,criacao_s=criacao,fallback=fallback,
                rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,bytes=p.stat().st_size)


if len(sys.argv)==3:
    with TemporaryDirectory() as tmp:
        print(json.dumps(executar(*sys.argv[1:],Path(tmp)/'db')))
else:
    rows=[]
    for i in range(3):
        for f in ('estavel','deriva'):
            for p in ('sql','adaptativo')[::1 if i%2==0 else -1]:
                r=subprocess.run([sys.executable,'-B','-S',__file__,f,p],check=True,capture_output=True,
                                 text=True,timeout=120)
                linha=json.loads(r.stdout)
                assert linha['rss_kib']<=256*1024
                rows.append(linha)
    Path('auditoria98/bruto.json').write_text(json.dumps(rows,indent=2)+'\n')
    for f in ('estavel','deriva'):
        for p in ('sql','adaptativo'):
            g=[r for r in rows if (r['perfil'],r['politica'])==(f,p)]
            halves=[[1000*t for r in g for t in r['tempos_s'][inicio:fim]] for inicio,fim in
                    [(0,len(g[0]['tempos_s'])//2),(len(g[0]['tempos_s'])//2,None)]]
            print(f,p,[(median(a),quantiles(a,n=100,method='inclusive')[94]) for a in halves],
                  'RSS',max(r['rss_kib'] for r in g),'fallback',sum(r['fallback'] for r in g))
