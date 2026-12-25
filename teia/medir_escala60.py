"""Estresse de contexto lexical: muitos candidatos compartilham atributos."""
from teia60 import Teia
from time import perf_counter_ns
from statistics import median
import resource
t=Teia()
t.aprender(';'.join(f'n{i} possui marcador;n{i} possui classe{i%100}' for i in range(10000)))
t.aprender('n0 possui identificador')
for frase in ('termo possui marcador','termo possui classe0','termo possui identificador'):t.observar_termo(frase)
def grupo():
    return t.candidatos_termo('termo')
# Interseção por conjuntos Python como controle independente.
def conjuntos():
    dados=t.db.execute('SELECT lado,rel,ancora,sinal FROM contexto_termo WHERE termo=?',('termo',)).fetchall()
    candidatos=None
    for lado,r,ancora,s in dados:
        rows=t.db.execute('SELECT a FROM fato WHERE r=? AND b=? AND sinal=?',(r,ancora,s)) if lado==0 else t.db.execute('SELECT b FROM fato WHERE a=? AND r=? AND sinal=?',(ancora,r,s))
        itens={i for (i,) in rows}
        candidatos=itens if candidatos is None else candidatos & itens
    return sorted(candidatos)
# Variante que seleciona a âncora mais rara por contagem SQL e testa apenas seus candidatos.
def rara():
    dados=t.db.execute('SELECT lado,rel,ancora,sinal FROM contexto_termo WHERE termo=?',('termo',)).fetchall()
    def sql(c,contar=False):
        lado,r,ancora,s=c
        return (('SELECT count(*)' if contar else 'SELECT '+('a' if lado==0 else 'b'))+
                ' FROM fato WHERE r=? AND '+('b' if lado==0 else 'a')+'=? AND sinal=?',(r,ancora,s))
    primeira=min(dados,key=lambda c:t.db.execute(*sql(c,True)).fetchone()[0])
    candidatos=[i for (i,) in t.db.execute(*sql(primeira))]
    return sorted(i for i in candidatos if all(t.db.execute('SELECT 1 FROM fato WHERE a=? AND r=? AND b=? AND sinal=?',
                            (i,r,ancora,s) if lado==0 else (ancora,r,i,s)).fetchone() for lado,r,ancora,s in dados))
import tracemalloc
ref=[t.id('n0')]
for nome,func in [('SQL agrupado',lambda:t._agrupado('termo',3)),('adaptativo',lambda:grupo()[1]),('conjuntos',conjuntos),('âncora rara',rara)]:
    assert func()==ref
    tempos=[]
    for _ in range(5):
        inicio=perf_counter_ns()
        for j in range(30):func()
        tempos.append((perf_counter_ns()-inicio)/30/1000)
    tracemalloc.start();func();pico=tracemalloc.get_traced_memory()[1];tracemalloc.stop()
    print(nome,'us',round(median(tempos),2),'pico Python B',pico)
t.close()
