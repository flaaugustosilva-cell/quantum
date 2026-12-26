"""Monta a prova da v132 sem mostrar perguntas. Uso: python -B montar_prova.py PASTA SAIDA (PASTA como em provas_publicas)."""
import hashlib
import json
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'provas_publicas'))
import montar


def principal(pasta, saida):
    import pyarrow.parquet as pq
    pasta = pathlib.Path(pasta)
    antiga = json.loads((pasta / 'prova.json').read_text(encoding='utf-8'))
    usadas = {(q['pergunta'], q['texto']) for q in antiga['com_resposta']}
    linhas = pq.read_table(pasta / 'squad-pt-validation.parquet').to_pylist()
    novas = [q for r in linhas if r['answers']['text'] and (q := montar.questao(
        'squad-pt', r['question'], r['context'], r['answers']['answer_start'][0], r['answers']['text'][0]))
        and (q['pergunta'], q['texto']) not in usadas]
    faquad = json.loads((pasta / 'faquad-train.json').read_text(encoding='utf-8'))
    prova = {
        'squad-pt': {'textos': sorted({r['context'] for r in linhas}), 'questoes': random.Random(132).sample(novas, 1000)},
        'faquad': {'textos': sorted({p['context'] for d in faquad['data'] for p in d['paragraphs'] if montar.reservado(p['context'])}),
                   'questoes': [q for q in antiga['com_resposta'] if q['origem'] == 'faquad']},
        'pira': {'textos': sorted({q['texto'] for q in antiga['achar_texto']}), 'questoes': antiga['achar_texto']},
    }
    texto = json.dumps(prova, ensure_ascii=False, sort_keys=True)
    pathlib.Path(saida).write_text(texto, encoding='utf-8')
    print({k: (len(v['textos']), len(v['questoes'])) for k, v in prova.items()}, hashlib.sha256(texto.encode()).hexdigest())


if __name__ == '__main__':
    principal(*sys.argv[1:3])
