"""Colhe relatos que misturam o que a pessoa percebeu e o que ela concluiu.

python -B auditoria124/colher.py b2w.csv SAIDA   ->  SAIDA/treino.tsv e SAIDA/prova.tsv (código e texto)

Fonte: B2W-Reviews01 (avaliações públicas de loja, CC BY-NC-SA 4.0). Os textos ficam fora do repositório;
aqui só entram os códigos. A metade de cada relato é decidida pelo hash do texto, não por quem lê.
"""
import csv
import hashlib
from pathlib import Path
import re
import sys

MARCA = re.compile(r'deve ter|devem ter|provavelmente|parece que|acho que (?:foi|é|está|veio|tem|houve)', re.I)


def principal(entrada, saida):
    csv.field_size_limit(10 ** 9)
    partes = {'treino': {}, 'prova': {}}
    with open(entrada, encoding='utf-8', newline='') as a:
        for linha in csv.DictReader(a):
            t = ' '.join((linha['review_text'] or '').split())
            if 50 <= len(t) <= 180 and MARCA.search(t):
                h = hashlib.sha256(t.encode()).hexdigest()
                partes['treino' if int(h, 16) % 10 < 5 else 'prova'][h[:10]] = t
    for nome, itens in partes.items():
        Path(saida, f'{nome}.tsv').write_text(''.join(f'{h}\t{t}\n' for h, t in sorted(itens.items())), encoding='utf-8')
        print(nome, len(itens))


if __name__ == '__main__':
    principal(sys.argv[1], sys.argv[2])
