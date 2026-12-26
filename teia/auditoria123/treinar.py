"""Treino da v123. Uso: python3 treinar.py PASTA_CONLLU SAIDA.gz"""
import glob
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..'))
import teia1230 as T  # noqa: E402

def ler():
    frases = [l.rstrip('\n').split('|') for l in open(os.path.join(AQUI, 'frases.txt'), encoding='utf-8')]
    questoes = [l.rstrip('\n').split('|') for l in open(os.path.join(AQUI, 'questoes.txt'), encoding='utf-8')]
    pedidos = [l.rstrip('\n').split('|') for l in open(os.path.join(AQUI, 'pedidos.txt'), encoding='utf-8')]
    return [(f, k in 'dD') for k, f in frases], [(q[0], q[1:], 0) for q in questoes], [(q, k) for k, q in pedidos]


def treinar(gram, frases, questoes, pedidos):
    m = T.Aluna(gram)
    m.estudar_ideia(frases)
    m.estudar_pedidos(pedidos)
    m.estudar_questoes(questoes)
    return m


def conferir(gram, frases, questoes, pedidos, partes=6):
    """Validação cruzada: acertos por frase e por questão, com quem nunca as viu."""
    f, q = [], []
    for k in range(partes):
        m = treinar(gram, [x for i, x in enumerate(frases) if i % partes != k],
                    [x for i, x in enumerate(questoes) if i % partes != k], pedidos)
        for x in frases[k::partes]:
            nota = m.percebido(x[0])
            f.append((2 * abs(nota), (nota > 0) == x[1], x[0]))
        for x in questoes[k::partes]:
            i, folga, _ = m.responder(x[0], x[1])
            q.append((folga, i == x[2], x[0], m.quer(x[0])))
    return f, q


def limite(q, erro=.2):
    q = sorted(q, key=lambda t: -t[0])
    lim, falhas = math.inf, 0
    for i, (folga, ok, *_) in enumerate(q, 1):
        falhas += not ok
        if falhas <= erro * i:
            lim = q[i][0] if i < len(q) else -1.0
    return lim


def gramatica(pasta):
    linhas = []
    for a in sorted(glob.glob(os.path.join(pasta, '*-train.conllu'))):
        linhas += open(a, encoding='utf-8').read().split('\n')
    return T.Gramatica.treinar(linhas)


if __name__ == '__main__':
    g = gramatica(sys.argv[1])
    frases, questoes, pedidos = ler()
    f, q = conferir(g, frases, questoes, pedidos)
    print('formas', len(g.tabela), 'frases', sum(k for _, k, _ in f), len(f), 'questões', sum(k for _, k, *_ in q), len(q))
    m = treinar(g, frases, questoes, pedidos)
    m.limite = [limite(f, .1), limite([x for x in q if x[3] == 'n'])]
    m.salvar(sys.argv[2])
    print('limite', m.limite, 'bytes', os.path.getsize(sys.argv[2]))
