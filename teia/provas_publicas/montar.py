"""Monta a prova "achar no texto a frase que responde", com perguntas que o Claude não escreveu.

Uso: python -I montar.py PASTA   (PASTA tem os três arquivos do LEIA-ME.md; precisa do pyarrow)
Confere o SHA-256 de cada arquivo, grava prova.json em PASTA e mostra só as contagens.
Não mostre as perguntas nem abra a prova antes de congelar o modelo e o protocolo.
"""
import hashlib
import json
import pathlib
import random
import re
import sys

ARQUIVOS = {
    'faquad-train.json': '33d32022638a4ad252420d44544585279903a83637a974c6fe6c2e53f1c7b294',
    'squad-pt-validation.parquet': 'fb56a76d5d7f9aaadf79575f9265c7daa5b664af0393046fc43053e41b3d81f4',
    'pira-test.parquet': '2b964253fa0c6ca1e7640e296c336ca2f9e930973529eba1837c1e033407ea08',
}
# Já lidas pelo Claude na análise de 26/12/2026 (começo da pergunta): ficam fora da prova.
VISTAS = ('O que é a UFMS', 'O que o professor deve apresentar', 'Quais as exigências da pesquisa de campo',
          'O que os professors no Reino Unido', 'Quem escreve as instruções', 'Qual a utilidade da memória',
          'Qual teorema levou', 'Qual a quantidade máxima de horas', 'Qual o número mínimo de alunos')
FIM = re.compile(r'(?<=[.!?;])\s+(?=[A-ZÀ-Ý0-9"“(])|\n+')


def frases(texto):
    """[(início, fim)] de cada frase; pedaço com menos de 15 letras fica junto do seguinte."""
    saida, inicio = [], 0
    for m in FIM.finditer(texto):
        if m.start() - inicio >= 15:
            saida.append((inicio, m.start()))
            inicio = m.end()
    return saida + [(inicio, len(texto))]


def questao(origem, pergunta, texto, comeco, resposta):
    """None se a resposta não está no lugar anotado (a tradução errou) ou se o texto tem uma frase só."""
    partes = frases(texto)
    if len(partes) < 2 or texto[comeco:comeco + len(resposta)].lower() != resposta.lower():
        return None
    certa = next((k for k, (i, j) in enumerate(partes) if i <= comeco < j), None)
    return None if certa is None else {'origem': origem, 'pergunta': pergunta, 'texto': texto,
                                       'certa': certa, 'resposta': resposta}


def sem_resposta(questoes, sorteio):
    """A mesma pergunta com outro texto da mesma origem que não traz a resposta: o certo é "não sei"."""
    saida = []
    for q in questoes:
        outros = [o['texto'] for o in sorteio.sample(questoes, min(60, len(questoes)))
                  if o['texto'] != q['texto'] and q['resposta'].lower() not in o['texto'].lower()]
        if outros:
            saida.append({**q, 'texto': outros[0], 'certa': None})
    return saida


def reservado(texto):
    """Metade dos textos do FaQuAD é da prova; a outra metade serve para o desenvolvimento."""
    return int(hashlib.sha256(texto.encode()).hexdigest(), 16) % 2 == 0


def montar(faquad, squad, pira, sorteio):
    a = [questao('faquad', q['question'], p['context'], q['answers'][0]['answer_start'], q['answers'][0]['text'])
         for d in faquad['data'] for p in d['paragraphs'] for q in p['qas']
         if q['answers'] and reservado(p['context']) and not q['question'].startswith(VISTAS)]
    b = [questao('squad-pt', r['question'], r['context'], r['answers']['answer_start'][0], r['answers']['text'][0])
         for r in squad if r['answers']['text']]
    a, b = [q for q in a if q], [q for q in b if q]
    b = sorted(sorteio.sample(b, min(1000, len(b))), key=lambda q: q['pergunta'])
    # Pirá: a pergunta e o resumo certo, para achar o texto entre muitos (não tem a frase marcada).
    c = [{'origem': 'pira', 'pergunta': r['question_pt_origin'], 'texto': r['abstract_translated_pt'],
          'resposta': r['answer_pt_origin']} for r in pira if r['question_generic'] != 1 and r['abstract_translated_pt']]
    return {'com_resposta': a + b, 'sem_resposta': sem_resposta(a, sorteio) + sem_resposta(b, sorteio), 'achar_texto': c}


def principal(pasta):
    import pyarrow.parquet as pq
    pasta = pathlib.Path(pasta)
    for nome, esperado in ARQUIVOS.items():
        if hashlib.sha256((pasta / nome).read_bytes()).hexdigest() != esperado:
            raise SystemExit(f'{nome} mudou: a prova não vale.')
    prova = montar(json.loads((pasta / 'faquad-train.json').read_text(encoding='utf-8')),
                   pq.read_table(pasta / 'squad-pt-validation.parquet').to_pylist(),
                   pq.read_table(pasta / 'pira-test.parquet').to_pylist(), random.Random(131))
    texto = json.dumps(prova, ensure_ascii=False, sort_keys=True)
    (pasta / 'prova.json').write_text(texto, encoding='utf-8')
    for parte, itens in prova.items():
        origens = [q['origem'] for q in itens]
        print(parte, {o: origens.count(o) for o in sorted(set(origens))})
    print('sha256', hashlib.sha256(texto.encode()).hexdigest())


if __name__ == '__main__':
    principal(sys.argv[1])
