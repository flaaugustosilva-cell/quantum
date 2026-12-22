"""Da raiz: PYTHONPATH=. python -B -S auditoria88/avaliar.py."""
import json
import random
from pathlib import Path
from statistics import quantiles
from tempfile import TemporaryDirectory
from time import perf_counter

from teia880 import Hipotese, RegistroComHipoteses

MAPA = [('A','A'),('B','B'),('C','C')] + [(f'alias{i}','espelho') for i in range(6)]
linhas = []
for perfil, seed in [('rotas',88103),('catalogo',88119)]:
    rng = random.Random(seed)
    with TemporaryDirectory() as tmp:
        p = Path(tmp)/'db'
        db = RegistroComHipoteses(p)
        for i in range(24):
            contexto = f'{perfil}-{i%4}'
            previsoes = tuple(((contexto,f'a{i}-{j}','R',f'b{j}'),rng.choice((-1,1))) for j in range(8))
            h = Hipotese(f'H{i}',previsoes)
            ev = []
            for j,(k,s) in enumerate(previsoes):
                if i>=16 and j==7:
                    ev.extend([(f'{i}/{j}/X',k,s,'alias0'),(f'{i}/{j}/Y',k,-s,'alias1')])
                    continue
                sinal = -s if 8<=i<16 and j==7 else s
                ev.extend((f'{i}/{j}/{f}',k,sinal,f) for f in ('A','B'))
                if i<8:
                    ev.extend((f'{i}/{j}/z{a}',k,-s,f'alias{a}') for a in range(6))
            db.observar_lote(ev)
            t = perf_counter()
            r, = db.diagnosticar_hipoteses([h],MAPA)
            ms = 1000*(perf_counter()-t)
            esperado = 'sustentada' if i<8 else 'contradita' if i<16 else 'indeterminada'
            esperado_apoios = tuple(k for k,_ in (previsoes if i<8 else previsoes[:-1]))
            assert r.estado==esperado and r.apoios==esperado_apoios
            assert r.contradicoes == ((previsoes[-1][0],) if 8<=i<16 else ())
            assert r.indefinidas == ((previsoes[-1][0],) if i>=16 else ())
            brutos = []
            for k,s in previsoes:
                q = db.consultar(k)
                delta = (q.favoraveis-q.contrarias)*s
                brutos.append((delta>0)-(delta<0))
            bruto = 'contradita' if -1 in brutos else 'indeterminada' if 0 in brutos else 'sustentada'
            if 8<=i<16:
                db.revisar(f'off{i}',f'{i}/7/A',ativa=False,autor='A',motivo='controle')
                db.close()
                db=RegistroComHipoteses(p)
                assert db.diagnosticar_hipoteses([h],MAPA)[0].estado=='indeterminada'
                db.revisar(f'on{i}',f'{i}/7/A',ativa=True,autor='A',motivo='controle')
                assert db.diagnosticar_hipoteses([h],MAPA)[0]==r
            linhas.append(dict(perfil=perfil,estado=r.estado,bruto=bruto,ms=ms))
        db.close()
p95 = quantiles([q['ms'] for q in linhas],n=100,method='inclusive')[94]
assert p95<=5
Path('auditoria88/bruto.json').write_text(json.dumps(dict(ensaios=linhas,p95_ms=p95),indent=2)+'\n')
print('casos',len(linhas),'p95 ms',p95,'acertos por maioria bruta',sum(q['estado']==q['bruto'] for q in linhas))

from unittest.mock import patch

with TemporaryDirectory() as tmp:
    p=Path(tmp)/'wal.db'
    leitor=RegistroComHipoteses(p)
    leitor._db.execute('PRAGMA journal_mode=WAL')
    escritor=RegistroComHipoteses(p)
    k1,k2=('C','a','R','b'),('C','x','R','y')
    leitor.observar_lote([(f'{i}{f}',k,1,f) for i,k in enumerate((k1,k2)) for f in ('A','B')])
    h=Hipotese('corrida',((k1,1),(k2,1)))
    original=leitor.consultar_unidades
    def intercalar(k, atribuicoes):
        apoio=original(k,atribuicoes)
        if k==k1:
            escritor.revisar('off','1A',ativa=False,autor='C',motivo='controle')
        return apoio
    with patch.object(leitor,'consultar_unidades',side_effect=intercalar):
        assert leitor.diagnosticar_hipoteses([h],MAPA)[0].estado=='sustentada'
    assert leitor.diagnosticar_hipoteses([h],MAPA)[0].estado=='indeterminada'
    escritor.close()
    leitor.close()
