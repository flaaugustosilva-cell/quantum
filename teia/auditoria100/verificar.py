"""Da raiz: python -B -S auditoria100/verificar.py."""
import hashlib
import json
from pathlib import Path
import subprocess

PASTA = Path('auditoria100')
CONGELADO = '2c7fb9ecdcb424ba15d9d031c8376f7fbef1f64b'
MAIN = '91b046f7fe74b1ef3e47dc7f27d1db3729601aa9'
CORRECAO81 = 'efe3a815fb8d0481a70c9bf370977497ca02cf3f'


def git(*args):
    return subprocess.check_output(['git', *args])


def manifesto():
    linhas = git('ls-remote', '--heads', 'origin', 'refs/heads/experimental/v*', 'refs/heads/main')
    refs = {ref: sha for sha, ref in (l.split() for l in linhas.decode().splitlines())}
    assert refs['refs/heads/main'] == MAIN
    entradas = []
    for v in range(76, 100):
        branch = f'experimental/v{v}'
        ponta = refs[f'refs/heads/{branch}']
        d = json.loads(git('show', f'{ponta}:ESTADO_ATUAL.json'))
        assert (d['branch'], d['versao_concluida']) == (branch, v)
        git('merge-base', '--is-ancestor', ponta, 'HEAD')
        artefatos = {}
        for nome in ('ultimo_protocolo', 'ultimo_candidato'):
            item = dict(d[nome])
            if v == 81 and nome == 'ultimo_protocolo':
                item['sha_transcrito_na_v81'] = item['commit']
                item['commit'] = CORRECAO81
            c, arquivo = item['commit'], item['caminho']
            assert hashlib.sha256(git('show', f'{c}:{arquivo}')).hexdigest() == item['sha256']
            git('merge-base', '--is-ancestor', c, ponta)
            artefatos[nome] = item
        arquivo = d['ultimo_relatorio']
        evidencia = git('show', f'{ponta}:{arquivo}')
        entradas.append(dict(versao=v, branch=branch, commit=ponta,
                             relatorio=arquivo, relatorio_sha256=hashlib.sha256(evidencia).hexdigest(),
                             **artefatos))
    fontes = [nome for nome in git('ls-tree', '--name-only', CONGELADO).decode().splitlines()
              if nome.endswith(('.py', '.c'))]
    for nome in fontes:
        assert Path(nome).read_bytes() == git('show', f'{CONGELADO}:{nome}')
    return dict(versao=100, entrada='teia1000.py', candidata_congelada=CONGELADO,
                main=MAIN, fontes_raiz_verificadas=len(fontes), evidencias=entradas)


if __name__ == '__main__':
    dado = manifesto()
    caminho = PASTA / 'MANIFESTO.json'
    if caminho.exists():
        assert json.loads(caminho.read_text()) == dado
    else:
        caminho.write_text(json.dumps(dado, ensure_ascii=False, indent=2) + '\n')
    print(len(dado['evidencias']), 'checkpoints,',
          dado['fontes_raiz_verificadas'], 'fontes congeladas e main verificados')
