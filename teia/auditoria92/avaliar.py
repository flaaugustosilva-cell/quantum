"""Da raiz: PYTHONPATH=. python -B -S auditoria92/avaliar.py."""
import json
from pathlib import Path
import random

from teia740 import RegraDeComposicao
from teia820 import RegistroComFotografia
from teia920 import consultar_caminho

linhas=[]
for perfil,seed in [('cadeia',92103),('ciclo',92119)]:
    rng=random.Random(seed)
    db=RegistroComFotografia()
    for i in range(64):
        c=f'{perfil}-{i}'
        comprimento=rng.randint(3,8)
        seq=tuple(f'r{j}' for j in range(comprimento))
        alvo='v0','v1' if perfil=='ciclo' else f'v{comprimento}'
        passos=['v0']
        for j in range(1,comprimento+1):
            passos.append(alvo[1] if j==comprimento else f'v{j%3}' if perfil=='ciclo' else f'v{j}')
        matriz={}
        for j,r in enumerate(seq):
            matriz[j]={(passos[j],passos[j+1]):{1}}
            for _ in range(4):
                a,b=(f'v{rng.randrange(5)}' for _ in range(2))
                matriz[j].setdefault((a,b),set()).add(rng.choice((-1,1)))
            if i%4==0:
                matriz[j][passos[j],passos[j+1]].add(-1)
        eventos=[(f'{c}/{j}/{a}/{b}/{s}',(c,a,seq[j],b),s,'F')
                 for j,m in matriz.items() for (a,b),ss in m.items() for s in ss]
        db.observar_lote(eventos)
        foto=db.fotografar_contexto(c)
        k=(c,alvo[0],'T',alvo[1])
        caminhos={(alvo[0],)}
        for j in range(comprimento):
            caminhos={(*traj,b) for traj in caminhos for (a,b),ss in matriz[j].items()
                      if a==traj[-1] and ss=={1}}
        caminhos=sorted(traj for traj in caminhos if traj[-1]==alvo[1])
        base=consultar_caminho(foto,k,seq)
        dois=foto.consultar_lote((k,), (RegraDeComposicao(seq[0],seq[1],'T'),))[0]
        assert (base.estado=='derivada')==bool(caminhos)
        if caminhos:
            traj=caminhos[0]
            assert [p.identificador for p in base.premissas]==[
                f'{c}/{j}/{traj[j]}/{traj[j+1]}/1' for j in range(comprimento)]
        for limite in (1,8,4096):
            r=consultar_caminho(foto,k,seq,orcamento=limite)
            assert r.expansoes<=limite
            if r.estado=='derivada':
                assert r.premissas==base.premissas
            if r.estado=='desconhecida':
                assert not caminhos
            linhas.append(dict(perfil=perfil,caso=i,orcamento=limite,passos=comprimento,
                               estado=r.estado,expansoes=r.expansoes,base_dois=dois.estado))
    db.close()
for pos in (255,256):
    db=RegistroComFotografia()
    ev=[(f'e{i}',('C','a','R',f'x{i:03}'),1,'F') for i in range(257)]
    for inicio in range(0,len(ev),128):
        db.observar_lote(ev[inicio:inicio+128])
    db.observar('fim',('C',f'x{pos:03}','S','b'),1,fonte='F')
    k=('C','a','T','b')
    foto=db.fotografar_contexto('C')
    esperado='derivada' if pos==255 else 'limite'
    assert consultar_caminho(foto,k,('R','S')).estado==esperado
    if pos==255:
        db.revisar('off','fim',ativa=False,autor='A',motivo='M')
        assert consultar_caminho(db.fotografar_contexto('C'),k,('R','S')).estado=='limite'
        assert consultar_caminho(foto,k,('R','S')).estado=='derivada'
    db.close()
Path('auditoria92/bruto.json').write_text(json.dumps(linhas,indent=2)+'\n')
print('consultas',len(linhas),'deriváveis amplo',sum(r['estado']=='derivada' and r['orcamento']==4096 for r in linhas))
