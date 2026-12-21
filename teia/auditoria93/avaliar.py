"""Da raiz: PYTHONPATH=. python -B -S auditoria93/avaliar.py."""
from collections import Counter
import json
from pathlib import Path
import random

from teia740 import RegraDeComposicao
from teia750 import ModeloDeExcecao
from teia900 import RegistroDeliberativo

modelo=ModeloDeExcecao(RegraDeComposicao('R','S','T'),'tipo','excecao',())
linhas=[]
for dominio,seed in [('rotas',93103),('reservas',93119)]:
    rng=random.Random(seed)
    db=RegistroDeliberativo()
    for regime in ('observado','ausente','deriva','vies'):
        ys=[True,False]*16
        rng.shuffle(ys)
        for i,verdade in enumerate(ys):
            c=f'{dominio}/{regime}/{i}'
            k=(c,'a','T','b')
            kv=(c,'a','voto','b')
            marca=(c,'x','tipo','excecao')
            sinal=0 if regime=='ausente' else (1 if verdade else -1) if regime=='deriva' else (-1 if verdade else 1)
            ev=[(c+'R',(c,'a','R','x'),1,'mapa'),(c+'S',(c,'x','S','b'),1,'mapa')]
            if sinal:
                ev.append((c+'M',marca,sinal,'fonte'))
            s=1 if verdade else -1
            votos=[('G',s),('H',s),('X',-s),('Y',-s)]
            mapa={'G':'G','H':'H','X':'espelho','Y':'espelho'}
            if regime=='vies':
                votos.append(('Z',-s))
                mapa.update(X='X',Y='Y',Z='Z')
            ev.extend((c+f'/{f}',kv,v,f) for f,v in votos)
            db.observar_lote(ev)
            a=db.consultar_alternativas(k,modelo)
            b=db.consultar_conservador(k,modelo)
            u=db.consultar_unidades(kv,mapa.items())
            assert a.estado==('abstencao_excecao' if sinal>0 else 'derivada')
            assert b.estado=={1:'abstencao_excecao',0:'abstencao_marcador_ausente',-1:'derivada'}[sinal]
            assert db.consultar(k).estado=='desconhecida'
            decisao=(s if regime!='vies' else -s)
            assert u.estado==('sustentada' if decisao>0 else 'refutada')
            linhas.append(dict(dominio=dominio,regime=regime,verdade=verdade,
                               v76=a.estado,v77=b.estado,v87=u.estado,v87_correta=decisao==s))
    db.close()
Path('auditoria93/bruto.json').write_text(json.dumps(linhas,ensure_ascii=False,indent=2)+'\n')
for regime in ('observado','ausente','deriva','vies'):
    g=[r for r in linhas if r['regime']==regime]
    print(regime, *(Counter((r['verdade'],r[p]=='derivada') for r in g) for p in ('v76','v77')),
          'acertos de unidades',sum(r['v87_correta'] for r in g))
