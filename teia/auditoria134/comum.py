"""O que o treino e a prova da v134 têm em comum: montar bibliotecas do tamanho das aulas e medir."""
from collections import Counter
import json
import pathlib
import random
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parent)]
from teia1310 import Leitor
from teia1330 import Biblioteca
from teia1340 import Abertas

MODELO = AQUI.parent / 'auditoria131' / 'modelo.json.gz'
P133 = json.loads((AQUI.parent / 'auditoria133' / 'pesos.json').read_text())


def biblioteca(textos):
    """`textos`: [(título, texto)]"""
    b = Biblioteca(Leitor.abrir(MODELO), P133['pesos'], P133['certeza'], P133['moldura'])
    for k, (titulo, texto) in enumerate(textos):
        b.guardar(str(k), texto, titulo)
    return b


def montar(casos, tamanho, semente, por_tema=12):
    """Bibliotecas de `tamanho` textos, com até `por_tema` de cada história ou artigo. [(textos, [(pergunta, certo)])]"""
    r = random.Random(semente)
    temas = {}
    for q, x, tema, _ in casos:
        temas.setdefault(tema, {}).setdefault(x, []).append(q)
    pedacos = []
    for tema, xs in sorted(temas.items()):
        ls = list(xs.items())
        r.shuffle(ls)
        pedacos += [(tema, ls[i:i + por_tema]) for i in range(0, len(ls), por_tema)]
    r.shuffle(pedacos)
    saida, textos, perguntas = [], [], []
    for tema, ls in pedacos:
        for x, qs in ls:
            perguntas += [(q, len(textos)) for q in qs]
            textos.append(('', x))
        if len(textos) >= tamanho:
            saida.append((textos, perguntas))
            textos, perguntas = [], []
    if len(textos) > 50:
        saida.append((textos, perguntas))
    return saida


def sem_o_certo(lista, certo):
    return [x for x in lista if x[0] != certo]


def medir(textos, perguntas, pesos, certeza):
    b = biblioteca(textos)
    a, c = Abertas(b, pesos, certeza), Counter()
    for q, certo in perguntas:
        c['perguntas'] += 1
        lista = a.sinais(q)
        antes = b.candidatos(q)
        c['v133'] += bool(antes) and b.escolher(antes)[0][0] == certo
        c['simples'] += bool(lista) and lista[0][0] == certo
        if lista:
            k, s = a.escolher(lista, q)
            c['v134'] += k == certo
            if a.fala(s):
                c['fala'] += 1
                c['fala_certa'] += k == certo
        resto = sem_o_certo(lista, certo)
        c['sem_o_texto_cala'] += not resto or not a.fala(a.escolher(resto, q)[1])
    return c
