"""Prova final da v116 no teste oficial do MASSIVE pt-PT (aberto só aqui).

Em teia/: python -B auditoria116/avaliar.py > auditoria116/bruto.json
"""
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
sys.path.insert(0, str(AQUI))
import estruturas as E  # noqa: E402
import teia1160 as T  # noqa: E402

ERRO_PEDIDO = .05
RECEITA = json.loads((AQUI / 'ciclo.json').read_text(encoding='utf-8'))['receita']


def intervalo(valores, semente=116, vezes=2000):
    r, n = random.Random(semente), len(valores)
    b = sorted(sum(r.choices(valores, k=n)) / n for _ in range(vezes))
    return [sum(valores) / n, b[int(.025 * vezes)], b[int(.975 * vezes) - 1]]


def candidato(_):
    treino, dev, teste = (T.ler_abertos(d) for d in ('train', 'dev', 'test'))
    t = perf_counter()
    m = T.Modelo(treino, RECEITA)
    segundos = perf_counter() - t
    m.calibrar(dev, ERRO_PEDIDO)
    m.decidir(teste[0][0])
    tempos, saida = [], []
    for f, _y in teste:
        t = perf_counter()
        y, c = m.decidir(f)
        tempos.append((perf_counter() - t) * 1e3)
        saida.append([y, c > m.limite])
    with tempfile.TemporaryDirectory() as pasta:
        arq = Path(pasta) / 'm.gz'
        m.salvar(arq)
        disco = arq.stat().st_size
        tracemalloc.start()
        salvo = T.Modelo.abrir(arq)
        memoria, pico = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        igual = salvo.pesos == m.pesos and all(salvo.interpretar(f) == m.interpretar(f) for f, _ in teste[:300])
    return dict(respostas=saida, limite=m.limite, treino_s=segundos, resposta_ms_p50=median(tempos),
                resposta_ms_p95=quantiles(tempos, n=20)[-1], pesos=m.tamanho(), disco_bytes=disco,
                memoria_bytes=memoria, pico_abrir_bytes=pico, salvo_igual=igual)


def controle(_):
    treino = T.ler_abertos('train')
    alvos = [y for _, y in treino]
    random.Random(116).shuffle(alvos)
    m = T.Modelo([(f, y) for (f, _), y in zip(treino, alvos)], dict(RECEITA, voltas=3))
    return [m.decidir(f)[0] for f, _ in T.ler_abertos('test')]


def referencia(nome):
    m = E.TODAS[nome](T.ler_abertos('train'))
    return [m(f) for f, _ in T.ler_abertos('test')]


def _tarefa(t):
    return globals()[t[0]](t[1])


def principal():
    nomes = list(E.TODAS)
    with Pool() as p:
        c, ctl, *refs = p.map(_tarefa, [('candidato', 0), ('controle', 0)] + [('referencia', n) for n in nomes], 1)
    teste = T.ler_abertos('test')
    certo = [r == y for (r, _), (_, y) in zip(c['respostas'], teste)]
    respondidas = [ok for ok, (_, sabe) in zip(certo, c['respostas']) if sabe]
    acerto = {n: sum(r == y for r, (_, y) in zip(ref, teste)) / len(teste) for n, ref in zip(nomes, refs)}
    d = {n: intervalo([a - (r == y) for a, r, (_, y) in zip(certo, ref, teste)]) for n, ref in zip(nomes, refs)}
    ctl_ac = sum(r == y for r, (_, y) in zip(ctl, teste)) / len(teste)
    total = intervalo(certo)
    cobertura, erro = len(respondidas) / len(teste), 1 - sum(respondidas) / max(1, len(respondidas))
    vistas = {f for f, _ in T.ler_abertos('train')}
    ineditas = [ok for ok, (f, _) in zip(certo, teste) if f not in vistas]
    portoes = {
        '1_acerto_80': total[1] >= .80,
        '2_melhor_que_as_outras': all(v[1] > (-.01 if n == 'rede_pequena' else 0) for n, v in d.items()),
        '3_nao_sei_honesto': erro <= .07 and cobertura >= .65,
        '4_controle': ctl_ac <= .15,
        '5_hardware_fraco': (c['resposta_ms_p95'] <= 5 and c['disco_bytes'] <= 4 * 2 ** 20
                             and c['memoria_bytes'] <= 128 * 2 ** 20 and c['treino_s'] <= 300),
        '6_salvo_igual': c['salvo_igual']}
    sha = hashlib.sha256((AQUI.parent / 'teia1160.py').read_bytes()).hexdigest()
    json.dump(dict(candidato_sha256=sha, receita=RECEITA, frases=len(teste), portoes=portoes, acerto=total,
                   ineditas=dict(frases=len(ineditas), acerto=sum(ineditas) / len(ineditas)),
                   cobertura=cobertura, erro_quando_responde=erro, referencias=acerto, diferencas=d, controle=ctl_ac,
                   custo={k: v for k, v in c.items() if k != 'respostas'},
                   ambiente=dict(python=platform.python_version(), sistema=platform.system()),
                   respostas=c['respostas'], respostas_referencias=dict(zip(nomes, refs))),
              sys.stdout, ensure_ascii=False, separators=(',', ':'))
    print()


if __name__ == '__main__':
    principal()
