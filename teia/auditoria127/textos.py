"""Refaz `textos_publicos/pt-BR.json.gz` a partir dos arquivos baixados. python -I textos.py PASTA > saida

A conversa do OpenAssistant é dividida por árvore de conversa, para a prova não repetir assunto do treino.
Mensagens com endereço, telefone, e-mail ou número longo ficam de fora (podem ser dados pessoais).
"""
import gzip
import hashlib
import json
from pathlib import Path
import re
import sys

PASTA = Path(sys.argv[1])
PESSOAL = re.compile(r'@|https?:|www\.|\d[\d .\-]{6,}\d')


def linhas(nome):
    abrir = gzip.open if nome.endswith('.gz') else open
    with abrir(PASTA / nome, 'rt', encoding='utf-8') as a:
        return [json.loads(x) for x in a]


saida = {'massive': {p: [x['utt_br'] for x in linhas(f'mbr-{n}.jsonl')]
                     for p, n in (('treino', 'train'), ('dev', 'validation'), ('teste', 'test'))}}
conversa = {'treino': {}, 'dev': {}, 'teste': {}}
for x in linhas('prompts.gz') + linhas('oasst.gz'):
    if x['lang'] != 'pt-BR' or x['role'] != 'prompter' or x.get('deleted') or PESSOAL.search(x['text']):
        continue
    n = int(hashlib.sha256(x['message_tree_id'].encode()).hexdigest(), 16) % 10
    texto = ' '.join(x['text'].split())
    if len(texto) <= 300:
        conversa['treino' if n < 4 else 'dev' if n < 6 else 'teste'][texto] = 1
teste = set(conversa['teste'])
saida['conversa'] = {k: sorted(t for t in v if k == 'teste' or t not in teste) for k, v in conversa.items()}
sys.stdout.buffer.write(gzip.compress(json.dumps(saida, ensure_ascii=False, indent=0).encode(), mtime=0))
