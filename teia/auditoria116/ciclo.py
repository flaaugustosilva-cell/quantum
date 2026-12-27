"""Roda o ciclo autônomo da v116 no treino e na validação oficiais (nunca lê o teste).

Em teia/: python -B auditoria116/ciclo.py > auditoria116/ciclo.json
"""
import json
from multiprocessing import Pool
from pathlib import Path
import sys
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import teia1160 as T  # noqa: E402

def medir(receita):
    return T.Ciclo(T.ler_abertos('train'), T.ler_abertos('dev')).medir(receita)


if __name__ == '__main__':
    inicio = perf_counter()
    with Pool() as p:
        ciclo = T.Ciclo(T.ler_abertos('train'), T.ler_abertos('dev'))
        ciclo.mapa = lambda _, receitas: p.imap(medir, receitas)
        receita = ciclo.rodar()
    json.dump(dict(receita=receita, historico=ciclo.historico, treinos=len(ciclo.vistas),
                   segundos=round(perf_counter() - inicio, 1)), sys.stdout, ensure_ascii=False, indent=1)
    print()
