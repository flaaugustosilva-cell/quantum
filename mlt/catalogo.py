"""Catálogo local da distribuição privada. Cada alteração requer revisão no repositório."""
from hashlib import sha256
from pathlib import Path


VERSAO_MLT = '1.0'


def cabecalho(motor):
    return f'QUANTUM   /   MLT {VERSAO_MLT}   |   motor v{motor}'


APROVADAS = (133, 134)
ARQUIVOS = {
    'auditoria133/pesos.json': '728badb0a40ee53d0533af6678bfbeb0778c1c8712bf247351062cffbf89dcf2',
    'auditoria134/pesos.json': '335641b8605e522fdb4ce1a085eec26d9a80ddbfc830720b19d324703fc5ffb4',
    'auditoria131/modelo.json.gz': '66eefbc20bf66b979ce2705738a38de2a40cfc9f5ed1a4d7c01f8da419b1d898',
    'aula.json': '7acb114e675deadc4d439204b027cf9ef56857bc3eb587885fb40308bab67851',
}


def recurso(nome):
    if nome not in ARQUIVOS:
        raise ValueError('Recurso fora do catálogo.')
    pasta = Path(__file__).resolve().parent
    origem = pasta if nome=='aula.json' else pasta.parent / 'teia'
    bruto = (origem / nome).read_bytes()
    if not nome.endswith('.gz'):
        bruto = bruto.replace(b'\r\n', b'\n')
    if sha256(bruto).hexdigest()!=ARQUIVOS[nome]:
        raise ValueError('Recurso incompatível com o MLT: '+nome)
    return bruto
