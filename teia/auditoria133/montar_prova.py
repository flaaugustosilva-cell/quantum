"""Monta a prova da 2ª tentativa da v133 (a da 1ª está em `candidato1/`) sem mostrar perguntas. Uso: python -B montar_prova.py WIKIPEDIA.parquet AULAS.json PROVA_V132.json SAIDA."""
import gzip
import hashlib
import json
import pathlib
import re
import sys

import textos as T


def jeitos_de_pessoas():
    """Pedidos de definição da parte de teste do MASSIVE, escritos por pessoas. Saem os que pedem outra coisa (soletrar, sinônimo, uso)."""
    saida = []
    with gzip.open(T.pathlib.Path(__file__).resolve().parent.parent / 'textos_publicos' / 'massive-pt-PT.tsv.gz', 'rt', encoding='utf-8') as arquivo:
        for linha in arquivo:
            parte, intencao, frase = linha.rstrip('\n').split('\t')
            if (parte, intencao) == ('test', 'qa_definition') and frase.count('[definition_word') == 1 \
                    and not re.search(r'soletr|sin[oóô]nim|\bus[ao]|parece|exemplo', frase):
                saida.append(re.sub(r'\[definition_word : [^\]]*\]', '{x}', re.sub(r'\[(?!definition_word)[^:\]]+ : ([^\]]+)\]', r'\1', frase)))
    return saida


def principal(wikipedia, aulas, v132, saida):
    import pyarrow.parquet as pq
    arquivo, linhas = pq.ParquetFile(wikipedia), []
    for g in range(1, arquivo.num_row_groups, 6):      # treino: 0, 6, 12...; 1ª prova: 3, 9, 15...
        linhas += arquivo.read_row_group(g, columns=['title', 'text']).to_pylist()
    jeitos = jeitos_de_pessoas()
    percursos = json.loads(pathlib.Path(aulas).read_text())['UP_PERCURSOS'][1:]
    prova = {'definicoes': T.da_wikipedia(linhas, 1000, 1332, jeitos), 'aulas': T.das_aulas(percursos, 1332, jeitos),
             'aulas sem os termos': T.das_aulas(percursos, 1332, jeitos, False)}
    antiga = json.loads(pathlib.Path(v132).read_text())
    for nome in ('squad-pt', 'faquad'):
        v = antiga[nome]
        onde = {t: k for k, t in enumerate(v['textos'])}
        prova[nome] = {'textos': [['', t] for t in v['textos']],
                       'questoes': [{'pergunta': q['pergunta'], 'certas': [[onde[q['texto']], q['certa']]]} for q in v['questoes']]}
    texto = json.dumps(prova, ensure_ascii=False, sort_keys=True)
    pathlib.Path(saida).write_text(texto, encoding='utf-8')
    print(len(jeitos), 'jeitos;', {k: (len(v['textos']), len(v['questoes'])) for k, v in prova.items()}, hashlib.sha256(texto.encode()).hexdigest())


if __name__ == '__main__':
    principal(*sys.argv[1:5])
