"""Tira do treino todo exercício parecido com algum item das provas e mede de novo (análise feita depois
de aberta a prova). Uso: sem_parecidos.py PASTA_CONLLU UNIDADE.json NOVAS.json SAIDA.gz CORTE"""
import json
import sys

import treinar as R

T = R.T


def main(pasta, arq_u, arq_n, saida, corte):
    g, corte = R.gramatica(pasta), float(corte)

    def c(t):
        return {p[:6] for p in T.palavras(t) if len(p) > 2 and g.de(p) not in T.DE_FUNCAO}
    itens = [x['q'] + ' ' + ' '.join(x['ops']) for x in json.load(open(arq_n, encoding='utf-8'))]
    for p in json.load(open(arq_u, encoding='utf-8'))['passos']:
        for it in p.get('itens', []) + [i for b in p.get('blocos', []) for i in b.get('itens', [])]:
            if 'certo' in it:
                itens.append(it['texto'] + ' ' + ' '.join(o[1] for o in it.get('opcoes', [])))
    itens = [c(x) for x in itens]

    def longe(t):
        a = c(t)
        return len(a) < 2 or all(len(a & b) / len(a) < corte for b in itens)
    frases, questoes, pedidos = R.ler()
    f = [x for x in frases if longe(x[0])]
    q = [x for x in questoes if longe(x[0] + ' ' + x[1][0])]
    print('ficaram', len(f), 'de', len(frases), 'frases e', len(q), 'de', len(questoes), 'questões')
    m = R.treinar(g, f, q, pedidos)
    a, b = R.conferir(g, f, q, pedidos)
    m.limite = [R.limite(a, .1), R.limite([x for x in b if x[3] == 'n'])]
    m.salvar(saida)


if __name__ == '__main__':
    main(*sys.argv[1:])
