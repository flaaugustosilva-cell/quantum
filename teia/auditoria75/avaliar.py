"""Da raiz: python -B -S auditoria75/avaliar.py."""
import json
from pathlib import Path
import platform
import random
import resource
import sqlite3
from statistics import median, quantiles
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter, process_time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from auditoria74.avaliar import inserir, oraculo
from teia740 import RegraDeComposicao, RegistroComDerivacao
from teia750 import RegistroComExcecao

OUT = ROOT / 'auditoria75/bruto.json'
DOMINIOS = {
    'circuitos': (75101, ('componente_de', 'instalado_em', 'opera_em'), 'modo', 'reserva'),
    'exposicoes': (75121, ('integrante_de', 'ocupa_sala', 'exposto_em'), 'regime', 'emprestimo_temporario'),
}
TESTE = {'positivo': 24, 'excecao': 16, 'oculta': 4, 'outro_contexto': 8, 'negado': 4}


def corpus(dominio):
    seed, r, atributo, excecao = DOMINIOS[dominio]
    regra = RegraDeComposicao(*r)
    rng = random.Random(seed)
    eventos, treino, teste = [], [], []
    for fase, tamanhos in [('treino', {'positivo': 12, 'excecao': 8}), ('teste', TESTE)]:
        for tipo, n in tamanhos.items():
            for i in range(n):
                prefixo = f'{dominio}:{fase}:{tipo}:{i:02d}'
                contexto = f'{dominio}:{fase}:c{i%3}'
                a, x, b = (f'{prefixo}:{componente}' for componente in 'axb')
                chave = (contexto, a, regra.conclusao, b)
                positiva = tipo in ('positivo', 'outro_contexto', 'negado')
                eventos.extend([
                    (prefixo+':r', (contexto, a, regra.primeira, x), 1, 'mapa'),
                    (prefixo+':s', (contexto, x, regra.segunda, b), 1, 'inventario'),
                    (prefixo+':u', (contexto, x, atributo, f'comum-{i%2}'), 1, 'catalogo'),
                ])
                if tipo in ('excecao','outro_contexto','negado'):
                    c = 'alheio' if tipo == 'outro_contexto' else contexto
                    s = -1 if tipo == 'negado' else 1
                    eventos.append((prefixo+':m', (c, x, atributo, excecao), s, 'termo'))
                if tipo == 'excecao' and i < 4:
                    eventos.append((prefixo+':i', (contexto, x, atributo, 'incidental'), 1, 'catalogo'))
                if fase == 'treino':
                    treino.append((chave, positiva))
                else:
                    teste.append((chave, positiva, tipo))
    rng.shuffle(eventos)
    rng.shuffle(treino)
    rng.shuffle(teste)
    return regra, atributo, excecao, eventos, treino, teste


def ativos(eventos, chave):
    return tuple(sorted((s, id_, fonte) for id_, k, s, fonte in eventos if k == chave))


def oraculo_ajuste(eventos, treino, regra, atributo):
    # Catálogo independente de conjuntos de marcadores e de exemplos que os sustentam.
    catalogo = {}
    positivas = set()
    for chave, positiva in treino:
        estado, prova = oraculo(eventos, chave, regra)
        assert estado == 'derivada'
        x = prova[0][0][3]
        catalogo[chave] = (x, positiva, {
            k[3] for _, k, s, _ in eventos if k[:3] == (chave[0], x, atributo)
            and s == 1 and all(v > 0 for v, _, _ in ativos(eventos, k))})
        if positiva:
            positivas.add((chave[0], x))
    if len({c for c, _ in positivas}) < 2 or len({x for _, x in positivas}) < 3:
        return None, ()
    atributos = set().union(*(v for _, _, v in catalogo.values()))
    candidatos = []
    for attr in atributos:
        if any(p and attr in v for _, p, v in catalogo.values()):
            continue
        suporte = tuple(sorted(k for k, (_, p, v) in catalogo.items() if not p and attr in v))
        quantidade = len({catalogo[k][0] for k in suporte})
        if quantidade >= 3 and len({k[0] for k in suporte}) >= 2:
            candidatos.append((-quantidade, attr, suporte))
    if candidatos:
        _, attr, suporte = min(candidatos)
        return attr, suporte
    return None, ()


def oraculo_leitura(eventos, chave, regra, atributo, valor):
    estado, prova = oraculo(eventos, chave, regra)
    if prova and valor is not None:
        marcador = (chave[0], prova[0][0][3], atributo, valor)
        sinais = ativos(eventos, marcador)
        positivos = [(id_, f) for s, id_, f in sinais if s > 0]
        if positivos:
            id_, fonte = min(positivos)
            estado = 'marcador_contraditorio' if any(s < 0 for s, _, _ in sinais) else 'abstencao_excecao'
            return estado, prova, (marcador, id_, fonte)
    return estado, prova, None


def confrontar(leitura, esperado):
    prova = tuple((p.chave,p.identificador,p.fonte) for p in leitura.prova.premissas) if leitura.prova else ()
    m = leitura.marcador
    marcador = (m.chave,m.identificador,m.fonte) if m else None
    assert (leitura.estado, prova, marcador) == esperado


def semantica(dominio, caminho):
    regra, atributo, valor_real, eventos, treino, teste = corpus(dominio)
    db = RegistroComExcecao(caminho)
    inserir(db,eventos)
    inicial = perf_counter()
    modelo = db.ajustar_excecao(regra, atributo, treino)
    treino_s = perf_counter()-inicial
    assert (modelo.valor, modelo.suporte) == oraculo_ajuste(eventos, treino, regra, atributo)
    assert modelo.valor == valor_real
    assert {k[0] for k,_ in treino}.isdisjoint({k[0] for k,_,_ in teste})
    resultados = []
    for chave, positiva, tipo in teste:
        atual = db.consultar_com_excecao(chave, modelo)
        confrontar(atual, oraculo_leitura(eventos,chave,regra,atributo,modelo.valor))
        manual = oraculo_leitura(eventos,chave,regra,atributo,valor_real)
        resultados.append(dict(chave=chave, tipo=tipo, positiva=positiva,
                                ajustada=atual.estado, v74=db.consultar_derivacao(chave,(regra,)).estado,
                                manual=manual[0], universal='abstencao',
                                marcador=atual.marcador.identificador if atual.marcador else None))
    chave, _, _ = next(row for row in teste if row[2] == 'excecao')
    leitura = db.consultar_com_excecao(chave,modelo)
    m = leitura.marcador
    db.observar('conflito',m.chave,-1,fonte='contraprova')
    conflito = db.consultar_com_excecao(chave,modelo)
    confrontar(conflito,oraculo_leitura(eventos+[('conflito',m.chave,-1,'contraprova')],
                                      chave,regra,atributo,modelo.valor))
    db.revisar('off',m.identificador,ativa=False,autor='A',motivo='controle')
    db.close()
    db = RegistroComExcecao(caminho)
    sem_positiva = db.consultar_com_excecao(chave,modelo)
    assert sem_positiva.estado == 'derivada'
    db.revisar('on',m.identificador,ativa=True,autor='A',motivo='contraprova')
    db.revisar('off-c','conflito',ativa=False,autor='A',motivo='contraprova')
    restaura = db.consultar_com_excecao(chave,modelo)
    assert restaura == leitura
    db.close()
    return dict(dominio=dominio, treino_s=treino_s, valor=modelo.valor, suporte=modelo.suporte,
                resultados=resultados, revisao=[leitura.estado,conflito.estado,sem_positiva.estado,restaura.estado])


def escala(dominio, politica, caminho):
    regra, atributo, _, eventos, treino, teste = corpus(dominio)
    classe = RegistroComExcecao if politica == 'v75' else RegistroComDerivacao
    eventos.extend((f'ruido-{i}', ('ruido',f'a{i}','atributo','irrelevante'), 1, 'controle')
                   for i in range(8192-len(eventos)))
    inicial = perf_counter()
    db = classe(caminho)
    inserir(db, eventos)
    criacao = perf_counter()-inicial
    modelo = None
    ajuste = None
    if politica == 'v75':
        inicial = perf_counter()
        modelo = db.ajustar_excecao(regra,atributo,treino)
        ajuste = perf_counter()-inicial
    medidas = []
    for i in range(129):
        chave, _, _ = teste[i%len(teste)]
        t, cpu = perf_counter(), process_time()
        if modelo is not None:
            resultado = db.consultar_com_excecao(chave,modelo)
        else:
            resultado = db.consultar_derivacao(chave,(regra,))
        medidas.append((perf_counter()-t,process_time()-cpu))
        if modelo is not None:
            confrontar(resultado,oraculo_leitura(eventos,chave,regra,atributo,modelo.valor))
        else:
            assert resultado.estado == oraculo(eventos,chave,regra)[0]
    db.close()
    return dict(dominio=dominio,politica=politica,observacoes=len(eventos),criacao_s=criacao,
                ajuste_s=ajuste,medidas_s=medidas,disco_bytes=caminho.stat().st_size,
                rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def limitar():
    limite=256*1024*1024
    resource.setrlimit(resource.RLIMIT_AS,(limite,limite))


def metricas(rows, politica):
    tp=fp=fn=tn=0
    for r in rows:
        aceita=r[politica]=='derivada'
        tp += aceita and r['positiva']
        fp += aceita and not r['positiva']
        fn += not aceita and r['positiva']
        tn += not aceita and not r['positiva']
    return tp,fp,fn,tn,(tp+fp)/len(rows),fp/(tp+fp) if tp+fp else None,2*tp/(2*tp+fp+fn)


def resumir(dados):
    print('| Domínio | Política | TP | FP | FN | TN | Cobertura | Risco entre aceitas | F1 |')
    print('|---|---|---:|---:|---:|---:|---:|---:|---:|')
    for d in dados['semantica']:
        for p in ('v74','ajustada','manual','universal'):
            tp,fp,fn,tn,c,risco,f1=metricas(d['resultados'],p)
            risco_str=f'{risco:.3f}' if risco is not None else '—'
            print(f'| {d["dominio"]} | {p} | {tp} | {fp} | {fn} | {tn} | {c:.3f} | {risco_str} | {f1:.3f} |')
    print('\n| Domínio | Política | Criação ms | Ajuste ms | p50 ms | p95 ms | CPU/parede | RSS MiB | Banco B |')
    print('|---|---|---:|---:|---:|---:|---:|---:|---:|')
    for d in DOMINIOS:
        for p in ('v74','v75'):
            grupo=[r for r in dados['escala'] if (r['dominio'],r['politica'])==(d,p)]
            series=[r['medidas_s'][1:] for r in grupo]
            latencias=[1000*t for s in series for t,_ in s]
            razao=[sum(c for _,c in s)/sum(t for t,_ in s) for s in series]
            ajuste='—' if p=='v74' else f'{1000*median(r["ajuste_s"] for r in grupo):.3f}'
            print(f'| {d} | {p} | {1000*median(r["criacao_s"] for r in grupo):.3f} | {ajuste} | '
                  f'{median(latencias):.3f} | {quantiles(latencias,n=100,method="inclusive")[94]:.3f} | '
                  f'{median(razao):.3f} | {median(r["rss_kib"] for r in grupo)/1024:.2f} | '
                  f'{median(r["disco_bytes"] for r in grupo):.0f} |')


def main():
    if sys.argv[1:]==['--resumir']:
        resumir(json.loads(OUT.read_text()))
        return
    if len(sys.argv)==3:
        with TemporaryDirectory(dir=OUT.parent) as tmp:
            print(json.dumps(escala(*sys.argv[1:],Path(tmp)/'db')))
        return
    with TemporaryDirectory(dir=OUT.parent) as tmp:
        sem=[semantica(d,Path(tmp)/f'{d}.db') for d in DOMINIOS]
    linhas=[]
    for i in range(3):
        for d in DOMINIOS:
            for p in ('v74','v75')[::1 if i%2==0 else -1]:
                cmd=[sys.executable,'-B','-S',__file__,d,p]
                run=subprocess.run(cmd,check=True,timeout=60,capture_output=True,text=True,preexec_fn=limitar)
                row=json.loads(run.stdout)
                assert row['rss_kib']<=256*1024
                linhas.append(dict(row,repeticao=i+1))
                print(i+1,d,p,flush=True)
    OUT.write_text(json.dumps(dict(semantica=sem,escala=linhas,python=sys.version,
                                   sqlite=sqlite3.sqlite_version,plataforma=platform.platform()),
                              ensure_ascii=False,indent=2)+'\n')


if __name__=='__main__':
    main()
