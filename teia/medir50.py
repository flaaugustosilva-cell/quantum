"""Medição reproduzível Linux, sem rede. Rode 4 ou 5 em processos separados."""
import sys,resource
from time import perf_counter_ns
from statistics import median
from tempfile import TemporaryDirectory
from pathlib import Path
from corpus50 import TREINO,FATOS,AVALIACAO
from teia40 import Teia as V4
from teia50 import Teia as V5

def medir(f, n=2000):
    tempos=[]
    for _ in range(7):
        inicio=perf_counter_ns()
        for i in range(n):f(i)
        tempos.append((perf_counter_ns()-inicio)/n/1000)
    return round(median(tempos),2)

v=sys.argv[1] if len(sys.argv)>1 else '5'
with TemporaryDirectory() as d:
    caminho=Path(d)/'teste.db'
    t=(V4 if v=='4' else V5)(caminho)
    t.aprender(';'.join(f'obj{i} possui marcador;obj{i} possui atributo{i%100}' for i in range(10000)))
    t.aprender(';'.join(FATOS))
    if v=='5':
        for frase,sem in TREINO:t.ensinar_frase(frase,sem)
    print('versão',v,'conceitos',t.db.execute('SELECT count(*) FROM conceito').fetchone()[0])
    print('relações',t.db.execute('SELECT count(*) FROM fato').fetchone()[0])
    print('consulta canônica us',medir(lambda i:t.consultar(f'obj{i%10000} possui marcador?')))
    if v=='5':
        print('consulta aprendida us',medir(lambda i:t.consultar(f'obj{i%10000} conta com marcador?')))
        print('paráfrase us',medir(lambda i:t.expressar(f'obj{i%10000} possui marcador')))
        print('construções',t.db.execute('SELECT count(*) FROM linguagem').fetchone()[0])
    total=acertos=0
    erros=[]
    for q,r in AVALIACAO:
        if r in ('fora','desconhecida'):continue
        total+=1
        resposta=t.responder(q)
        # Uma conclusão desconhecida só conta quando a interpretação da frase existe.
        if resposta.startswith(r) and (r!='Ainda não sei.' or v=='5' and t.interpretar(q)[0]=='aprendida'):
            acertos+=1
        else:erros.append(q)
    print('avaliação sintética',acertos,'/',total)
    if v=='5':
        print('abstenções',[(q,t.interpretar(q)[0]) for q,r in AVALIACAO if r in ('fora','desconhecida')])
    t.close()
    print('disco bytes',caminho.stat().st_size)
    print('pico RSS KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
