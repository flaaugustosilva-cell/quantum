"""Lembra se o Flavio deixou ligada a escuta do botão "Chamar pela voz".

Decisão do Flavio de 27/12/2026 (seguir a recomendação "Sim, se deixei ligado"): o QUANTUM volta a esperar
a chamada quando abre, só se ele a deixou ligada. Aqui fica UMA palavra, "ligada" ou "desligada", em
`dados/`; nunca som, fala, hora nem contagem. Na dúvida (arquivo que falta, não abre ou traz outra coisa),
vale desligada.
"""

from caminhos_dados import ancorar, caminho_dados, garantir_pasta

ARQUIVO_ESCUTA = caminho_dados("quantum_escuta.txt")
LIGADA, DESLIGADA = b"ligada", b"desligada"


def ficou_ligada():
    try:
        with open(ancorar(ARQUIVO_ESCUTA), "rb") as leitura:
            return leitura.read(len(DESLIGADA) + 1) == LIGADA
    except OSError:
        return False


def lembrar(ligada):
    """Única função que escreve; troca a palavra anterior. Devolve False se não conseguiu."""
    destino = ancorar(ARQUIVO_ESCUTA)
    try:
        garantir_pasta(destino)
        with open(destino, "wb") as saida:
            saida.write(LIGADA if ligada else DESLIGADA)
        return True
    except OSError:
        return False
