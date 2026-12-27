"""Prova da v128. Em teia/: python -B auditoria128/avaliar.py PASTA_UD FRASES_PRIVADAS.txt > auditoria128/bruto.json
As frases do Flavio só entram como contagem: nenhuma vai para o resultado.
"""
import gzip
import hashlib
import json
from multiprocessing import Pool
from pathlib import Path
import random
import sys
from time import perf_counter

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI.parent), str(AQUI.parent / 'auditoria114')]
from cortesia import Instancia  # noqa: E402
sys.path.insert(0, str(AQUI))
from modelos2 import CORTESIA5, RETIDAS6  # noqa: E402
import teia1210  # noqa: E402
import teia1280  # noqa: E402
from teia1110 import CONVERSA  # noqa: E402

SHA = hashlib.sha256(Path(teia1280.__file__).read_bytes()).hexdigest()
UD = Path(sys.argv[1])
TEXTOS = json.loads(gzip.decompress((AQUI.parent / 'textos_publicos' / 'pt-BR.json.gz').read_bytes()))


def ud(nome):
    with open(UD / f'{nome}.conllu', encoding='utf-8') as a:
        return [x[9:].strip() for x in a if x.startswith('# text = ')]


def anotadas():
    """(palavra, classe) das partes de treino dos textos anotados por pessoas. "Na" e "pra" valem pela 1ª parte."""
    for nome in ('pt_porttinari', 'pt_dantestocks', 'pt_bosque'):
        junta = None
        with open(UD / f'{nome}-train.conllu', encoding='utf-8') as a:
            for q in (x.split('\t') for x in a):
                if len(q) > 4 and '-' in q[0]:
                    junta = q[1]
                elif len(q) > 4 and q[0].isdigit():
                    yield junta or q[1], q[3]
                    junta = None


CLASSES = teia1280.aprender_classes(anotadas())


def treinar(inst):
    """(v121, v128) treinadas nos mesmos pedidos; as duas com o mesmo português comum."""
    jornal = [s for s in ud('pt_porttinari-train') + ud('pt_dantestocks-train') if len(s) <= 300]
    random.Random(1).shuffle(jornal)
    fundo = teia1210.Fundo.ler(TEXTOS['massive']['treino'] + jornal, minimo=2)
    conversa = TEXTOS['massive']['treino'] + TEXTOS['conversa']['treino'] * 3 + jornal[:4000]
    m = teia1280.Dupla([(f, a or CONVERSA) for f, a in inst.treino], conversa, fundo, CLASSES)
    return m.primeiro, m


def contar(m, teste):
    c = dict(certas=0, erradas=0, nao_sei=0)
    for frase, alvo in teste:
        r = m.interpretar(frase)
        r = None if r == CONVERSA else r
        c['certas' if r == alvo else 'nao_sei' if r is None else 'erradas'] += 1
    return c


def lote(i):
    inst = Instancia(f'{SHA}:{i}', modelos=RETIDAS6, cortesia=CORTESIA5)
    par, teste = treinar(inst), inst.teste()
    return [contar(m, teste) for m in par]


def principal():
    v121, v128 = treinar(Instancia('quantum'))
    par = {'v121': v121, 'v128': v128}
    with open(sys.argv[2], encoding='utf-8') as a:
        flavio = [x.rstrip('\n') for x in a if x.strip()]
    conversas = {'flavio': flavio, 'openassistant_teste': TEXTOS['conversa']['teste'], 'massive_teste': TEXTOS['massive']['teste']}
    falsas = {k: dict(frases=len(v), **{n: sum(m.interpretar(f) not in (None, CONVERSA) for f in v) for n, m in par.items()})
              for k, v in conversas.items()}
    with open(AQUI / 'pedidos2.txt', encoding='utf-8') as a:
        pedidos = [tuple(reversed(x.rstrip('\n').split('\t'))) for x in a]
    escritos = {n: contar(m, pedidos) for n, m in par.items()}
    outras = [(f, a, r) for f, a in pedidos if (r := v128.interpretar(f)) != a]
    with Pool(2) as p:
        partes = p.map(lote, range(30))
    lotes = {n: {k: sum(x[i][k] for x in partes) for k in ('certas', 'erradas', 'nao_sei')} for i, n in enumerate(par)}
    tempos = []
    for f in [f for f, _ in pedidos] + TEXTOS['massive']['teste'][:500]:
        t = perf_counter()
        v128.interpretar(f)
        tempos.append((perf_counter() - t) * 1e3)
    s = v128.segundo
    guardado = [sorted(v121.fundo.conta.items()), sorted(s.pesos.items()), sorted(s.fundo.items()), sorted(s.caudas), sorted(CLASSES.items()),
                sorted((c, sorted(m.items())) for c, m in s.moldura.items()), Instancia('quantum').treino]
    custo = dict(modelo_bytes=len(gzip.compress(json.dumps(guardado, ensure_ascii=False).encode(), mtime=0)),
                 resposta_ms_p95=sorted(tempos)[int(len(tempos) * .95)])
    portoes = {
        '1_pedidos_12_a_mais_ate_3_errados': (escritos['v128']['certas'] >= escritos['v121']['certas'] + 12
                                              and escritos['v128']['erradas'] <= 3),
        '2_conversa_do_flavio_ate_1': falsas['flavio']['v128'] <= .01 * len(flavio),
        '3_textos_publicos': (falsas['openassistant_teste']['v128'] <= .01 * len(conversas['openassistant_teste'])
                              and falsas['massive_teste']['v128'] <= .005 * len(conversas['massive_teste'])),
        '4_lotes': (lotes['v128']['certas'] >= lotes['v121']['certas'] - 18 and lotes['v128']['erradas'] <= 18),
        '5_custo': custo['modelo_bytes'] <= 200_000 and custo['resposta_ms_p95'] <= 5}
    json.dump(dict(sha256=SHA, falsas=falsas, escritos=escritos, pedidos_nao_certos=outras, lotes=lotes, custo=custo,
                   portoes=portoes), sys.stdout, ensure_ascii=False, indent=1)
    print()


if __name__ == '__main__':
    principal()
