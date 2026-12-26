"""Treina a v131. Uso: PYTHONHASHSEED=1 python -B treinar.py PASTA_SQUAD PASTA_FAQUAD SAIDA (precisa do pyarrow).

Treino: 30 mil perguntas do `train` do SQuAD em português. O corte do "não sei" sai de textos do `train` que ficaram
fora do treino. A metade não reservada do FaQuAD só é medida.
"""
import hashlib
import json
import pathlib
import random
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI.parent), str(AQUI.parent / 'provas_publicas')]
import montar
from teia1310 import Leitor


def do_desenvolvimento(titulo):
    return int(hashlib.sha256(titulo.encode()).hexdigest(), 16) % 20 == 0


def certeza(m, q):
    s = m.sinais(q['pergunta'], q['texto'])
    return m.certeza(s, m.notas(s))


def principal(squad, faquad, saida):
    import pyarrow.parquet as pq
    treino, dev = [], []
    for r in pq.read_table(pathlib.Path(squad) / 'train.parquet').to_pylist():
        q = r['answers']['text'] and montar.questao('squad-pt', r['question'], r['context'],
                                                    r['answers']['answer_start'][0], r['answers']['text'][0])
        if q:
            (dev if do_desenvolvimento(r['title']) else treino).append(q)
    sorteio = random.Random(7)
    sorteio.shuffle(dev)
    sorteio.shuffle(treino)
    m = Leitor()
    exemplos = [(q['pergunta'], q['texto'], q['certa']) for q in treino[:30000]]
    m.contar(exemplos)
    m.treinar(exemplos)
    negativas = sorted(certeza(m, q)[1] for q in montar.sem_resposta(dev[:1500], random.Random(1)))
    m.corte = round(negativas[int(.85 * len(negativas))], 4)
    m.salvar(saida)
    dados = json.loads((pathlib.Path(faquad) / 'train.json').read_text(encoding='utf-8'))
    livre = [montar.questao('faquad', q['question'], p['context'], q['answers'][0]['answer_start'], q['answers'][0]['text'])
             for d in dados['data'] for p in d['paragraphs'] if not montar.reservado(p['context']) for q in p['qas']]
    for nome, qs in (('squad-pt', dev), ('faquad', [q for q in livre if q])):
        certas = sum(m.responder(q['pergunta'], q['texto']) == q['certa'] for q in qs)
        print(nome, len(qs), round(certas / len(qs), 4))
    print('corte', m.corte, 'bytes', pathlib.Path(saida).stat().st_size, hashlib.sha256(pathlib.Path(saida).read_bytes()).hexdigest())


if __name__ == '__main__':
    principal(*sys.argv[1:4])
