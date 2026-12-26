"""Prova final da v117 no teste oficial do MASSIVE pt-PT: intenção e detalhes.

Em teia/: python -B auditoria117/avaliar.py > auditoria117/bruto.json
"""
from collections import Counter, defaultdict
import hashlib
import json
from multiprocessing import Pool
from pathlib import Path
import platform
import random
from statistics import median, quantiles
import sys
import tempfile
from time import perf_counter
import tracemalloc

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
import teia1170 as S  # noqa: E402

ERRO_PEDIDO = .15
FRASE_XLMR = 'publicado, não medido aqui: XLM-R Base 73,3 de F1 e 64,6% de pedidos inteiros certos'


def candidato(_):
    t = perf_counter()
    m = S.Leitor(S.ler_anotados('train'))
    segundos = perf_counter() - t
    m.calibrar(S.ler_anotados('dev'), ERRO_PEDIDO)
    teste, tempos, saida = S.ler_anotados('test'), [], []
    m.medir(teste[0][0])
    for ps, _, _ in teste:
        t = perf_counter()
        it, ms, a, b = m.medir(ps)
        tempos.append((perf_counter() - t) * 1e3)
        saida.append([it, ms, a > m.limites[0] and b > m.limites[1]])
    with tempfile.TemporaryDirectory() as pasta:
        arq = Path(pasta) / 'm.gz'
        m.salvar(arq)
        disco = arq.stat().st_size
        tracemalloc.start()
        n = S.Leitor.abrir(arq)
        memoria = tracemalloc.get_traced_memory()[0]
        tracemalloc.stop()
        igual = all(n.ler(' '.join(ps)) == m.ler(' '.join(ps)) for ps, _, _ in teste[:300])
    return dict(saida=saida, custo=dict(treino_s=segundos, resposta_ms_p50=median(tempos), pesos=m.tamanho(),
                                        resposta_ms_p95=quantiles(tempos, n=20)[-1], disco_bytes=disco,
                                        memoria_bytes=memoria, salvo_igual=igual, limites=m.limites))


def dicionario(_):
    """Linha de base: a marca mais comum de cada palavra no treino."""
    conta = defaultdict(Counter)
    for ps, ms, _it in S.ler_anotados('train'):
        for p, m in zip(ps, ms):
            conta[p.lower()][m] += 1
    comum = {p: max(sorted(c), key=c.get) for p, c in conta.items()}
    return [[comum.get(p.lower(), 'O') for p in ps] for ps, _, _ in S.ler_anotados('test')]


def controle(_):
    dados = S.ler_anotados('train')
    r, saida = random.Random(117), []
    for ps, ms, it in dados:
        ms = list(ms)
        r.shuffle(ms)
        saida.append((ps, ms, None))
    m = S.Marcador(saida, dict(S.AJUSTE, voltas=2))
    return [m.marcar(ps, None)[0] for ps, _, _ in S.ler_anotados('test')]


def _tarefa(nome):
    return globals()[nome](0)


def contas(marcas, teste):
    """Por frase: (detalhes certos, ditos, existentes)."""
    return [(len(S.trechos(a) & S.trechos(b)), len(S.trechos(a)), len(S.trechos(b))) for a, (_, b, _it) in zip(marcas, teste)]


def f1(cs):
    c, d, e = map(sum, zip(*cs))
    return 2 * c / (d + e) if d + e else 0.0


def intervalo(conta, dados, semente=117, vezes=1000):
    r = random.Random(semente)
    b = sorted(conta(r.choices(dados, k=len(dados))) for _ in range(vezes))
    return [conta(dados), b[int(.025 * vezes)], b[int(.975 * vezes) - 1]]


def principal():
    with Pool(3) as p:
        c, dic, ctl = p.map(_tarefa, ['candidato', 'dicionario', 'controle'], 1)
    teste, custo = S.ler_anotados('test'), c['custo']
    cs, ds = contas([m for _, m, _ in c['saida']], teste), contas(dic, teste)
    inteiro = [it == y and S.trechos(m) == S.trechos(ms) for (it, m, _), (_, ms, y) in zip(c['saida'], teste)]
    base = [it == y and S.trechos(m) == S.trechos(ms) for (it, _, _), m, (_, ms, y) in zip(c['saida'], dic, teste)]
    dadas = [ok for ok, (_, _, sabe) in zip(inteiro, c['saida']) if sabe]
    media = lambda v: sum(v) / len(v)  # noqa: E731
    r = dict(f1=intervalo(f1, cs), f1_dicionario=f1(ds), f1_controle=f1(contas(ctl, teste)),
             f1_menos_dicionario=intervalo(lambda v: f1([a for a, _ in v]) - f1([b for _, b in v]), list(zip(cs, ds))),
             pedido_inteiro=intervalo(media, inteiro),
             inteiro_menos_dicionario=intervalo(media, [a - b for a, b in zip(inteiro, base)]),
             intencao=media([it == y for (it, _, _), (_, _, y) in zip(c['saida'], teste)]),
             cobertura=len(dadas) / len(teste), erro_quando_responde=1 - media(dadas))
    portoes = {
        '1_f1_68': r['f1'][1] >= .68,
        '2_pedido_inteiro_55': r['pedido_inteiro'][1] >= .55,
        '3_melhor_que_dicionario': r['f1_menos_dicionario'][1] > .10 and r['inteiro_menos_dicionario'][1] > 0,
        '4_nao_sei_honesto': r['erro_quando_responde'] <= .18 and r['cobertura'] >= .45,
        '5_controle': r['f1_controle'] <= .20,
        '6_hardware_fraco': (custo['resposta_ms_p95'] <= 5 and custo['disco_bytes'] <= 4 * 2 ** 20
                             and custo['memoria_bytes'] <= 128 * 2 ** 20 and custo['treino_s'] <= 300),
        '7_salvo_igual': custo['salvo_igual']}
    sha = hashlib.sha256((AQUI.parent / 'teia1170.py').read_bytes()).hexdigest()
    json.dump(dict(candidato_sha256=sha, frases=len(teste), portoes=portoes, **r, referencia=FRASE_XLMR, custo=custo,
                   ambiente=dict(python=platform.python_version(), sistema=platform.system()),
                   respostas=c['saida'], respostas_dicionario=dic),
              sys.stdout, ensure_ascii=False, separators=(',', ':'))
    print()


if __name__ == '__main__':
    principal()
