"""Linha de base da v108 no desenvolvimento. Em teia/: python -B auditoria108/linha_de_base.py

Compara copia, troca (as da v107) e a própria v107."""
import importlib.util
from multiprocessing import Pool
from pathlib import Path
from statistics import mean
import sys

AQUI = Path(__file__).resolve().parent
sys.path[0:1] = [str(AQUI), str(AQUI.parent), str(AQUI.parent / 'auditoria107')]
# O módulo da v107 tem o mesmo nome deste: carregado pelo caminho, sob outro nome.
_spec = importlib.util.spec_from_file_location('linha_de_base_107', AQUI.parent / 'auditoria107' / 'linha_de_base.py')
_v107 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_v107)
FORMAS, Copia, Troca, contar = _v107.FORMAS, _v107.Copia, _v107.Troca, _v107.contar
sys.path.insert(0, str(AQUI))  # o módulo da v107 mexe no caminho de busca
from papeis import Instancia
import teia1070


class V107:
    nome = 'v107'

    def __init__(self, treino):
        self.m = teia1070.Aprendiz(treino)

    def escrever(self, forma):
        return self.m.escrever(forma)


COMPARADORES = (Copia, Troca, V107)


def medir(semente):
    inst = Instancia(semente)
    teste = inst.teste()
    return [contar(c(inst.treino), teste) for c in COMPARADORES]


if __name__ == '__main__':
    with Pool() as p:
        r = p.map(medir, range(24))
    print('acerto/erro calado/não sei, em %; 24 instâncias de desenvolvimento, 12 respostas por forma')
    print('forma', *(getattr(c, 'nome', c.__name__) for c in COMPARADORES), sep=' | ')
    for f in FORMAS:
        print(f, *('/'.join(f'{100 * mean(x[k][f][j] for x in r):.1f}' for j in range(3))
                   for k in range(len(COMPARADORES))), sep=' | ')
