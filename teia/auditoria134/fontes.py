"""Textos da v134. Uso: DADOS=<pasta com sq/, fairy/, pira/, faquad/>. Nada daqui abre a prova."""
import hashlib
import json
import os
import pathlib
import sys

import pyarrow.parquet as pq

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from teia1310 import frases

DADOS = pathlib.Path(os.environ.get('DADOS', '/tmp/ev'))


def contos(parte):
    return [(x['question'], x['story_section'], x['story_name'], x['attribute'])
            for x in json.loads((DADOS / 'fairy' / f'{parte}.json').read_text())]


def oceanos():
    t = pq.read_table(DADOS / 'pira' / 'train.parquet').to_pylist()
    saida = []
    for x in t:
        for q in (x['question_pt_origin'], x['question_pt_paraphase']):
            if q and x['abstract_translated_pt']:
                saida.append((q, x['abstract_translated_pt'], 'pira', x['question_type'] or ''))
    return saida


def squad():
    return [(x['question'], x['context'], x['title'], '') for x in pq.read_table(DADOS / 'sq' / 'train.parquet').to_pylist()]


def squad_curto(temas=None, parte='train'):
    """As perguntas do SQuAD com uma frase só como texto: o tamanho dos trechos das aulas."""
    saida = []
    for x in pq.read_table(DADOS / 'sq' / f'{parte}.parquet').to_pylist():
        if temas and x['title'] not in temas or not x['answers']['answer_start']:
            continue
        i = x['answers']['answer_start'][0]
        for a, b in frases(x['context']):
            f = x['context'][a:b].strip()
            if a <= i < b and x['answers']['text'][0] in f:
                saida.append((x['question'], f, x['title'], ''))
    return saida


def parte_de_ensaio(texto):
    """Um décimo dos textos de oceanos fica fora do treino, para ensaio."""
    return hashlib.sha256(texto.encode()).digest()[0] < 26
