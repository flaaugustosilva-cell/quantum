"""python -B auditoria124/treinar.py PASTA_UD TREINO.tsv SAIDA.gz — refaz o modelo da v124 (os relatos ficam fora daqui)."""
from pathlib import Path
import sys

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
from teia1230 import Aluna  # noqa: E402
from teia1240 import Escritora, ler_causas, partir_rotulado, pessoas  # noqa: E402


def principal(pasta, treino, saida):
    linhas = []
    for nome in ('porttinari', 'dantestocks', 'bosque', 'petrogold'):
        linhas += Path(pasta, f'pt_{nome}-train.conllu').read_text(encoding='utf-8').splitlines()
    relatos = [x.split('\t')[1] for x in Path(treino).read_text(encoding='utf-8').splitlines()]
    rotulados = []
    for x in (AQUI / 'rotulos.txt').read_text(encoding='utf-8').split('\n'):
        if x:
            n, r = x.split()
            pedacos = partir_rotulado(relatos[int(n) - 1])
            assert len(pedacos) == len(r), x
            rotulados.append((pedacos, r))
    m = Escritora(Aluna.abrir(AQUI.parent / 'auditoria123' / 'modelo.gz'), pessoas(linhas),
                  ler_causas((AQUI / 'causas.txt').read_text(encoding='utf-8')))
    m.estudar(rotulados)
    m.salvar(saida)


if __name__ == '__main__':
    principal(*sys.argv[1:])
