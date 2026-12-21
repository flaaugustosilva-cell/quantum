"""Da raiz: PYTHONPATH=. python -B -S auditoria96/avaliar.py."""
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory

from teia500 import Teia
from teia860 import RegistroComSubstituicao
from teia900 import RegistroDeliberativo

ORIGENS={'v69':'a82bfb5085489dee053da10894a1b6c7f3349ad2','v73':'4bff4222a640b50faf94c8c69824ee5b90446ea9'}
LEGADO="""
import sys
if sys.argv[1]=='v69':
    from teia690 import RegistroContinuo as Registro
else:
    from teia730 import RegistroEmLotes as Registro
d=Registro(sys.argv[2])
assert d._db.execute('PRAGMA journal_mode='+sys.argv[3]).fetchone()[0]==sys.argv[3]
k=('C','a','R','b')
if sys.argv[4]=='criar':
    d.observar('P',k,1,fonte='original')
    d.observar('N',k,-1,fonte='externa')
    assert d.consultar(k).estado=='contraditória'
else:
    esperado=(1,1) if sys.argv[4]=='controle' else (0,2)
    a=d.consultar(k)
    assert (a.favoraveis,a.contrarias)==esperado
    if sys.argv[4]!='controle':
        assert d._db.execute('SELECT fonte,sinal,ativa FROM observacao69 WHERE id=?',('P2',)).fetchone()==('original',-1,1)
        assert not d.revisar('V','P',ativa=False,autor='A',motivo='controle')
assert d._db.execute('PRAGMA integrity_check').fetchone()==('ok',)
d.close()
"""
rows=[]
with TemporaryDirectory() as tmp:
    pasta=Path(tmp)
    for origem,sha in ORIGENS.items():
        checkout=pasta/origem
        checkout.mkdir()
        archive=subprocess.check_output(['git','archive',sha])
        subprocess.run(['tar','-xf','-','-C',str(checkout)],input=archive,check=True,timeout=30)
        for journal in ('delete','wal','truncate'):
            for modo in ('controle','alterado'):
                banco=pasta/f'{origem}-{journal}-{modo}.db'
                args=[sys.executable,'-B','-S','-c',LEGADO,origem,str(banco),journal]
                subprocess.run([*args,'criar'],cwd=checkout,check=True,timeout=20)
                if modo=='alterado':
                    db=RegistroComSubstituicao(banco)
                    assert db._db.execute(f'PRAGMA journal_mode={journal}').fetchone()==(journal,)
                    assert db.substituir('V','P','P2',-1,autor='A',motivo='controle')
                    assert db.consultar(('C','a','R','b')).contrarias==2
                    db.close()
                subprocess.run([*args,modo],cwd=checkout,check=True,timeout=20)
                rows.append(dict(origem=origem,journal=journal,modo=modo,integridade='ok'))
    fatos=pasta/'fatos.db'
    a=Teia(str(fatos))
    a.aprender('gato possui pelo')
    antes=a.consultar_mensagem('gato possui pelo?')['valor']
    a.close()
    registro=RegistroDeliberativo(pasta/'dedicado.db')
    registro.observar('F',('C','gato','possui','pelo'),-1,fonte='controle')
    registro.close()
    a=Teia(str(fatos))
    assert a.consultar_mensagem('gato possui pelo?')['valor']==antes==1
    assert a.db.execute('PRAGMA integrity_check').fetchone()==('ok',)
    a.close()
    assert sqlite3.connect(fatos).execute(
        "SELECT count(*) FROM sqlite_master WHERE name='observacao69'").fetchone()==(0,)
Path('auditoria96/bruto.json').write_text(json.dumps(dict(bancos=rows,fatos_v50='ok'),indent=2)+'\n')
print(len(rows),'bancos dedicados íntegros e API v50 preservada')
