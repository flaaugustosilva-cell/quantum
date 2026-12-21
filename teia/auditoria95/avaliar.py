"""Da raiz: python -B -S auditoria95/avaliar.py."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

def git(*args):
    return subprocess.check_output(['git',*args])

def projetar(x):
    if isinstance(x,dict):
        return {k:projetar(v) for k,v in x.items() if k not in ('ms','p95_ms')}
    if isinstance(x,list):
        return [projetar(v) for v in x]
    return x

refs={}
for linha in git('ls-remote','--heads','origin','refs/heads/experimental/v*').decode().splitlines():
    sha,ref=linha.split()
    versao=ref.rsplit('/v',1)[-1]
    if versao.isdigit():
        refs[int(versao)]=sha
cadeia=[]
correcoes=[]
for v in range(76,95):
    ponta=refs[v]
    estado=json.loads(git('show',f'{ponta}:ESTADO_ATUAL.json'))
    assert estado['versao_concluida']==v
    for k in ('ultimo_protocolo','ultimo_candidato'):
        meta=estado[k]
        commit=meta['commit']
        if (v,k,commit)==(81,'ultimo_protocolo','efe3a815f10bb123fbbb7c9650ff7607b37ec6a6'):
            commit=git('rev-parse',estado['ultimo_candidato']['commit']+'^').decode().strip()
            assert commit=='efe3a815fb8d0481a70c9bf370977497ca02cf3f'
            correcoes.append(dict(versao=v,campo=k,registrado=meta['commit'],verificado=commit))
        assert sha256(git('show',f'{commit}:{meta["caminho"]}')).hexdigest()==meta['sha256'], (v,k)
        git('merge-base','--is-ancestor',commit,ponta)
    assert git('show',f'{ponta}:{estado["ultimo_relatorio"]}')
    cadeia.append(dict(versao=v,ponta=ponta))
reproducoes=[]
with TemporaryDirectory() as tmp:
    ambiente=dict(os.environ,PYTHONPATH='.')
    subprocess.run(['tar','-xf','-','-C',tmp],input=git('archive',refs[94]),check=True,timeout=60)
    for v in range(88,94):
        nome=f'auditoria{v}/bruto.json'
        antes=projetar(json.loads((Path(tmp)/nome).read_text()))
        r=subprocess.run(['python','-B','-S',f'auditoria{v}/avaliar.py'],cwd=tmp,env=ambiente,
                         check=True,capture_output=True,text=True,timeout=60)
        depois=projetar(json.loads((Path(tmp)/nome).read_text()))
        assert antes==depois,v
        reproducoes.append(dict(versao=v,igual=True,resumo=r.stdout))
Path('auditoria95/bruto.json').write_text(json.dumps(dict(cadeia=cadeia,correcoes=correcoes,reproducoes=reproducoes),
                                                      ensure_ascii=False,indent=2)+'\n')
print(len(cadeia),'checkpoints íntegros e',len(reproducoes),'avaliações reproduzidas')
