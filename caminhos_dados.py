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

**Âncora (item 11b2, A5 da auditoria de marco):** `dados/` e os arquivos antigos
são procurados na PASTA DO PROGRAMA (onde está este arquivo), não na pasta de onde
o programa foi aberto. Antes, rodar o `main.py` de outra pasta (pelo caminho completo) abria
memória e fatos "vazios" e gravava a auditoria em outro lugar. Quem roda da pasta
do projeto não vê diferença. `pasta_raiz()` é o único lugar que decide a âncora:
a suíte de testes (`tests/__init__.py`) a troca pela pasta atual, para cada teste
continuar usando a sua pasta temporária; o código de verdade nunca a troca.

Só importa `os` (sem modelos, rede, memória nem portão).
"""

import os

PASTA_DADOS = "dados"

# Onde está este arquivo = onde está o programa.
PASTA_PROGRAMA = os.path.dirname(os.path.abspath(__file__))

# Situação de um arquivo de dados (ver `situacao`).
EM_DADOS = "dados"
NA_RAIZ = "raiz"
NOVO = "novo"
PERSONALIZADO = "personalizado"


def pasta_do_programa():
    """A âncora de verdade: a pasta do programa, não a pasta atual."""
    return PASTA_PROGRAMA


# Só a suíte de testes troca esta função (ver o topo).
pasta_raiz = pasta_do_programa


def caminho_dados(nome):
    """Caminho padrão de um arquivo de dados: `dados/<nome>`.

    É o "marcador" do padrão; `ancorar` e `resolver_caminho` o levam à pasta do
    programa na hora de usar.
    """
    return os.path.join(PASTA_DADOS, nome)


def _pasta_dados_ancorada():
    return os.path.join(pasta_raiz(), PASTA_DADOS)


def _nome_na_raiz(caminho):
    """Nome do arquivo antigo (na raiz) se `caminho` é um padrão em `dados/`.

    Vale para o marcador (`dados/x`) e para o mesmo caminho já ancorado na pasta
    do programa. Devolve None para qualquer outro caminho (temporário, de teste).
    """
    pasta, nome = os.path.split(os.fspath(caminho))
    if not nome or not pasta:
        return None
    pasta = os.path.normcase(os.path.normpath(pasta))
    if pasta in (
        os.path.normcase(PASTA_DADOS),
        os.path.normcase(os.path.normpath(_pasta_dados_ancorada())),
    ):
        return nome
    return None


def ancorar(caminho):
    """Leva um caminho padrão de `dados/` para a pasta do programa.

    Qualquer outro caminho passa sem nenhuma alteração.
    """
    nome = _nome_na_raiz(caminho)
    if nome is None:
        return caminho
    return os.path.join(_pasta_dados_ancorada(), nome)


def resolver_caminho(caminho):
    """Caminho que deve ser usado de verdade para `caminho` (ver o topo)."""
    antigo = _nome_na_raiz(caminho)
    if antigo is None:
        return caminho
    novo = ancorar(caminho)
    if os.path.isfile(novo):
        return novo
    antigo = os.path.join(pasta_raiz(), antigo)
    if os.path.isfile(antigo):
        return antigo
    return novo


def garantir_pasta(caminho):
    """Cria a pasta `dados/` se `caminho` é um padrão dela e ela não existe.

    Não faz nada para a raiz (arquivo antigo) nem para caminhos de teste.
    Pode levantar OSError (por exemplo, se existir um ARQUIVO chamado `dados`).
    """
    if _nome_na_raiz(caminho) is not None:
        os.makedirs(_pasta_dados_ancorada(), exist_ok=True)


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
    antigo = os.path.join(pasta_raiz(), antigo)
    if os.path.isfile(ancorar(caminho_padrao)):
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
