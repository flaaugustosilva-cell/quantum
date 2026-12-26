"""Escreve as respostas da prova da v125, com a TEIA e com a regra simples, misturadas para a correção às cegas.

python -B auditoria125/gerar.py PROVA.tsv VALIDOS.txt SAIDA
VALIDOS: códigos dos relatos que servem, escolhidos antes de gerar. SAIDA/cego.txt vai para a correção;
SAIDA/chave.json diz qual resposta é de quem e só se abre depois das notas.
"""
import hashlib
import json
from pathlib import Path
import re
import sys
from time import perf_counter
import tracemalloc

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
from teia1230 import Aluna  # noqa: E402
from teia1240 import MARCAS, Escritora  # noqa: E402
from teia1250 import Escritora2, ler_causas  # noqa: E402


def simples(relato):
    """Regra: o que vem antes da primeira marca é o percebido; o resto é a conclusão; outra causa, não sabe."""
    m = re.search(r'\b(?:%s)\b' % MARCAS, relato, re.I)
    antes, depois = (relato[:m.start()], relato[m.start():]) if m else (relato, '')
    return (f'Você percebeu: {antes.strip(" ,.;")}. Daí você concluiu: {depois.strip(" ,.;")}, mas isso você não viu. '
            'Outra causa também pode explicar isso, mas ainda não sei dizer qual.')


def principal(prova, validos, saida):
    textos = dict(x.split('\t') for x in Path(prova).read_text(encoding='utf-8').splitlines())
    codigos = Path(validos).read_text(encoding='utf-8').split()
    tracemalloc.start()
    a = Escritora.abrir(Aluna.abrir(AQUI.parent / 'auditoria123' / 'modelo.gz'), AQUI.parent / 'auditoria124' / 'modelo.gz')
    m = Escritora2(a.aluna, a.verbos, ler_causas((AQUI / 'causas.txt').read_text(encoding='utf-8')))
    m.tipo = a.tipo
    pico = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    chave, cego, tempos = {}, [], []
    for c in codigos:
        t = perf_counter()
        teia = m.escrever(textos[c])
        tempos.append((perf_counter() - t) * 1e3)
        troca = int(hashlib.sha256(('ordem' + c).encode()).hexdigest(), 16) % 2
        par = [('simples', simples(textos[c])), ('teia', teia)]
        par = par[::-1] if troca else par
        chave[c] = [n for n, _ in par]
        cego.append(f'{c}  {textos[c]}\n  A: {par[0][1]}\n  B: {par[1][1]}\n')
    Path(saida, 'cego.txt').write_text('\n'.join(cego), encoding='utf-8')
    Path(saida, 'chave.json').write_text(json.dumps(chave), encoding='utf-8')
    tempos.sort()
    print(json.dumps(dict(relatos=len(codigos), ms_p95=round(tempos[int(len(tempos) * .95)], 2), pico_mb=round(pico / 2 ** 20, 1),
                          modelo_bytes=sum(p.stat().st_size for p in (AQUI / 'causas.txt', AQUI.parent / 'auditoria124' / 'modelo.gz', AQUI.parent / 'auditoria123' / 'modelo.gz')),
                          sha_cego=hashlib.sha256('\n'.join(cego).encode()).hexdigest()[:16])))


if __name__ == '__main__':
    principal(*sys.argv[1:])
