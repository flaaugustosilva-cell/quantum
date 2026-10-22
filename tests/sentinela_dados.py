"""Sentinela da pasta dados/: compara só metadados (nome, tamanho, data).

Nunca abre nem lê o conteúdo dos arquivos de dados/.
"""
import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PASTA_DADOS = RAIZ / "dados"


def fotografar(pasta=PASTA_DADOS):
    """Devolve {caminho relativo: (tamanho, data em ns)} usando só os.stat."""
    foto = {}
    if not os.path.isdir(pasta):
        return foto
    for atual, subpastas, arquivos in os.walk(pasta):
        for nome in subpastas + arquivos:
            caminho = os.path.join(atual, nome)
            info = os.stat(caminho)
            relativo = os.path.relpath(caminho, pasta)
            foto[relativo] = (info.st_size, info.st_mtime_ns)
    return foto


def diferencas(antes, depois):
    """Lista em texto o que foi criado, apagado ou alterado."""
    achados = []
    for nome in sorted(depois.keys() - antes.keys()):
        achados.append(f"criado: {nome}")
    for nome in sorted(antes.keys() - depois.keys()):
        achados.append(f"apagado: {nome}")
    for nome in sorted(antes.keys() & depois.keys()):
        if antes[nome] != depois[nome]:
            achados.append(f"alterado: {nome}")
    return achados
