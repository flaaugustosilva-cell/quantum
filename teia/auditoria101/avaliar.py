"""Avaliação final da v101. O candidato é lido, nunca alterado; as sementes saem do seu hash.

Em teia/: python -B auditoria101/avaliar.py > auditoria101/bruto.json
"""
import hashlib
import json
from multiprocessing import Pool
from pathlib import Path
import platform
import random
from statistics import mean, median, quantiles
import subprocess
import sys
from time import perf_counter
from unittest import mock

PASTA = Path(__file__).resolve().parent
sys.path.insert(1, str(PASTA.parent))
import teia1010
from comparadores import COMPARADORES
from gerador import RETIDAS, Aleatoria, textos_reversiveis

SHA = hashlib.sha256((PASTA.parent / 'teia1010.py').read_bytes()).hexdigest()
FAMILIAS = {f.__name__: f for f in RETIDAS}
N = 30
CONDICOES = {'principal': (120, 0), 'treino_30': (30, 0), 'treino_60': (60, 0), 'ruido_5': (120, .05)}


class SemMoldura:
    def __init__(self, textos):
        self.marcas, self.variavel = {}, {}

    def ler(self, x):
        return tuple(x)


class SemIgualdade(teia1010.Moldura):
    def __init__(self, textos):
        super().__init__(textos)
        self.variavel = {j: j for j in self.variavel}


class SemClasses:
    def __init__(self, sequencias, k=0):
        self.vistas = set(sequencias)

    def percorrer(self, s):
        return [] if s in self.vistas else None


ABLACOES = {'sem_moldura': ('Moldura', SemMoldura), 'sem_igualdade': ('Moldura', SemIgualdade),
            'sem_classes': ('Classes', SemClasses)}


def notas(modelo, pos, neg):
    a, b = mean(map(modelo.aceita, pos)), 1 - mean(map(modelo.aceita, neg))
    return dict(validos=a, invalidos=b, estrutura=bool(modelo.estrutura))


def instancia(caso):
    familia, i, condicao = caso
    n, ruido = CONDICOES[condicao]
    inst = FAMILIAS[familia](f'{SHA}:{i}', n)
    pos, neg = inst.teste()
    treino, r = inst.treino, random.Random(i)
    if ruido:
        treino = [inst.trocar_letra(x) if r.random() < ruido else x for x in treino]
    saida = {'candidato': notas(teia1010.Aprendiz(treino), pos, neg)}
    for c in COMPARADORES:
        saida[c.nome] = notas(c(treino), pos, neg)
    if condicao == 'principal':
        for nome, (alvo, troca) in ABLACOES.items():
            with mock.patch.object(teia1010, alvo, troca):
                saida[nome] = notas(teia1010.Aprendiz(treino), pos, neg)
    return dict(familia=familia, i=i, condicao=condicao, metodos=saida)


def acerto(m, candidato):
    """Abstenção é erro no candidato; no comparador vale o acerto sem abstenção, sempre maior ou igual."""
    base = (m['validos'] + m['invalidos']) / 2
    return base * m['estrutura'] if candidato else base


def tabela(linhas, condicao):
    metodos = list(next(l for l in linhas if l['condicao'] == condicao)['metodos'])
    proprio = {'candidato', *ABLACOES}
    return {m: {f: [acerto(l['metodos'][m], m in proprio) for l in linhas
                    if l['familia'] == f and l['condicao'] == condicao] for f in FAMILIAS} for m in metodos}


def ganho(t):
    nomes = [c.nome for c in COMPARADORES]
    geral = {m: mean(mean(v) for v in t[m].values()) for m in t}
    melhor = max(nomes, key=geral.get)
    difs = [[a - b for a, b in zip(t['candidato'][f], t[melhor][f])] for f in FAMILIAS]
    r = random.Random(101)
    boot = sorted(mean(mean(r.choices(d, k=len(d))) for d in difs) for _ in range(10000))
    return dict(media=geral, melhor_comparador=melhor, ganho=geral['candidato'] - geral[melhor],
                ic95=[boot[250], boot[9749]])


def custos():
    classes = (teia1010.Aprendiz,) + COMPARADORES
    saida = {}
    dados = [(i := f(f'{SHA}:{k}'), i.teste()) for f in RETIDAS for k in range(N)]
    for c in classes:
        treino, consulta, tamanho = [], [], []
        for inst, (pos, neg) in dados:
            t = perf_counter()
            m = c(inst.treino)
            treino.append((perf_counter() - t) * 1e3)
            tamanho.append(m.bytes_modelo())
            for x in pos + neg:
                t = perf_counter()
                m.aceita(x)
                consulta.append((perf_counter() - t) * 1e6)
        saida[getattr(c, 'nome', 'candidato')] = dict(
            treino_ms_p50=median(treino), treino_ms_p95=quantiles(treino, n=20)[-1],
            consulta_us_p50=median(consulta), consulta_us_p95=quantiles(consulta, n=20)[-1],
            bytes_modelo_mediana=median(tamanho), bytes_modelo_max=max(tamanho))
    return saida


def memoria(nome):
    """Pico de RSS (Linux) em processo novo, com uma instância e 80 consultas."""
    inst = FAMILIAS['DoisMoldes'](f'{SHA}:0')
    pos, neg = inst.teste()
    if nome != 'vazio':
        c = teia1010.Aprendiz if nome == 'candidato' else next(c for c in COMPARADORES if c.nome == nome)
        m = c(inst.treino)
        for x in pos + neg:
            m.aceita(x)
    status = Path('/proc/self/status').read_text()
    print(next(l.split()[1] for l in status.splitlines() if l.startswith('VmHWM')))


def principal():
    casos = [(f, i, c) for c in CONDICOES for f in FAMILIAS for i in range(N)]
    custo = custos()
    with Pool() as p:
        linhas = p.map(instancia, casos, chunksize=4)
    controle = [teia1010.Aprendiz(Aleatoria(f'{SHA}:{i}').treino).estrutura for i in range(N)]
    textos, falhas, por_padrao = textos_reversiveis(SHA), 0, 0
    for f in RETIDAS:
        inst = f(f'{SHA}:0')
        m = teia1010.Aprendiz(inst.treino)
        for b in textos + [x.encode() for x in inst.treino + inst.teste()[0]]:
            codigo = m.codificar(b)
            por_padrao += codigo[0] == 'padrao'
            falhas += m.decodificar(codigo) != b
    t = tabela(linhas, 'principal')
    familias = {m: {f: mean(v) for f, v in q.items()} for m, q in t.items()}
    nomes = [c.nome for c in COMPARADORES]
    g = ganho(t)
    perto = {f: familias['candidato'][f] - max(familias[m][f] for m in nomes) for f in FAMILIAS}
    aceitas = [l['metodos']['candidato'] for l in linhas if l['condicao'] == 'principal'
               and l['metodos']['candidato']['estrutura']]
    c = custo['candidato']
    portoes = {
        'ganho_10_pontos_ic_acima_de_zero': g['ganho'] >= .10 and g['ic95'][0] > 0,
        'ate_2_pontos_do_melhor_em_4_de_6': sum(v >= -.02 for v in perto.values()) >= 4,
        'falsa_estrutura_ate_10_por_cento': mean(controle) <= .10,
        'custo': c['bytes_modelo_mediana'] <= 8192 and c['treino_ms_p95'] <= 1000 and c['consulta_us_p95'] <= 1000,
        'reversibilidade': falhas == 0}
    rss = {m: int(subprocess.run([sys.executable, '-B', __file__, m], check=True, capture_output=True,
                                 text=True).stdout) / 1024 for m in ['vazio', 'candidato'] + nomes}
    json.dump(dict(
        candidato_sha256=SHA, instancias=N, portoes=portoes, **g, acerto_por_familia=familias,
        distancia_do_melhor_por_familia=perto, controle_falsa_estrutura=mean(controle),
        cobertura=len(aceitas) / (N * len(FAMILIAS)),
        risco_seletivo=1 - mean((m['validos'] + m['invalidos']) / 2 for m in aceitas) if aceitas else None,
        reversiveis=dict(textos=len(textos) * 6 + 160 * 6, falhas=falhas, pelo_padrao=por_padrao),
        custos=custo, pico_rss_mib=rss,
        secundarias={k: dict(ganho(tabela(linhas, k)), por_familia={
            f: mean(v) for f, v in tabela(linhas, k)['candidato'].items()}) for k in list(CONDICOES)[1:]},
        ambiente=dict(python=platform.python_version(), sistema=platform.system(), maquina=platform.machine()),
        linhas=linhas), sys.stdout, ensure_ascii=False, separators=(',', ':'))
    print()


if __name__ == '__main__':
    memoria(sys.argv[1]) if len(sys.argv) > 1 else principal()
