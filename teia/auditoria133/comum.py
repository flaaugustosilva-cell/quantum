"""O que o treino e a prova da v133 têm em comum."""
from collections import Counter
import json
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parent)]
from teia1310 import Leitor, frases
from teia1320 import Biblioteca as V132
from teia1330 import Biblioteca

MODELO = AQUI.parent / 'auditoria131' / 'modelo.json.gz'
PESOS132 = AQUI.parent / 'auditoria132' / 'pesos.json'
MINIMO = .6


def encher(caso, pesos=None, certeza=None, moldura=()):
    b = Biblioteca(Leitor.abrir(MODELO), pesos, certeza, moldura)
    for k, (titulo, texto) in enumerate(caso['textos']):
        b.guardar('texto %d' % k, texto, titulo)
    return b


def encher132(caso):
    p = json.loads(PESOS132.read_text())
    b = V132(Leitor.abrir(MODELO), p['pesos'], p['certeza'])
    for k, (titulo, texto) in enumerate(caso['textos']):
        b.guardar('texto %d' % k, titulo + '. ' + texto if titulo else texto)
    return b


def certa132(b, caso, q):
    """Na v132 o título vai na frente do texto e muda o número da frase: compara o que ela mostrou com a frase certa."""
    lista = b.sinais(q['pergunta'])
    if not lista:
        return False
    k, f, _ = b.escolher(lista)
    i, j = frases(b.textos[k][1])[f]
    dita, x = b.textos[k][1][i:j], caso['textos'][k][1]
    boas = [x[slice(*frases(x)[c])] for t, c in q['certas'] if t == k]
    return any(boa in dita or dita in boa for boa in boas)


def medir(caso, pesos, certeza, moldura=()):
    b, antiga, c = encher(caso, pesos, certeza, moldura), encher132(caso), Counter()
    for q in caso['questoes']:
        lista = b.candidatos(q['pergunta'])
        onde, s = b.escolher(lista) if lista else ((-1, -1), {})
        v, a = list(onde) in q['certas'], certa132(antiga, caso, q)
        c['perguntas'] += 1
        c['v133'] += v
        c['v132'] += a
        c['so_v133'] += v and not a
        c['so_v132'] += a and not v
        if lista and b.chance(s) >= MINIMO:
            c['segura'] += 1
            c['segura_certa'] += v
        fora = set(q.get('assunto') or [t for t, _ in q['certas']])
        resto = [x for x in lista if x[0][0] not in fora]
        c['sem_texto_calou'] += not resto or b.chance(b.escolher(resto)[1]) < MINIMO
    return dict(c)
