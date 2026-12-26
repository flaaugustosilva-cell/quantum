"""Monta a prova da v133 sem mostrar perguntas. Uso: python -B montar_prova.py WIKIPEDIA.parquet AULAS.json PROVA_V132.json SAIDA."""
import hashlib
import json
import pathlib
import random
import sys

import textos as T


def principal(wikipedia, aulas, v132, saida):
    import pyarrow.parquet as pq
    arquivo, linhas = pq.ParquetFile(wikipedia), []
    for g in range(3, arquivo.num_row_groups, 6):      # o treino usou os grupos 0, 6, 12...
        linhas += arquivo.read_row_group(g, columns=['title', 'text']).to_pylist()
    percursos = json.loads(pathlib.Path(aulas).read_text())['UP_PERCURSOS'][1:]
    prova = {'definicoes': T.da_wikipedia(linhas, 1000, 133, T.JEITOS_NOVOS), 'aulas': T.das_aulas(percursos, 133, T.JEITOS_NOVOS),
             'aulas sem os termos': T.das_aulas(percursos, 133, T.JEITOS_NOVOS, False)}
    antiga = json.loads(pathlib.Path(v132).read_text())
    for nome in ('squad-pt', 'faquad'):
        v = antiga[nome]
        onde = {t: k for k, t in enumerate(v['textos'])}
        prova[nome] = {'textos': [['', t] for t in v['textos']],
                       'questoes': [{'pergunta': q['pergunta'], 'certas': [[onde[q['texto']], q['certa']]]} for q in v['questoes']]}
    texto = json.dumps(prova, ensure_ascii=False, sort_keys=True)
    pathlib.Path(saida).write_text(texto, encoding='utf-8')
    print({k: (len(v['textos']), len(v['questoes'])) for k, v in prova.items()}, hashlib.sha256(texto.encode()).hexdigest())


if __name__ == '__main__':
    principal(*sys.argv[1:5])
