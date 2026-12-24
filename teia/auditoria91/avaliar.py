"""Da raiz: PYTHONPATH=. python -B -S auditoria91/avaliar.py."""
import json
from pathlib import Path
import random

from teia740 import RegraDeComposicao
from teia900 import RegistroDeliberativo

regra=RegraDeComposicao('R','S','T')
linhas=[]
for tipo,seed in [('diamante',91103),('bipartido',91119)]:
    rng=random.Random(seed)
    db=RegistroDeliberativo()
    for i in range(120):
        c=f'{tipo}{i}'
        nomes=[f'{c}/v{j:02}' for j in range(12)]
        perm=rng.sample(nomes,len(nomes))
        sinais={}
        for x in range(1,11):
            if tipo=='diamante':
                duplas=[(0,'R',x),(x,'S',11),(min(x,2),'R',11)]
            else:
                duplas=[(0,'R',x),(x,'S',11),(11,'R',x),(x,'S',0)]
            for a,r,b in duplas:
                if rng.random() < (.32 if i%2 else .67):
                    sinais.setdefault((a,r,b),set()).add(1)
                if rng.random()<.22:
                    sinais.setdefault((a,r,b),set()).add(-1)
        positivos=[[[int(sinais.get((a,r,b))=={1}) for b in range(12)] for a in range(12)]
                   for r in ('R','S')]
        intermediarios=[j for j in range(12) if positivos[0][0][j]*positivos[1][j][11]]
        ev=[]
        for contexto,vertices in ((c,nomes),(c+'p',perm)):
            for (a,r,b),ss in sinais.items():
                for sinal in sorted(ss):
                    id_=f'{contexto}-{a}-{r}-{b}-{sinal}'
                    ev.append((id_,(contexto,vertices[a],r,vertices[b]),sinal,'oraculo'))
        rng.shuffle(ev)
        db.observar_lote(ev)
        resultados=[]
        for contexto,vertices in ((c,nomes),(c+'p',perm)):
            k=(contexto,vertices[0],'T',vertices[11])
            r=db.consultar_derivacao_indexada(k,(regra,))
            f=db.fotografar_contexto(contexto).consultar_lote([k],[regra])[0]
            assert f==r
            assert (r.estado=='derivada')==bool(intermediarios)
            assert db.consultar(k).estado=='desconhecida'
            if r.prova:
                x=min(intermediarios,key=vertices.__getitem__)
                assert r.prova.premissas[0].identificador==f'{contexto}-0-R-{x}-1'
                assert r.prova.premissas[1].identificador==f'{contexto}-{x}-S-11-1'
                assert all(p.fonte=='oraculo' and p.chave[0]==contexto for p in r.prova.premissas)
            resultados.append(r.estado)
        assert resultados[0]==resultados[1]
        linhas.append(dict(tipo=tipo,caso=i,estado=resultados[0],caminhos=len(intermediarios)))
    db.close()
Path('auditoria91/bruto.json').write_text(json.dumps(linhas,indent=2)+'\n')
print('instâncias',len(linhas),'positivas',sum(r['estado']=='derivada' for r in linhas))
