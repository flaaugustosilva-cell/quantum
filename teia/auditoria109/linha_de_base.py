"""Linha de base da v109 nos modelos de frase de desenvolvimento (DESENVOLVIMENTO, RETIDAS e
RETIDAS2, todos já vistos). Em teia/: python -B auditoria109/linha_de_base.py"""
import importlib.util
from multiprocessing import Pool
from pathlib import Path
from statistics import mean
import sys

AQUI = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location('linha_de_base_106', AQUI.parent / 'auditoria106' / 'linha_de_base.py')
_v106 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_v106)
Busca, Regras, contar = _v106.Busca, _v106.Regras, _v106.contar
sys.path[0:0] = [str(AQUI), str(AQUI.parent)]
from frases import CONDICOES, DESENVOLVIMENTO, RETIDAS, RETIDAS2, Instancia
import teia1060


class V106:
    nome = 'v106'

    def __init__(self, treino):
        self.m = teia1060.Aprendiz(treino)

    def responder(self, frases):
        return self.m.responder(frases)


COMPARADORES = (Busca, Regras, V106)
GRUPOS = {'DESENVOLVIMENTO': DESENVOLVIMENTO, 'RETIDAS': RETIDAS, 'RETIDAS2': RETIDAS2}


def medir(caso):
    nome, semente = caso
    inst = Instancia(semente, modelos=GRUPOS[nome])
    teste = inst.teste()
    return [contar(c(inst.treino), teste)[0] for c in COMPARADORES]


if __name__ == '__main__':
    print('acerto/erro calado/não sei, em % (média das três condições); 24 instâncias por grupo de frases')
    print('frases', *(c.nome for c in COMPARADORES), sep=' | ')
    with Pool() as p:
        for nome in GRUPOS:
            r = p.map(medir, [(nome, s) for s in range(24)])
            print(nome, *('/'.join(f'{100 * mean(mean(x[k][c][j] for c in CONDICOES) for x in r):.1f}' for j in range(3))
                          for k in range(len(COMPARADORES))), sep=' | ')
