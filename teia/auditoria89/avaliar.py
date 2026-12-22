"""Da raiz: PYTHONPATH=. python -B -S auditoria89/avaliar.py."""
import json
from pathlib import Path
from statistics import median

from teia880 import Hipotese
from teia890 import selecionar_sonda

linhas=[]
for perfil, n in [('oito',8),('quinze',15)]:
    ruins=[(perfil,f'a{i:02}','sonda','v') for i in range(n)]
    bits=[(perfil,f'z{i}','sonda','v') for i in range(4)]
    custos={**dict.fromkeys(ruins,3),**dict.fromkeys(bits,1)}
    verdade=lambda i,k: (1 if i==ruins.index(k) else -1) if k in ruins else (1 if i & (1<<bits.index(k)) else -1)
    hipoteses=[]
    for i in range(16):
        previsoes=[(k,verdade(i,k)) for j,k in enumerate(ruins) if i in (j,(j+1)%16)]
        previsoes.extend((k,verdade(i,k)) for k in bits)
        hipoteses.append(Hipotese(str(i),tuple(previsoes)))
    for alvo in range(16):
        for modo in ('lexical','seletor'):
            vivas=hipoteses[:]
            disponiveis=list(custos)
            sequencia=[]
            while len(vivas)>1:
                red={}
                for k in disponiveis:
                    perdas=(sum(dict(h.previsoes).get(k)==-s for h in vivas) for s in (1,-1))
                    red[k]=min(perdas)
                uteis=[k for k in disponiveis if red[k]>0]
                assert uteis
                if modo=='lexical':
                    k=min(uteis)
                else:
                    proposta=selecionar_sonda(vivas,[(k,custos[k]) for k in disponiveis])
                    k=proposta.chave
                    assert proposta.eliminacao_garantida==red[k]
                    for outra in uteis:
                        assert (red[k]*custos[outra],red[k],-custos[k]) >= (
                            red[outra]*custos[k],red[outra],-custos[outra])
                vivas=[h for h in vivas if dict(h.previsoes).get(k) in (None,verdade(alvo,k))]
                disponiveis.remove(k)
                sequencia.append(k)
                assert len(sequencia)<=32
            assert vivas[0].nome==str(alvo)
            linhas.append(dict(perfil=perfil,modo=modo,alvo=alvo,custo=sum(custos[k] for k in sequencia),
                               sequencia=sequencia))
    c=[median(r['custo'] for r in linhas if (r['perfil'],r['modo'])==(perfil,m)) for m in ('lexical','seletor')]
    assert c[1]<=.7*c[0]
    print(perfil,c)
Path('auditoria89/bruto.json').write_text(json.dumps(linhas,indent=2)+'\n')
