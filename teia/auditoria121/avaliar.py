"""Prova da v121. Em teia/: python -B auditoria121/avaliar.py PASTA_UD FRASES_PRIVADAS.txt > auditoria121/bruto.json

As frases do Flavio só entram como contagem: nenhuma vai para o resultado.
"""
import gzip
import hashlib
import json
from pathlib import Path
import re
import sys
from time import perf_counter

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI.parent), str(AQUI.parent / 'auditoria114')]
from cortesia import Instancia  # noqa: E402
import teia1210  # noqa: E402
from teia1110 import CONVERSA  # noqa: E402

SHA = hashlib.sha256(Path(teia1210.__file__).read_bytes()).hexdigest()
UD = Path(sys.argv[1])


def massive(parte):
    with gzip.open(AQUI.parent / 'textos_publicos' / 'massive-pt-PT.tsv.gz', 'rt', encoding='utf-8') as a:
        linhas = [x.rstrip('\n').split('\t') for x in a]
    return [re.sub(r'\[\w+ : ([^]]*)\]', r'\1', x[-1]) for x in linhas if x[0] == parte]


def ud(nome):
    with open(UD / f'{nome}.conllu', encoding='utf-8') as a:
        return [x[9:].strip() for x in a if x.startswith('# text = ')]


def treino(semente):
    return Instancia(semente)


def pares(inst):
    return [(f, a or CONVERSA) for f, a in inst.treino]


def sugere(m, frase):
    r = m.interpretar(frase)
    return r if r and r != CONVERSA else None


def contar(m, teste):
    c = dict(certas=0, erradas=0, nao_sei=0)
    for frase, alvo in teste:
        r = m.interpretar(frase)
        c['certas' if r == (alvo or CONVERSA) else 'nao_sei' if r is None else 'erradas'] += 1
    return c


def principal():
    fundo = teia1210.Fundo.ler(massive('train') + ud('pt_porttinari-train') + ud('pt_dantestocks-train'), minimo=2)
    m = teia1210.Cuidadoso(pares(Instancia('quantum')), fundo)
    base = m.leitor
    with open(sys.argv[2], encoding='utf-8') as a:
        flavio = [x.rstrip('\n') for x in a if x.strip()]
    conversas = {'flavio': flavio, 'massive_teste': massive('test'),
                 'jornal_e_tweets_teste': [s for s in ud('pt_porttinari-test') + ud('pt_dantestocks-test') if len(s) <= 300]}
    falsas = {k: dict(frases=len(v), v114=sum(bool(sugere(base, f)) for f in v), v121=sum(bool(sugere(m, f)) for f in v))
              for k, v in conversas.items()}
    with open(AQUI / 'pedidos.txt', encoding='utf-8') as a:
        pedidos = [tuple(reversed(x.rstrip('\n').split('\t'))) for x in a]
    escritos = {'v114': contar(base, pedidos), 'v121': contar(m, pedidos)}
    lote = {'v114': dict(certas=0, erradas=0, nao_sei=0), 'v121': dict(certas=0, erradas=0, nao_sei=0)}
    for i in range(30):
        inst = Instancia(f'{SHA}:{i}')
        mi, teste = teia1210.Cuidadoso(pares(inst), fundo), inst.teste()
        for nome, x in (('v114', mi.leitor), ('v121', mi)):
            for k, v in contar(x, teste).items():
                lote[nome][k] += v
    tempos = []
    for f, _ in pedidos + [(c, 0) for c in conversas['massive_teste'][:500]]:
        t = perf_counter()
        m.interpretar(f)
        tempos.append((perf_counter() - t) * 1e3)
    tabela = gzip.compress(json.dumps(sorted(fundo.conta.items()), ensure_ascii=False).encode(), mtime=0)
    custo = dict(tabela_bytes=len(tabela), resposta_ms_p95=sorted(tempos)[int(len(tempos) * .95)])
    total = 30 * 60
    portoes = {
        '1_conversa_do_flavio_ate_1_5': falsas['flavio']['v121'] <= .015 * len(flavio),
        '2_textos_publicos_ate_0_5': all(falsas[k]['v121'] <= .005 * falsas[k]['frases']
                                         for k in ('massive_teste', 'jornal_e_tweets_teste')),
        '3_pedidos_escritos_mantem_90': (escritos['v121']['certas'] >= .9 * escritos['v114']['certas']
                                         and escritos['v121']['erradas'] <= escritos['v114']['erradas']),
        '4_lote_perde_ate_5_pontos': (lote['v114']['certas'] - lote['v121']['certas'] <= .05 * total
                                      and lote['v121']['erradas'] <= .01 * total),
        '5_custo': custo['tabela_bytes'] <= 100_000 and custo['resposta_ms_p95'] <= 5}
    json.dump(dict(sha256=SHA, falsas=falsas, escritos=escritos, lote=lote, custo=custo, portoes=portoes),
              sys.stdout, ensure_ascii=False, indent=1)
    print()


if __name__ == '__main__':
    principal()
