"""Catálogo local da distribuição privada. Cada alteração requer revisão no repositório."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

VERSAO_MLT = '1.0'


def cabecalho(motor):
    return f'QUANTUM   /   MLT {VERSAO_MLT}   •   motor v{motor}'


APROVADAS = (133, 134)
ARQUIVOS = {
    'teia1310.py': '98b09d4a7bd74d56cf74c8e802adb0b8968413702360fd0be03c41b4c23dd100',
    'teia1320.py': '31a85a1e6a46dc84d57bba0e9c03c519e6080bee412cfb49bc8d4653995c4ecf',
    'teia1330.py': '69ffd01da2ab538077833822e2cf314bf3a6594534ebf4e53471d9a7ea61750d',
    'teia1340.py': 'b6a3266147074b5236be925ea3ca272cb778dede96ed7e29e93f8ceacaf967d6',
    'auditoria133/pesos.json': '728badb0a40ee53d0533af6678bfbeb0778c1c8712bf247351062cffbf89dcf2',
    'auditoria134/pesos.json': '335641b8605e522fdb4ce1a085eec26d9a80ddbfc830720b19d324703fc5ffb4',
    'auditoria131/modelo.json.gz': '66eefbc20bf66b979ce2705738a38de2a40cfc9f5ed1a4d7c01f8da419b1d898',
    'chat_mlt/aula.json': '7acb114e675deadc4d439204b027cf9ef56857bc3eb587885fb40308bab67851',
}


def recurso(nome):
    if nome not in ARQUIVOS:
        raise ValueError('Recurso fora do catálogo.')
    if hasattr(__loader__, 'archive'):
        with ZipFile(__loader__.archive) as z:
            return z.read(nome)
    return (Path(__file__).resolve().parents[1] / nome).read_bytes()


def verificar():
    for nome, esperado in ARQUIVOS.items():
        bruto = recurso(nome)
        if not nome.endswith('.gz'):
            bruto = bruto.replace(b'\r\n', b'\n')
        if sha256(bruto).hexdigest()!=esperado:
            raise ValueError('Arquivo incompatível com a versão aprovada: '+nome)
