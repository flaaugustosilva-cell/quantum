"""Uso simulado para a v118: a TEIA começa sabendo pouco, recebe pedidos e é corrigida quando erra.

Começa com 1.000 pedidos, sem 10 das intenções. Depois recebe 5.000 pedidos, um por vez, com todas as
intenções. Quando ela erra, a pessoa diz a intenção certa; quando acerta, ninguém diz nada.
Duas condições mais duras: a pessoa deixa passar parte dos erros, ou corrige errado.
"""
import gzip
from pathlib import Path
import random
import sys

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
import teia1160 as T  # noqa: E402
import teia1180 as A  # noqa: E402

CONSOLIDAR = 300  # correções entre uma consolidação e outra


def montar(semente, idioma):
    r = random.Random(f'fluxo:{semente}')
    todos = T.ler_abertos('train', T.ABERTOS.with_name(f'massive-{idioma}.tsv.gz'))
    r.shuffle(todos)
    conta = {}
    for _, y in todos:
        conta[y] = conta.get(y, 0) + 1
    novas = set(r.sample(sorted(y for y, n in conta.items() if n >= 100), 10))
    inicio = [p for p in todos if p[1] not in novas][:1000]
    usados = {f for f, _ in inicio}
    resto = [p for p in todos if p[0] not in usados]
    return novas, inicio, resto[:5000], resto[5000:7000]  # os últimos 2.000 são a prova


def notas(decidir, prova, novas):
    ok = [(decidir(f) == y, y in novas) for f, y in prova]
    return [sum(a for a, _ in ok) / len(ok), sum(a for a, n in ok if not n) / sum(not n for _, n in ok),
            sum(a for a, n in ok if n) / sum(n for _, n in ok)]


def simular(semente, idioma='pt-PT', modo='completo', ruido=0.0, calado=0.0):
    """modo: 'parado' (não aprende), 'na_hora' (só corrigir), 'completo' (corrigir e consolidar), 'teto'
    (treino com a resposta certa de todos os pedidos). ruido: fração de correções com intenção sorteada;
    calado: fração dos erros que a pessoa deixa passar."""
    novas, inicio, fluxo, prova = montar(semente, idioma)
    r = random.Random(f'ruido:{semente}')
    classes = sorted({y for _, y in fluxo})
    if modo == 'teto':
        m = T.Modelo(inicio + fluxo, A.RECEITA)
        return dict(prova=notas(lambda f: m.decidir(f)[0], prova, novas))
    a = A.Aprendiz(inicio)
    antes, acertos, correcoes, trocas, tentativas = notas(lambda f: a.modelo.decidir(f)[0], prova, novas), [], 0, 0, 0
    for f, y in fluxo:
        certo = a.usar(f) == y
        acertos.append(certo)
        if not certo and modo != 'parado' and r.random() >= calado:
            correcoes += 1
            a.corrigir(f, r.choice(classes) if r.random() < ruido else y)
            if modo == 'completo' and correcoes % CONSOLIDAR == 0:
                tentativas += 1
                trocas += a.consolidar()
    if modo == 'completo':
        tentativas += 1
        trocas += a.consolidar()
    return dict(antes=antes, prova=notas(lambda f: a.modelo.decidir(f)[0], prova, novas), correcoes=correcoes, trocas=trocas,
                consolidacoes=tentativas, blocos=[sum(acertos[i:i + 1000]) / 1000 for i in range(0, 5000, 1000)])
