"""Empacota a edição privada sem dados do usuário ou dependências externas."""
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile, ZIP_DEFLATED
from catalogo import verificar, recurso, ARQUIVOS, VERSAO_MLT

PASTA = Path(__file__).resolve().parent


def montar_pacote():
    verificar()
    pacote = BytesIO()
    with ZipFile(pacote,'w',compression=ZIP_DEFLATED) as z:
        for nome in ARQUIVOS:
            z.writestr(nome,recurso(nome))
        for nome in ('__main__.py','catalogo.py','chat.py','interface.py','laboratorio.py','memoria_mlt.py'):
            z.write(PASTA/nome, nome)
    return pacote.getvalue()


if __name__ == '__main__':
    with Path(f'Quantum-MLT-{VERSAO_MLT}.zip').open('xb') as saida:
        with ZipFile(saida,'w') as z:
            z.writestr('Quantum-MLT.pyz', montar_pacote())
            inicial = (PASTA/'Iniciar-MLT.cmd').read_text().replace('-B .','-B Quantum-MLT.pyz')
            z.writestr('Iniciar-MLT.cmd',inicial.replace('\n','\r\n'))
            atualizador = (PASTA/'Atualizar-MLT.cmd').read_text()
            z.writestr('Atualizar-MLT.cmd',atualizador.replace('\n','\r\n'))
            z.write(PASTA/'LEIA-ME.md','Leia-me.txt')
