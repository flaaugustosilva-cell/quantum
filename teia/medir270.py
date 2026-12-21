"""Reproducible end-to-end synthetic SQLite -> CSR -> packed rounds."""
import sys,time,random,hashlib,json,tempfile,resource,statistics,platform
from pathlib import Path
from teia270 import Teia

def pico():return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024
def medir(n,nativo):
    with tempfile.TemporaryDirectory() as d:
        t=Teia(str(Path(d)/'grafo.db'))
        inicio=time.perf_counter()
        with t.db:
            t.db.execute("""WITH RECURSIVE seq(i) AS (SELECT 1 UNION ALL SELECT i+1 FROM seq WHERE i<?)
            INSERT INTO conceito SELECT i,'no'||i FROM seq""",(n,))
            # Nontrivial deterministic incoming topology: four distinct edges
            # per destination; signs alternate with offset.
            for salto,r in [(1,'influencia'),(13,'influencia'),(97,'inibe'),(211,'influencia')]:
                t.db.execute("INSERT INTO fato SELECT 1+((id-1+?)%?),?,id,1,1 FROM conceito",(salto,n,r))
        carga=time.perf_counter()-inicio
        p_carga=pico()
        inicio=time.perf_counter()
        g=t.teia_compacta()
        build=time.perf_counter()-inicio
        p_build=pico()
        inicio=time.perf_counter()
        g.habilitar_nativo(nativo)
        carregar=time.perf_counter()-inicio
        x=random.Random(260).randbytes(g.tamanho)
        if n%4:x=x[:-1]+bytes([x[-1]&((1<<(2*(n%4)))-1)])
        # identical input, identical number of rounds for all engines
        rodadas=4
        inicio=time.perf_counter()
        ref=g.propagar(x,rodadas)
        py=(time.perf_counter()-inicio)/rodadas
        tempos={}
        for threads in (1,2,4):
            # warmup, then multiple batches; use per-round median.
            assert g.propagar(x,rodadas,threads,True)==ref
            amostras=[]
            for _ in range(7):
                st=time.perf_counter()
                got=g.propagar(x,rodadas,threads,True)
                amostras.append((time.perf_counter()-st)/rodadas)
                assert got==ref
            tempos[str(threads)]={'mediana_s':statistics.median(amostras),'amostras_s':amostras}
        r={'nos':n,'arestas':g.m,'rodadas_por_amostra':rodadas,'carga_sql_s':carga,
           'snapshot_s':build,'carregar_nativo_s':carregar,'bytes_dados':g.bytes_dados,
           'bytes_estado':g.tamanho,'pico_carga_mib':p_carga,'pico_snapshot_mib':p_build,
           'pico_final_mib':pico(),'python_s_por_rodada':py,'nativo':tempos,
           'speedup_4_vs_1':tempos['1']['mediana_s']/tempos['4']['mediana_s'],
           'speedup_4_vs_python':py/tempos['4']['mediana_s'],
           'hash_resultado':hashlib.sha256(ref).hexdigest(),
           'sqlite_bytes':(Path(d)/'grafo.db').stat().st_size,
           'python':sys.version,'plataforma':platform.platform()}
        t.close()
        return r
if __name__=='__main__':
    n=int(sys.argv[1]);r=medir(n,sys.argv[2]);out=f'resultados270-{n}.json'
    with open(out,'w') as f:json.dump(r,f,indent=2)
    print(json.dumps(r,indent=2))
