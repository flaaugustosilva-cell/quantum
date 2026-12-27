"""Prova da v127. Em teia/: python -B auditoria127/avaliar.py PASTA_UD FRASES_PRIVADAS.txt > auditoria127/bruto.json

Segunda tentativa: prova escrita e modelos de frase novos (`pedidos2.txt`, `modelos2.py`).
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
from modelos2 import CORTESIA3, RETIDAS4  # noqa: E402
import teia1210  # noqa: E402
import teia1270  # noqa: E402
from teia1110 import CONVERSA  # noqa: E402

SHA = hashlib.sha256(Path(teia1270.__file__).read_bytes()).hexdigest()
UD = Path(sys.argv[1])
TEXTOS = json.loads(gzip.decompress((AQUI.parent / 'textos_publicos' / 'pt-BR.json.gz').read_bytes()))


def ud(nome):
    with open(UD / f'{nome}.conllu', encoding='utf-8') as a:
        return [x[9:].strip() for x in a if x.startswith('# text = ')]


def treinar(inst):
    """(v121, v127) treinadas nos mesmos pedidos; as duas com o mesmo português comum."""
    jornal = [s for s in ud('pt_porttinari-train') + ud('pt_dantestocks-train') if len(s) <= 300]
    random.Random(1).shuffle(jornal)
    fundo = teia1210.Fundo.ler(TEXTOS['massive']['treino'] + jornal, minimo=2)
    conversa = TEXTOS['massive']['treino'] + TEXTOS['conversa']['treino'] * 3 + jornal[:4000]
    m = teia1270.Dupla([(f, a or CONVERSA) for f, a in inst.treino], conversa, fundo)
    return m.primeiro, m


def contar(m, teste):
    c = dict(certas=0, erradas=0, nao_sei=0)
    for frase, alvo in teste:
        r = m.interpretar(frase)
        r = None if r == CONVERSA else r
        c['certas' if r == alvo else 'nao_sei' if r is None else 'erradas'] += 1
    return c


def lote(i):
    inst = Instancia(f'{SHA}:{i}', modelos=RETIDAS4, cortesia=CORTESIA3)
    par, teste = treinar(inst), inst.teste()
    return [contar(m, teste) for m in par]


def principal():
    v121, v127 = treinar(Instancia('quantum'))
    par = {'v121': v121, 'v127': v127}
    with open(sys.argv[2], encoding='utf-8') as a:
        flavio = [x.rstrip('\n') for x in a if x.strip()]
    conversas = {'flavio': flavio, 'openassistant_teste': TEXTOS['conversa']['teste'], 'massive_teste': TEXTOS['massive']['teste']}
    falsas = {k: dict(frases=len(v), **{n: sum(m.interpretar(f) not in (None, CONVERSA) for f in v) for n, m in par.items()})
              for k, v in conversas.items()}
    with open(AQUI / 'pedidos2.txt', encoding='utf-8') as a:
        pedidos = [tuple(reversed(x.rstrip('\n').split('\t'))) for x in a]
    escritos = {n: contar(m, pedidos) for n, m in par.items()}
    outras = [(f, a, r) for f, a in pedidos if (r := v127.interpretar(f)) != a]
    with Pool(4) as p:
        partes = p.map(lote, range(30))
    lotes = {n: {k: sum(x[i][k] for x in partes) for k in ('certas', 'erradas', 'nao_sei')} for i, n in enumerate(par)}
    tempos = []
    for f in [f for f, _ in pedidos] + TEXTOS['massive']['teste'][:500]:
        t = perf_counter()
        v127.interpretar(f)
        tempos.append((perf_counter() - t) * 1e3)
    s = v127.segundo
    guardado = [sorted(v121.fundo.conta.items()), sorted(s.pesos.items()), sorted(s.fundo.items()), sorted(s.caudas),
                sorted((c, sorted(m.items())) for c, m in s.moldura.items()), Instancia('quantum').treino]
    custo = dict(modelo_bytes=len(gzip.compress(json.dumps(guardado, ensure_ascii=False).encode(), mtime=0)),
                 resposta_ms_p95=sorted(tempos)[int(len(tempos) * .95)])
    portoes = {
        '1_pedidos_12_a_mais_ate_3_errados': (escritos['v127']['certas'] >= escritos['v121']['certas'] + 12
                                              and escritos['v127']['erradas'] <= 3),
        '2_conversa_do_flavio_ate_1': falsas['flavio']['v127'] <= .01 * len(flavio),
        '3_textos_publicos': (falsas['openassistant_teste']['v127'] <= .01 * len(conversas['openassistant_teste'])
                              and falsas['massive_teste']['v127'] <= .005 * len(conversas['massive_teste'])),
        '4_lotes': (lotes['v127']['certas'] >= lotes['v121']['certas'] - 18 and lotes['v127']['erradas'] <= 18),
        '5_custo': custo['modelo_bytes'] <= 200_000 and custo['resposta_ms_p95'] <= 5}
    json.dump(dict(sha256=SHA, falsas=falsas, escritos=escritos, pedidos_nao_certos=outras, lotes=lotes, custo=custo,
                   portoes=portoes), sys.stdout, ensure_ascii=False, indent=1)
    print()


if __name__ == '__main__':
    principal()
