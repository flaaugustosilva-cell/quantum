"""Da raiz: python -B -S auditoria74/avaliar.py."""
from collections import Counter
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
from teia730 import RegistroEmLotes
from teia740 import RegraDeComposicao, RegistroComDerivacao

OUT = ROOT / 'auditoria74/bruto.json'
DOMINIOS = {
    'componentes': (74101, ('instalada_em', 'atribuido_a', 'localizada_em')),
    'acervo': (74117, ('incluido_em', 'custodiada_em', 'guardado_em')),
}
CASOS = {'derivavel': 24, 'direto': 8, 'vizinho': 8, 'conflito_premissa': 8,
         'ausente': 8, 'refutado': 8, 'alvo_conflitante': 8, 'fora_do_escopo': 1}


def inserir(db, eventos):
    for i in range(0, len(eventos), 128):
        assert all(db.observar_lote(eventos[i:i + 128]))


def oraculo(eventos, chave, regra, inativos=()):
    contexto, a, _, b = chave
    por_chave = {}
    for id_, k, sinal, fonte in eventos:
        if k[0] == contexto and id_ not in inativos:
            por_chave.setdefault(k, []).append((sinal, id_, fonte))

    def positivo(k):
        linhas = por_chave.get(k, ())
        return bool(linhas) and all(s > 0 for s, _, _ in linhas)

    sinais = {s for s, _, _ in por_chave.get(chave, ())}
    if sinais:
        estado = 'contraditória' if len(sinais) > 1 else 'sustentada' if 1 in sinais else 'refutada'
        return estado, ()
    candidatas = sorted(k for k in por_chave if k[:3] == (contexto, a, regra.primeira)
                        and positivo(k))
    for k in candidatas[:256]:
        outra = (contexto, k[3], regra.segunda, b)
        if positivo(outra):
            prova = []
            for premissa in (k, outra):
                _, id_, fonte = min(por_chave[premissa])
                prova.append((premissa, id_, fonte))
            return 'derivada', tuple(prova)
    return ('limite' if len(candidatas) > 256 else 'desconhecida'), ()


def confrontar(resultado, esperado, regra):
    prova = resultado.prova
    if prova:
        assert prova.regra == regra
        premissas = tuple((p.chave, p.identificador, p.fonte) for p in prova.premissas)
    else:
        premissas = ()
    assert (resultado.estado, premissas) == esperado


def ingenua(eventos, chave, regra):
    _, a, r, b = chave
    positivos = {(sa, sr, sb) for _, (_, sa, sr, sb), sinal, _ in eventos if sinal == 1}
    return (a, r, b) in positivos or any(
        sa == a and sr == regra.primeira and (x, regra.segunda, b) in positivos
        for sa, sr, x in positivos)


def retido(dominio, caminho):
    seed, relacoes = DOMINIOS[dominio]
    rng = random.Random(seed)
    regra = RegraDeComposicao(*relacoes)
    casos = []
    for tipo, quantidade in CASOS.items():
        for i in range(quantidade):
            etiqueta = f'{tipo}-{i}'
            a, x, b = (f'{prefixo}:{etiqueta}' for prefixo in ('origem', 'ponte', 'destino'))
            c = f'contexto-{rng.randrange(4)}'
            chave = c, a, regra.conclusao, b
            p1, p2 = (c, a, regra.primeira, x), (c, x, regra.segunda, b)
            linhas = []
            if tipo == 'direto':
                linhas.append((etiqueta+'-P', chave, 1, 'documento'))
            else:
                linhas.append((etiqueta+'-R', p1, 1, 'inventario'))
                if tipo != 'ausente':
                    k2 = ('outro', *p2[1:]) if tipo == 'vizinho' else p2
                    linhas.append((etiqueta+'-S', k2, 1, 'custodia'))
            if tipo == 'conflito_premissa':
                linhas.append((etiqueta+'-C', p1, -1, 'revisao'))
            if tipo in ('refutado', 'alvo_conflitante'):
                linhas.append((etiqueta+'-N', chave, -1, 'documento'))
            if tipo == 'alvo_conflitante':
                linhas.append((etiqueta+'-P', chave, 1, 'segunda-fonte'))
            casos.append((tipo, etiqueta, chave, tuple(linhas)))
    rng.shuffle(casos)
    eventos = [e for _, _, _, linhas in casos for e in linhas]
    rng.shuffle(eventos)
    db = RegistroComDerivacao(caminho)
    inserir(db, eventos)
    res = []
    antes = db._db.execute('SELECT count(*) FROM observacao69').fetchone()
    for tipo, etiqueta, chave, _ in casos:
        resultado = db.consultar_derivacao(chave, (regra,))
        confrontar(resultado, oraculo(eventos, chave, regra), regra)
        esperado = tipo in ('derivavel', 'direto')
        direto = db.consultar(chave).estado
        res.append(dict(tipo=tipo, caso=etiqueta, verdade=esperado, estado=resultado.estado,
                        direto=direto, ingenua=ingenua(eventos, chave, regra)))
    assert db._db.execute('SELECT count(*) FROM observacao69').fetchone() == antes
    revisoes = []
    for tipo, etiqueta, chave, _ in [v for v in casos if v[0] == 'derivavel'][:4]:
        alvo = etiqueta + '-S'
        db.revisar(etiqueta+'-off', alvo, ativa=False, autor='A', motivo='controle')
        retirada = db.consultar_derivacao(chave, (regra,))
        confrontar(retirada, oraculo(eventos, chave, regra, {alvo}), regra)
        assert retirada.estado == 'desconhecida'
        db.close()
        db = RegistroComDerivacao(caminho)
        assert db.consultar_derivacao(chave, (regra,)) == retirada
        db.revisar(etiqueta+'-on', alvo, ativa=True, autor='A', motivo='controle')
        recuperada = db.consultar_derivacao(chave, (regra,))
        confrontar(recuperada, oraculo(eventos, chave, regra), regra)
        assert recuperada.estado == 'derivada'
        revisoes.append(dict(caso=etiqueta, retirada=retirada.estado,
                             restaurada=recuperada.estado, testemunhas=[
                                 p.identificador for p in recuperada.prova.premissas]))
    db.close()
    legado = RegistroEmLotes(caminho)
    assert legado._db.execute('SELECT count(*) FROM observacao69').fetchone() == antes
    legado.close()
    return dict(dominio=dominio, resultados=res, revisoes=revisoes)


def escala(condicao, politica, caminho):
    regra = RegraDeComposicao('contido', 'atribuido', 'localizado')
    chave = ('escala', 'principal', 'localizado', 'objeto')
    classe = RegistroComDerivacao if politica == 'v74' else RegistroEmLotes
    total = 384 if condicao == 'limite' else 192
    eventos = [(f'P{i:03}', ('escala', 'principal', 'contido', f'i{i:03}'), 1, 'F')
               for i in range(total)]
    if condicao != 'ausente':
        i = total - 1
        eventos.append(('S', ('escala', f'i{i:03}', 'atribuido', 'objeto'), 1, 'G'))
    eventos.extend((f'X{i}', ('escala', f'ruido{i}', 'contido', 'alheio'), 1, 'H')
                   for i in range(8192-len(eventos)))
    t = perf_counter()
    db = classe(caminho)
    inserir(db, eventos)
    criacao = perf_counter() - t
    alvo = oraculo(eventos, chave, regra)
    assert alvo[0] == {'prova': 'derivada', 'ausente': 'desconhecida', 'limite': 'limite'}[condicao]
    medidas = []
    for _ in range(129):
        t, cpu = perf_counter(), process_time()
        if politica == 'v74':
            resultado = db.consultar_derivacao(chave, (regra,))
        else:
            resultado = db.consultar(chave)
        medidas.append((perf_counter()-t, process_time()-cpu))
        if politica == 'v74':
            confrontar(resultado, alvo, regra)
        else:
            assert resultado.estado == 'desconhecida'
    db.close()
    return dict(condicao=condicao, politica=politica, observacoes=len(eventos),
                fanout=total, criacao_s=criacao, medidas_s=medidas,
                disco_bytes=caminho.stat().st_size,
                rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def limitar():
    limite = 256 * 1024 * 1024
    resource.setrlimit(resource.RLIMIT_AS, (limite, limite))


def metricas(rows, politica):
    contagens = Counter()
    for row in rows:
        if row['tipo'] == 'fora_do_escopo':
            continue
        if politica == 'ingenua':
            positivo = row[politica]
        else:
            positivo = row[politica] in ('derivada', 'sustentada')
        verdade = row['verdade']
        contagens[{(True, True): 'TP', (False, True): 'FP',
                   (True, False): 'FN', (False, False): 'TN'}[verdade, positivo]] += 1
    tp, fp, fn = (contagens[k] for k in ('TP', 'FP', 'FN'))
    return dict(contagens, precisao=tp/(tp+fp), revocacao=tp/(tp+fn),
                f1=2*tp/(2*tp+fp+fn))


def resumir(dados):
    print('| Domínio | Política | TP | FP | FN | TN | Precisão | Revocação | F1 |')
    print('|---|---|---:|---:|---:|---:|---:|---:|---:|')
    for d in dados['semantica']:
        for p in ('estado', 'direto', 'ingenua'):
            m = metricas(d['resultados'], p)
            print(f'| {d["dominio"]} | {p} | {m.get("TP",0)} | {m.get("FP",0)} | '
                  f'{m.get("FN",0)} | {m.get("TN",0)} | {m["precisao"]:.3f} | '
                  f'{m["revocacao"]:.3f} | {m["f1"]:.3f} |')
    print('\n| Condição | Política | Criação ms | Frio ms | p50 ms | p95 ms | CPU/parede | RSS MiB | Banco B |')
    print('|---|---|---:|---:|---:|---:|---:|---:|---:|')
    for condicao in ('prova', 'ausente', 'limite'):
        for p in ('v73', 'v74'):
            g = [r for r in dados['escala'] if (r['condicao'],r['politica']) == (condicao,p)]
            series = [r['medidas_s'][1:] for r in g]
            tempos = [1000*t for serie in series for t, _ in serie]
            razao = [sum(c for _,c in s)/sum(t for t,_ in s) for s in series]
            print(f'| {condicao} | {p} | {1000*median(r["criacao_s"] for r in g):.3f} | '
                  f'{1000*median(r["medidas_s"][0][0] for r in g):.3f} | {median(tempos):.3f} | '
                  f'{quantiles(tempos,n=100,method="inclusive")[94]:.3f} | {median(razao):.3f} | '
                  f'{median(r["rss_kib"] for r in g)/1024:.2f} | {median(r["disco_bytes"] for r in g):.0f} |')


def main():
    if sys.argv[1:] == ['--resumir']:
        resumir(json.loads(OUT.read_text()))
        return
    if len(sys.argv) == 3:
        with TemporaryDirectory(dir=OUT.parent) as tmp:
            print(json.dumps(escala(*sys.argv[1:], Path(tmp)/'escala.db')))
        return
    with TemporaryDirectory(dir=OUT.parent) as tmp:
        semantica = [retido(d, Path(tmp)/f'{d}.db') for d in DOMINIOS]
    linhas = []
    for i in range(3):
        condicoes = ('prova', 'ausente', 'limite')
        for condicao in condicoes[i:] + condicoes[:i]:
            for p in ('v73', 'v74')[::1 if i % 2 == 0 else -1]:
                cmd = [sys.executable,'-B','-S',__file__,condicao,p]
                resultado = subprocess.run(cmd, check=True, timeout=60, capture_output=True,
                                           text=True, preexec_fn=limitar)
                row = json.loads(resultado.stdout)
                assert row['rss_kib'] <= 256*1024
                linhas.append(dict(row, repeticao=i+1))
                print(i+1,condicao,p,flush=True)
    OUT.write_text(json.dumps(dict(semantica=semantica,escala=linhas,python=sys.version,
                                   plataforma=platform.platform(),sqlite=sqlite3.sqlite_version),
                              ensure_ascii=False,indent=2)+'\n')


if __name__ == '__main__':
    main()
