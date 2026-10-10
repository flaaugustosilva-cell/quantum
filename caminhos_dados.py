"""Onde ficam os arquivos de dados pessoais do QUANTUM (T24b).

Os dados pessoais (memória, fatos, auditoria e experiências) ficam na pasta
`dados/`, ao lado do programa, fora do Git. Este módulo só decide o CAMINHO;
ele nunca lê o conteúdo dos arquivos, nunca move, nunca copia e nunca apaga.

Regra de escolha (para os caminhos padrão em `dados/`):

1. existe o arquivo em `dados/`            -> usa o de `dados/`;
2. só existe o arquivo antigo, na raiz     -> usa o antigo e o programa avisa
   (assim o QUANTUM não abre "vazio" enquanto o Flavio não copiou os arquivos);
3. não existe em nenhum lugar              -> usa `dados/` (a pasta é criada
   só quando algo vai ser gravado).

Um caminho que não é o padrão (testes, `avaliar_roteiro.py`, arquivos
temporários) passa sem nenhuma alteração: a regra acima não se aplica a ele.

Só importa `os` (sem modelos, rede, memória nem portão).
"""

import os

PASTA_DADOS = "dados"

# Situação de um arquivo de dados (ver `situacao`).
EM_DADOS = "dados"
NA_RAIZ = "raiz"
NOVO = "novo"
PERSONALIZADO = "personalizado"


def caminho_dados(nome):
    """Caminho padrão de um arquivo de dados: `dados/<nome>`."""
    return os.path.join(PASTA_DADOS, nome)


def _nome_na_raiz(caminho):
    """Nome do arquivo antigo (na raiz) se `caminho` é um padrão em `dados/`.

    Devolve None para qualquer outro caminho (absoluto, temporário, de teste).
    """
    pasta, nome = os.path.split(os.fspath(caminho))
    if nome and pasta and os.path.normpath(pasta) == PASTA_DADOS:
        return nome
    return None


def resolver_caminho(caminho):
    """Caminho que deve ser usado de verdade para `caminho` (ver o topo)."""
    antigo = _nome_na_raiz(caminho)
    if antigo is None:
        return caminho
    if os.path.isfile(caminho):
        return caminho
    if os.path.isfile(antigo):
        return antigo
    return caminho


def garantir_pasta(caminho):
    """Cria a pasta `dados/` se `caminho` é um padrão dela e ela não existe.

    Não faz nada para a raiz (arquivo antigo) nem para caminhos de teste.
    Pode levantar OSError (por exemplo, se existir um ARQUIVO chamado `dados`).
    """
    if _nome_na_raiz(caminho) is not None:
        os.makedirs(PASTA_DADOS, exist_ok=True)


def situacao(caminho_padrao):
    """Onde está o arquivo de um caminho padrão.

    Devolve `(estado, copia_antiga_ignorada)`:
    - `EM_DADOS`: usa o de `dados/`; `copia_antiga_ignorada` diz se ainda há
      uma cópia antiga na raiz (que NÃO é usada);
    - `NA_RAIZ`: só existe o antigo e é ele que está em uso;
    - `NOVO`: não existe em nenhum lugar (será criado em `dados/`);
    - `PERSONALIZADO`: não é um caminho padrão (a regra não se aplica).
    """
    antigo = _nome_na_raiz(caminho_padrao)
    if antigo is None:
        return PERSONALIZADO, False
    if os.path.isfile(caminho_padrao):
        return EM_DADOS, os.path.isfile(antigo)
    if os.path.isfile(antigo):
        return NA_RAIZ, False
    return NOVO, False


def aviso_arquivos_antigos(itens):
    """Linhas de aviso para os arquivos que estão sendo usados da raiz.

    `itens` é uma lista de `(rótulo, caminho_padrao)`. Devolve lista vazia se
    nenhum está na raiz. Só cita nomes de arquivo, nunca conteúdo.
    """
    nomes = [
        _nome_na_raiz(caminho)
        for _, caminho in itens
        if situacao(caminho)[0] == NA_RAIZ
    ]
    if not nomes:
        return []
    return [
        "⚠️ Ainda estão na pasta antiga (raiz) e são usados de lá: "
        + ", ".join(nomes) + ".",
        "   Nada foi movido nem apagado. Para passar para a pasta "
        f"{PASTA_DADOS}/, copie (não mova) cada arquivo, com backup, e "
        "confira com o comando 'status'.",
    ]


def linhas_de_localizacao(itens):
    """Uma linha por arquivo dizendo onde ele está (para o comando `status`)."""
    linhas = []
    for rotulo, caminho in itens:
        estado, copia_antiga = situacao(caminho)
        if estado == EM_DADOS:
            texto = f"{PASTA_DADOS}/"
            if copia_antiga:
                texto += " (ainda há uma cópia antiga na raiz, que não é usada)"
        elif estado == NA_RAIZ:
            texto = (
                "raiz (arquivo antigo, ainda não copiado para "
                f"{PASTA_DADOS}/)"
            )
        elif estado == NOVO:
            texto = f"ainda não existe (será criado em {PASTA_DADOS}/)"
        else:
            texto = "caminho personalizado (fora de dados/)"
        linhas.append(f"{rotulo}: {texto}")
    return linhas
