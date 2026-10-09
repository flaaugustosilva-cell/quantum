"""Pesquisa web isolada, pela Tavily (precisa da chave TAVILY_API_KEY).

O resultado é conteúdo externo, não verificado: ele é só mostrado ao
usuário. Não entra no prompt de nenhum modelo nem é gravado na memória.
"""

import os
import re
import unicodedata
from urllib.parse import urlsplit

import httpx

from ai_engine import ErroProvedor

# Tavily: serviço de busca feito para assistentes de IA.
# A chave fica só na variável de ambiente, nunca no código.
TAVILY_URL = "https://api.tavily.com/search"
TAVILY_VARIAVEL_CHAVE = "TAVILY_API_KEY"
TAVILY_TIMEOUT = 20  # segundos
TAVILY_MAX_RESULTADOS = 5
TAVILY_TRECHOS_MOSTRADOS = 3  # trechos das fontes mostrados como resposta
TAVILY_MAX_TRECHO = 400  # caracteres por trecho
MAX_CONSULTA = 400  # caracteres

MAX_WEB_ANSWER_LENGTH = 4000
MAX_SOURCE_COUNT = 20
MAX_SOURCE_TITLE_LENGTH = 200
MAX_SOURCE_URL_LENGTH = 2048


def _limpar_texto(texto, limite):
    texto = texto[:limite * 2]
    texto = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", texto)
    caracteres = []
    for caractere in texto:
        categoria = unicodedata.category(caractere)
        if categoria in {"Cc", "Cf"} and caractere not in {"\u200c", "\u200d"}:
            caracteres.append(" ")
        else:
            caracteres.append(caractere)
    return " ".join("".join(caracteres).split())[:limite]


_PADRAO_ESCAPE_TERMINAL = re.compile(
    r"\x1b\[[0-?]*[ -/]*[@-~]"  # CSI (cores, limpar tela...)
    r"|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)?"  # OSC (título, hyperlink...)
)


def _limpar_resposta(texto, limite):
    """Sanitiza a resposta web preservando parágrafos e listas."""
    texto = texto[:limite * 2]
    texto = texto.replace("\r\n", "\n").replace("\r", "\n")
    texto = texto.replace(" ", "\n").replace(" ", "\n")
    texto = _PADRAO_ESCAPE_TERMINAL.sub("", texto)

    caracteres = []
    for caractere in texto:
        categoria = unicodedata.category(caractere)
        if caractere == "\n" or caractere in {"‌", "‍"}:
            caracteres.append(caractere)
        elif categoria == "Cc":
            caracteres.append(" ")
        elif categoria == "Cf":
            continue
        else:
            caracteres.append(caractere)

    linhas = []
    for linha in "".join(caracteres).split("\n"):
        linha = " ".join(linha.split())
        if linha or (linhas and linhas[-1]):
            linhas.append(linha)
    return "\n".join(linhas).strip()[:limite]


def _url_http_segura(url):
    if not isinstance(url, str) or len(url) > MAX_SOURCE_URL_LENGTH:
        return None
    limpa = _limpar_texto(url, MAX_SOURCE_URL_LENGTH)
    try:
        partes = urlsplit(limpa)
        if (
            partes.scheme.lower() not in {"http", "https"}
            or not partes.netloc
            or not partes.hostname
            or any(caractere.isspace() for caractere in partes.netloc)
        ):
            return None
    except ValueError:
        return None
    return limpa


def _chave_tavily():
    chave = os.environ.get(TAVILY_VARIAVEL_CHAVE, "")
    return chave.strip() or None


def _chave_valida(chave):
    """Só caracteres ASCII visíveis, sem aspas (mesma regra do ai_engine).

    Uma chave colada com aspas curvas, acento ou espaço quebraria o
    cabeçalho HTTP.
    """
    return bool(re.fullmatch(r"[!#-&(-~]+", chave))


def servico_pesquisa_web():
    """Para onde a próxima pesquisa vai: 'tavily' (com chave) ou None.

    A escolha é feita antes de enviar, para o aviso ao usuário dizer o
    serviço certo. Sem chave da Tavily não há serviço de pesquisa: a
    consulta não é enviada a lugar nenhum.
    """
    return "tavily" if _chave_tavily() else None


def _erro_http_tavily(status):
    if status == 401:
        return (
            "A Tavily recusou a chave (HTTP 401). "
            f"Confira a variável {TAVILY_VARIAVEL_CHAVE}."
        )
    if status == 429:
        return (
            "Limite de pedidos por minuto da Tavily atingido (HTTP 429). "
            "Aguarde um pouco e tente de novo."
        )
    if status in (432, 433):
        return (
            f"O limite do plano da Tavily acabou (HTTP {status}). "
            "Os créditos grátis renovam todo mês."
        )
    if 500 <= status <= 599:
        return f"O servidor da Tavily está com problema (HTTP {status})."
    return f"A Tavily recusou o pedido (HTTP {status})."


def _pesquisar_tavily(pergunta, chave, post=None):
    """Chama a Tavily e devolve (resposta, fontes). Erros viram ErroProvedor."""
    post = post or httpx.post
    try:
        resposta_http = post(
            TAVILY_URL,
            headers={"Authorization": f"Bearer {chave}"},
            json={
                "query": pergunta,
                "search_depth": "basic",
                "max_results": TAVILY_MAX_RESULTADOS,
                # O resumo pronto da Tavily vem em inglês; mostramos os
                # trechos das próprias fontes, que vêm no idioma delas.
                "include_answer": False,
            },
            timeout=TAVILY_TIMEOUT,
        )
    except httpx.TimeoutException:
        raise ErroProvedor(
            f"A Tavily demorou mais de {TAVILY_TIMEOUT} segundos para responder."
        ) from None
    except httpx.HTTPError:
        # A mensagem original não é mostrada: só a nossa, sem detalhes
        # do pedido.
        raise ErroProvedor(
            "Não consegui falar com a Tavily. Confira a internet."
        ) from None

    if resposta_http.status_code != 200:
        raise ErroProvedor(_erro_http_tavily(resposta_http.status_code))

    try:
        dados = resposta_http.json()
    except ValueError:
        dados = None
    if not isinstance(dados, dict):
        raise ErroProvedor("A Tavily devolveu uma resposta inválida.")

    fontes = []
    linhas_resposta = []
    trechos = []
    vistos = set()
    resultados = dados.get("results")
    if not isinstance(resultados, list):
        resultados = []
    for item in resultados[:MAX_SOURCE_COUNT]:
        if not isinstance(item, dict) or len(fontes) >= TAVILY_MAX_RESULTADOS:
            continue
        titulo = item.get("title")
        titulo = (
            _limpar_texto(titulo, MAX_SOURCE_TITLE_LENGTH)
            if isinstance(titulo, str)
            else ""
        )
        url = _url_http_segura(item.get("url"))
        if url is None or url.casefold() in vistos:
            continue
        vistos.add(url.casefold())
        fonte = {"url": url}
        if titulo:
            fonte["title"] = titulo
        fontes.append(fonte)
        conteudo = item.get("content")
        if isinstance(conteudo, str) and conteudo.strip():
            # Mesma limpeza do que aparece na tela: o que o modelo recebe
            # na `analisar` não pode ter códigos de terminal nem invisíveis.
            trecho = " ".join(
                _limpar_resposta(conteudo, TAVILY_MAX_TRECHO * 2).split()
            )
            if not trecho:
                continue
            if len(trecho) > TAVILY_MAX_TRECHO:
                trecho = trecho[:TAVILY_MAX_TRECHO].rstrip() + "…"
            trechos.append({"titulo": titulo, "url": url, "texto": trecho})
            linhas_resposta.append(f"- {titulo or url}: {trecho}")

    resposta = "\n".join(linhas_resposta[:TAVILY_TRECHOS_MOSTRADOS])
    resposta = _limpar_resposta(resposta, MAX_WEB_ANSWER_LENGTH)
    if not resposta and fontes:
        resposta = "A Tavily não trouxe trechos; veja as fontes abaixo."
    if not resposta:
        raise ErroProvedor("A Tavily não encontrou resultados para a consulta.")
    return resposta, fontes, trechos


def pesquisar_web(engine, pergunta, servico=None, post=None):
    """Pesquisa na web e devolve um resultado serializável, sem gravar nada.

    'servico' é o serviço escolhido antes do aviso ao usuário ('tavily');
    sem ele, a escolha é feita aqui. 'post' existe para os testes.
    """
    resultado = {
        "success": False,
        "answer": "",
        "sources": [],
        "trechos": [],
        "error": None,
        "query": pergunta if isinstance(pergunta, str) else "",
        "service": None,
    }

    if not isinstance(pergunta, str) or not pergunta.strip():
        resultado["error"] = "A consulta de pesquisa deve ser um texto não vazio."
        return resultado
    if len(pergunta) > MAX_CONSULTA:
        resultado["error"] = (
            f"A consulta é longa demais (máximo de {MAX_CONSULTA} caracteres)."
        )
        return resultado

    servico = servico or servico_pesquisa_web()
    resultado["service"] = servico

    if servico == "tavily":
        chave = _chave_tavily()
        if chave is None:
            resultado["error"] = (
                f"A variável {TAVILY_VARIAVEL_CHAVE} não está configurada."
            )
            return resultado
        if not _chave_valida(chave):
            resultado["error"] = (
                f"A variável {TAVILY_VARIAVEL_CHAVE} tem caracteres inválidos "
                "(aspas, acento ou espaço no meio). Cole a chave de novo."
            )
            return resultado
        try:
            resposta, fontes, trechos = _pesquisar_tavily(
                pergunta.strip(), chave, post
            )
        except ErroProvedor as erro:
            resultado["error"] = str(erro)
            return resultado
        resultado["success"] = True
        resultado["answer"] = resposta
        resultado["sources"] = fontes
        resultado["trechos"] = trechos
        return resultado

    resultado["error"] = (
        f"Nenhum serviço de pesquisa web configurado. Configure a variável "
        f"{TAVILY_VARIAVEL_CHAVE} para usar a pesquisa."
    )
    return resultado
