"""Da raiz: PYTHONPATH=. python -B -S auditoria97/avaliar.py."""
import json
import os
from pathlib import Path
import selectors
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory

from teia860 import RegistroComSubstituicao

CHAVE=('C','a','R','b')
FILHO = """
import sys
from teia860 import RegistroComSubstituicao
d=RegistroComSubstituicao(sys.argv[1])
d._db.execute('PRAGMA synchronous=FULL')
def bloquear():
    print('pronto',flush=True)
    sys.stdin.read(1)
    return 0
if sys.argv[3]=='antes':
    d._db.create_function('bloquear',0,bloquear)
    d._db.execute('CREATE TEMP TRIGGER pausa BEFORE UPDATE ON apoio69 BEGIN SELECT bloquear(); END')
if sys.argv[2]=='lote':
    d.observar_lote([('N',('C','a','R','b'),-1,'G'),('P2',('C','a','R','b'),1,'H')])
else:
    d.substituir('V','P','N',-1,autor='A',motivo='M')
if sys.argv[3]=='depois':
    bloquear()
d.close()
"""


def ensaio(path,journal,op,momento):
    inicial=RegistroComSubstituicao(path)
    assert inicial._db.execute(f'PRAGMA journal_mode={journal}').fetchone()==(journal,)
    inicial.observar('P',CHAVE,1,fonte='F')
    inicial.close()
    leitor=RegistroComSubstituicao(path) if journal=='wal' else None
    if leitor:
        leitor._db.execute('BEGIN')
        assert leitor.consultar(CHAVE).estado=='sustentada'
    args=[sys.executable,'-B','-S','-c',FILHO,str(path),op,momento]
    with subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                          text=True,env=dict(os.environ,PYTHONPATH='.')) as filho:
        try:
            with selectors.DefaultSelector() as seletor:
                seletor.register(filho.stdout,selectors.EVENT_READ)
                assert seletor.select(15), (journal,op,momento)
                linha=filho.stdout.readline()
                assert linha.strip()=='pronto', linha
            if leitor:
                assert leitor.consultar(CHAVE).estado=='sustentada'
        finally:
            filho.kill()
            filho.communicate(timeout=15)
    if leitor:
        assert leitor.consultar(CHAVE).estado=='sustentada'
        leitor._db.rollback()
        leitor.close()
    db=RegistroComSubstituicao(path)
    a=db.consultar(CHAVE)
    esperado=(1,0) if momento=='antes' else (2,1) if op=='lote' else (0,1)
    assert (a.favoraveis,a.contrarias)==esperado
    assert db._db.execute('PRAGMA integrity_check').fetchone()==('ok',)
    historico=db._db.execute('SELECT count(*) FROM substituicao86').fetchone()[0]
    assert historico==int(op=='substituicao' and momento=='depois')
    if op=='lote':
        assert db.observar_lote([('N',CHAVE,-1,'G'),('P2',CHAVE,1,'H')])==(momento=='antes',)*2
    else:
        assert db.substituir('V','P','N',-1,autor='A',motivo='M')==(momento=='antes')
    db.close()
    return dict(journal=journal,operacao=op,momento=momento,contagens=esperado,historico=historico)


linhas=[]
with TemporaryDirectory() as tmp:
    for i in range(3):
        for j in ('delete','wal'):
            for op in ('lote','substituicao'):
                for m in ('antes','depois'):
                    linhas.append(ensaio(Path(tmp)/f'{i}-{j}-{op}-{m}.db',j,op,m))
Path('auditoria97/bruto.json').write_text(json.dumps(linhas,indent=2)+'\n')
print(len(linhas),'recuperações verificadas')
