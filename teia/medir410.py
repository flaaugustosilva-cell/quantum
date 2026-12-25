"""Equivalent isolated SQLite linguistic-example storage, not v40 RAM baseline."""
import sqlite3,tempfile,json
from pathlib import Path
def medir():
    with tempfile.TemporaryDirectory() as d:
        a=sqlite3.connect(str(Path(d)/'texto'));b=sqlite3.connect(str(Path(d)/'ids'))
        a.executescript('CREATE TABLE e(v TEXT,r TEXT,a TEXT,b TEXT,PRIMARY KEY(v,r,a,b)) WITHOUT ROWID;')
        b.executescript('CREATE TABLE lex(id INTEGER PRIMARY KEY, texto TEXT UNIQUE); CREATE TABLE e(v INTEGER,r INTEGER,a INTEGER,b INTEGER,PRIMARY KEY(v,r,a,b)) WITHOUT ROWID;')
        # 128 connectors repeated over 32 distinct pairs (the v41 limits).
        rows=[(f'conector{i}','possui',f'conceitofonte{j}',f'conceitoatributo{j}') for i in range(128) for j in range(32)]
        nomes={x:i+1 for i,x in enumerate(sorted({v for row in rows for v in (row[0],row[2],row[3])}))}
        with a:a.executemany('INSERT INTO e VALUES(?,?,?,?)',rows)
        with b:
            b.executemany('INSERT INTO lex VALUES(?,?)',((i,x) for x,i in nomes.items()))
            b.executemany('INSERT INTO e VALUES(?,?,?,?)',((nomes[v],0,nomes[x],nomes[y]) for v,r,x,y in rows))
        for con in (a,b):con.execute('VACUUM');con.close()
        return {'exemplos':len(rows),'texto_bytes':(Path(d)/'texto').stat().st_size,'internado_bytes':(Path(d)/'ids').stat().st_size}
if __name__=='__main__':
    r=medir()
    with open('resultados410-armazenamento.json','w') as f:json.dump(r,f,indent=2)
    print(r)
