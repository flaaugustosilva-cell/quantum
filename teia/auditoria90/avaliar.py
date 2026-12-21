"""Da raiz: PYTHONPATH=. python -B -S auditoria90/avaliar.py."""
import json
from pathlib import Path
import random
from tempfile import TemporaryDirectory

from teia740 import RegraDeComposicao
from teia880 import Hipotese
from teia900 import RegistroDeliberativo

linhas=[]
for dominio,seed in [('montagem',90103),('distribuicao',90119)]:
    rng=random.Random(seed)
    alvos=list(range(4))*6
    rng.shuffle(alvos)
    for i,alvo in enumerate(alvos):
        c=f'{dominio}{i}'
        k=(c,'a','T','b')
        sondas=tuple(((c,f'p{j}','sonda','v'),j+1) for j in range(2))
        atribuicoes=(('origem-A','A'),('origem-B','B'))
        alternativas=[]
        evidencias=[]
        for j in range(4):
            regra=RegraDeComposicao(f'R{j}',f'S{j}','T')
            previsoes=tuple((s,1 if j&(1<<l) else -1) for l,(s,_) in enumerate(sondas))
            alternativas.append((Hipotese(str(j),previsoes),regra))
            evidencias.extend([(f'{j}a',(c,'a',f'R{j}',f'x{j}'),1,'mapa'),
                               (f'{j}b',(c,f'x{j}',f'S{j}','b'),1,'mapa')])
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/'db'
            db=RegistroDeliberativo(p)
            db.observar_lote(evidencias)
            usadas=[]
            for passo in range(2):
                r=db.decidir(k,alternativas,atribuicoes,sondas)
                assert r.estado=='ambigua' and r.prova is None
                s=r.sonda.chave
                j=next(j for j,(ch,_) in enumerate(sondas) if ch==s)
                assert j not in usadas
                usadas.append(j)
                db.observar_lote([(f'{j}{f}',s,1 if alvo&(1<<j) else -1,f'origem-{f}')
                                   for f in 'AB'])
            r=db.decidir(k,alternativas,atribuicoes,sondas)
            assert r.estado=='derivada'
            assert tuple(p.identificador for p in r.prova.premissas)==(f'{alvo}a',f'{alvo}b')
            base=db.consultar_derivacao(k,tuple(regra for _,regra in alternativas))
            db.revisar('off','0A',ativa=False,autor='A',motivo='controle')
            db.close()
            db=RegistroDeliberativo(p)
            assert db.decidir(k,alternativas,atribuicoes,sondas).estado=='ambigua'
            db.revisar('on','0A',ativa=True,autor='A',motivo='controle')
            assert db.decidir(k,alternativas,atribuicoes,sondas)==r
            assert db.consultar(k).estado=='desconhecida'
            db.observar('D',k,-1,fonte='direta')
            assert db.decidir(k,alternativas,atribuicoes,sondas).estado=='refutada'
            db.close()
        linhas.append(dict(dominio=dominio,caso=i,alvo=alvo,sondas=usadas,
                           base_correta=base.prova.regra==r.prova.regra,
                           prova=[p.identificador for p in r.prova.premissas]))
Path('auditoria90/bruto.json').write_text(json.dumps(linhas,indent=2)+'\n')
print('provas',len(linhas),'base correta',sum(r['base_correta'] for r in linhas))
