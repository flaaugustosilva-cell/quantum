"""Relatos novos para a prova da v125: outras palavras de conclusão, nenhum que a v124 tenha colhido.

python -B auditoria125/colher.py b2w.csv SAIDA.tsv   (mesma fonte e licença; os textos ficam fora do repositório)
"""
import csv
import hashlib
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'auditoria124'))
from colher import MARCA as USADAS  # noqa: E402

NOVAS = re.compile(r'deve estar|devem estar|deve ser|acredito que|imagino que|só pode (?:ser|ter)|com certeza (?:foi|é|está|veio|já)|'
                   r'acho que (?:não|ele|ela|o|a|os|as|por|já|só)\b', re.I)


def principal(entrada, saida):
    csv.field_size_limit(10 ** 9)
    itens = {}
    with open(entrada, encoding='utf-8', newline='') as a:
        for linha in csv.DictReader(a):
            t = ' '.join((linha['review_text'] or '').split())
            if 50 <= len(t) <= 180 and NOVAS.search(t) and not USADAS.search(t):
                itens[hashlib.sha256(t.encode()).hexdigest()[:10]] = t
    Path(saida).write_text(''.join(f'{h}\t{t}\n' for h, t in sorted(itens.items())), encoding='utf-8')
    print(len(itens))


if __name__ == '__main__':
    principal(*sys.argv[1:])
