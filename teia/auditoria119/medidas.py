"""Medidas da v119. Quem escreve estuda uma metade do treino; quem julga estuda só a outra."""
from collections import Counter
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import teia1170 as S  # noqa: E402
import teia1190 as E  # noqa: E402


def chrf(dita, humana, n=6, beta=2):
    """Semelhança por pedaços de 1 a 6 letras com a frase que a pessoa escreveu (chrF2, de 0 a 1)."""
    p = r = usados = 0
    for q in range(1, n + 1):
        a = Counter(dita[i:i + q] for i in range(len(dita) - q + 1))
        b = Counter(humana[i:i + q] for i in range(len(humana) - q + 1))
        if a and b:
            m = sum((a & b).values())
            p, r, usados = p + m / sum(a.values()), r + m / sum(b.values()), usados + 1
    p, r = p / max(1, usados), r / max(1, usados)
    return (1 + beta ** 2) * p * r / (beta ** 2 * p + r) if p + r else 0.0


def medir(idioma, divisao, semente=119):
    treino = S.ler_anotados('train', S.ABERTOS.with_name(f'massive-{idioma}.tsv.gz'))
    random.Random(semente).shuffle(treino)
    a, b = treino[::2], treino[1::2]
    escritor = E.Escritor(a)
    juiz = E.Modelo([(' '.join(ps), it) for ps, _, it in b], E.RECEITA)
    ouvido = E.Fluencia([' '.join(ps) for ps, _, _ in b])
    r, linhas = random.Random(semente), []
    usos = {}  # do juiz: em quantas frases da intenção cada palavra fora de detalhe aparece
    for ps, ms, it in b:
        usos.setdefault(it, Counter()).update({p for p in E.molde(ps, ms)[0] if isinstance(p, str)})

    def inventa(frase, it, detalhes):
        """Alguma palavra fora dos detalhes que o juiz viu em menos de 5 frases da intenção?"""
        resto = f' {frase} '
        for _, texto in sorted(detalhes, key=lambda d: -len(d[1])):
            resto = resto.replace(f' {texto.lower()} ', ' ', 1)
        return any(usos.get(it, Counter())[p] < 5 for p in resto.split())
    for ps, ms, it in S.ler_anotados(divisao, S.ABERTOS.with_name(f'massive-{idioma}.tsv.gz')):
        _, detalhes = E.molde(ps, ms)
        humana = ' '.join(ps).lower()
        quadro = (it, E.nomes(detalhes))
        frases, dita = {'pessoa': humana}, escritor.escrever(it, detalhes)
        frases['v119'] = dita[0].lower() if dita else None
        if quadro in escritor.moldes:
            conta = escritor.moldes[quadro]
            frases['sorteio'] = E.preencher(r.choice(sorted(conta.elements(), key=str)), detalhes).lower()
            frases['mais_comum'] = E.preencher(max(conta, key=lambda m: (conta[m], str(m))), detalhes).lower()
        linhas.append(dict(intencao=it, detalhes=detalhes, jeito=dita[1] if dita else None, frases=frases,
                           fiel=dita is not None and all(f' {t.lower()} ' in f' {dita[0].lower()} ' for _, t in detalhes),
                           notas={n: [chrf(f, humana), juiz.decidir(f)[0] == it, ouvido(f), inventa(f, it, detalhes)] for n, f in frases.items() if f}))
    return linhas
