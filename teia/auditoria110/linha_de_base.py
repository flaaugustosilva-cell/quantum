"""Linha de base da v110 nos modelos de frase já vistos. Em teia/: python -B auditoria110/linha_de_base.py

- busca: devolve o texto de resposta do problema do treino mais parecido;
- regras: o adaptador escrito à mão da v106 lê os fatos, e o gerador monta e escreve a resposta
  (favorece as regras: a escrita é a do próprio gerador);
- v109+v108: a mesma montagem do candidato, com a leitura da v109 sem a regra de apoio.
"""
import importlib.util
from collections import Counter
from multiprocessing import Pool
from pathlib import Path
from statistics import mean
import math
import sys

AQUI = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location('linha_de_base_106', AQUI.parent / 'auditoria106' / 'linha_de_base.py')
_v106 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_v106)
sys.path[0:0] = [str(AQUI), str(AQUI.parent)]
from completo import CONDICOES, DESENVOLVIMENTO, RETIDAS, RETIDAS2, RETIDAS3, RETIDAS4, Instancia, arvore, resolver, texto
import teia1090
import teia1100


def _pedacos(t):
    t = f' {t.lower()} '
    return Counter(t[i:i + 4] for i in range(len(t) - 3))


class Busca:
    nome = 'busca'

    def __init__(self, treino, pares):
        self.treino = [(_pedacos(' '.join(p['frases'])), p['texto']) for p in treino]

    def responder(self, frases):
        q = _pedacos(' '.join(frases))
        return max(self.treino, key=lambda x: sum(min(q[g], x[0][g]) for g in q) / math.sqrt(
            sum(q.values()) * sum(x[0].values())))[1]


class Regras:
    nome = 'regras'

    def __init__(self, treino, pares):
        pass

    def responder(self, frases):
        fatos = [_v106.Regras.ler(f) for f in frases]
        if not any(x[0] == 'pergunta' and x[1] for x in fatos):
            return None
        try:
            return texto(arvore(fatos, resolver(fatos)))
        except (KeyError, ZeroDivisionError, TypeError, IndexError, ValueError):
            return None


class V109V108(teia1100.Aprendiz):
    nome = 'v109+v108'

    def __init__(self, treino, pares):
        super().__init__(treino, pares)
        self.leitor = teia1090.Aprendiz(treino)


COMPARADORES = (Busca, Regras, V109V108)
GRUPOS = {'DESENVOLVIMENTO': DESENVOLVIMENTO, 'RETIDAS': RETIDAS, 'RETIDAS2': RETIDAS2, 'RETIDAS3': RETIDAS3,
          'RETIDAS4': RETIDAS4}


def contar(m, problemas):
    r = {c: [0, 0, 0] for c in CONDICOES}
    obsoletas = 0
    for p in problemas:
        a = m.responder(p['frases'])
        r[p['condicao']][0 if a == p['texto'] else (2 if a is None else 1)] += 1
        if p['anterior'] is not None and a is not None and a != p['texto'] and a == p.get('texto_anterior'):
            obsoletas += 1
    return {c: [x / sum(v) for x in v] for c, v in r.items()}, obsoletas


def medir(caso):
    nome, semente = caso
    inst = Instancia(semente, modelos=GRUPOS[nome])
    teste = inst.teste()
    return [contar(c(inst.treino, inst.pares), teste)[0] for c in COMPARADORES]


if __name__ == '__main__':
    print('acerto/erro calado/não sei, em % (média das três condições); 12 instâncias por grupo de frases')
    print('frases', *(c.nome for c in COMPARADORES), sep=' | ')
    with Pool() as p:
        for nome in GRUPOS:
            r = p.map(medir, [(nome, s) for s in range(12)])
            print(nome, *('/'.join(f'{100 * mean(mean(x[k][c][j] for c in CONDICOES) for x in r):.1f}' for j in range(3))
                          for k in range(len(COMPARADORES))), sep=' | ')
