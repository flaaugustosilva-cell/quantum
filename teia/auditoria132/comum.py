"""O que o treino e a prova da v132 têm em comum. A regra simples: BM25 acha o texto e, nele, a frase."""
from collections import Counter
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI.parent), str(AQUI.parent / 'provas_publicas'), str(AQUI.parent / 'auditoria131')]
from avaliar import regra_simples
from teia1310 import Leitor
from teia1320 import Biblioteca

MODELO = AQUI.parent / 'auditoria131' / 'modelo.json.gz'
MINIMO = .6      # no modo cuidadoso ela só responde com esta chance ou mais


def encher(textos, pesos=None, certeza=None):
    b = Biblioteca(Leitor.abrir(MODELO), pesos, certeza)
    for k, t in enumerate(textos):
        b.guardar('texto %d' % k, t)
    return b


def medir(b, questoes, posicao):
    """Conta acertos. "sem_texto": a mesma pergunta quando o texto certo não está na biblioteca."""
    c = Counter()
    for q in questoes:
        g = posicao[q['texto']]
        simples = b.simples(q['pergunta'], 1)
        texto_s = bool(simples) and simples[0][0] == g
        s = texto_s and ('certa' not in q or regra_simples(b.leitor, q['pergunta'], q['texto']) == q['certa'])
        lista = b.sinais(q['pergunta'])
        k, f, sinais = b.escolher(lista) if lista else (None, None, None)
        v = k == g and ('certa' not in q or f == q['certa'])
        c['perguntas'] += 1
        c['texto_simples'] += texto_s
        c['texto_v132'] += k == g
        c['simples'] += s
        c['v132'] += v
        c['so_v132'] += v and not s
        c['so_simples'] += s and not v
        if lista and b.chance(sinais) >= MINIMO:
            c['segura'] += 1
            c['segura_certa'] += v
        resto = [x for x in lista if x[0] != g]
        c['sem_texto_calou'] += not resto or b.chance(b.escolher(resto)[2]) < MINIMO
    return dict(c)
