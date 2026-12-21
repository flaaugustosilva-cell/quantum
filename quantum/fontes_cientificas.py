"""Fontes científicas abertas: Wikipédia em português e OpenAlex.

Grátis e sem chave. Só o termo pesquisado sai do computador. O resultado é
conteúdo externo, não verificado: ele é só mostrado ao usuário, não entra no
prompt de nenhum modelo nem é gravado na memória.
"""

import os
import re

import httpx

from leitor_paginas import validar_link
from limpeza_texto import limpar_linha, limpar_paragrafos
from web_search import MAX_SOURCE_TITLE_LENGTH, _url_http_segura

# A Wikipédia pede um User-Agent que identifique o programa.
USER_AGENT = "QUANTUM/1.0 (assistente cientifico pessoal; python-httpx)"
TIMEOUT = 15  # segundos
MAX_TERMO = 200  # caracteres
MAX_RESUMO_WIKIPEDIA = 1500  # caracteres
MAX_ARTIGOS = 5
MAX_AUTORES = 3
# Link de texto aberto maior que isso não é mostrado: a lista toda é cortada em
# 4.000 caracteres e um link cortado no meio pareceria válido.
MAX_LINK_ABERTO = 300

WIKIPEDIA_API = "https://pt.wikipedia.org/w/api.php"
OPENALEX_API = "https://api.openalex.org/works"
# Chave opcional do OpenAlex (aumenta o limite diário). Sem ela funciona.
OPENALEX_VARIAVEL_CHAVE = "OPENALEX_API_KEY"

_PADRAO_CHAVE = re.compile(r"[!#-&(-~]+")

# Únicos status de acesso aberto que o QUANTUM mostra (documentação do
# OpenAlex). Qualquer outro texto vindo do serviço é ignorado.
_STATUS_ACESSO_ABERTO = frozenset({"diamond", "gold", "green", "hybrid", "bronze"})


class ErroFonte(Exception):
    pass


def _resultado(servico, termo):
    return {
        "success": False,
        "answer": "",
        "sources": [],
        "error": None,
        "query": termo if isinstance(termo, str) else "",
        "service": servico,
        # True quando o serviço respondeu, mas não achou nada.
        "vazio": False,
        # Links de texto aberto (só o OpenAlex preenche); nunca são lidos sozinhos.
        "links_abertos": [],
    }


def _validar_termo(termo):
    if not isinstance(termo, str) or not termo.strip():
        return "Diga o que pesquisar. Exemplo: wikipedia efeito fotoelétrico"
    if len(termo) > MAX_TERMO:
        return f"O termo é longo demais (máximo de {MAX_TERMO} caracteres)."
    return None


# Acima disso a resposta é recusada sem ser lida (as fontes devolvem poucos KB por pedido).
MAX_BYTES_RESPOSTA = 2_000_000


def _baixar_json(get, url, params, nome, headers=None):
    """GET com timeout; erros viram ErroFonte com mensagem nossa."""
    cabecalhos = {"User-Agent": USER_AGENT}
    cabecalhos.update(headers or {})
    try:
        resposta = get(
            url, params=params, headers=cabecalhos, timeout=TIMEOUT, trust_env=False
        )
    except httpx.TimeoutException:
        raise ErroFonte(
            f"{nome} demorou mais de {TIMEOUT} segundos para responder."
        ) from None
    except httpx.HTTPError:
        raise ErroFonte(
            f"Não consegui falar com {nome}. Confira a internet."
        ) from None

    codigo = resposta.status_code
    if codigo == 429:
        raise ErroFonte(
            f"Limite de pedidos de {nome} atingido (HTTP 429). "
            "Aguarde um pouco e tente de novo."
        )
    if codigo != 200:
        raise ErroFonte(f"{nome} recusou o pedido (HTTP {codigo}).")
    # Resposta grande demais não é lida como JSON (limite de memória e de tempo).
    conteudo = getattr(resposta, "content", None)
    if isinstance(conteudo, (bytes, bytearray)) and len(conteudo) > MAX_BYTES_RESPOSTA:
        raise ErroFonte(f"{nome} devolveu uma resposta grande demais.")
    try:
        dados = resposta.json()
    except (ValueError, RecursionError):  # JSON aninhado demais levanta RecursionError
        dados = None
    if not isinstance(dados, dict):
        raise ErroFonte(f"{nome} devolveu uma resposta inválida.")
    return dados


def buscar_wikipedia(termo, get=None):
    """Resumo do artigo da Wikipédia em português mais próximo do termo."""
    resultado = _resultado("wikipedia", termo)
    erro = _validar_termo(termo)
    if erro:
        resultado["error"] = erro
        return resultado

    params = {
        "action": "query",
        "format": "json",
        "formatversion": "2",
        "generator": "search",
        "gsrsearch": termo.strip(),
        "gsrlimit": "1",
        "prop": "extracts|info",
        "exintro": "1",
        "explaintext": "1",
        "inprop": "url",
        "redirects": "1",
    }
    try:
        dados = _baixar_json(get or httpx.get, WIKIPEDIA_API, params, "a Wikipédia")
    except ErroFonte as falha:
        resultado["error"] = str(falha)
        return resultado

    consulta = dados.get("query")
    paginas = consulta.get("pages") if isinstance(consulta, dict) else None
    if not isinstance(paginas, list) or not paginas or not isinstance(paginas[0], dict):
        resultado["error"] = "A Wikipédia não encontrou nenhum artigo para esse termo."
        resultado["vazio"] = True
        return resultado

    pagina = paginas[0]
    titulo = pagina.get("title")
    titulo = limpar_linha(titulo, MAX_SOURCE_TITLE_LENGTH) if isinstance(titulo, str) else ""
    resumo = pagina.get("extract")
    resumo = limpar_paragrafos(resumo, MAX_RESUMO_WIKIPEDIA) if isinstance(resumo, str) else ""
    url = _url_http_segura(pagina.get("fullurl"))
    if not resumo:
        resultado["error"] = "O artigo encontrado na Wikipédia não tem resumo."
        resultado["vazio"] = True
        return resultado

    resultado["success"] = True
    resultado["answer"] = resumo
    if url or titulo:
        fonte = {"title": f"{titulo} — Wikipédia" if titulo else "Wikipédia"}
        if url:
            fonte["url"] = url
        resultado["sources"] = [fonte]
    return resultado


def _chave_openalex():
    chave = (os.environ.get(OPENALEX_VARIAVEL_CHAVE) or "").strip()
    return chave if chave and _PADRAO_CHAVE.fullmatch(chave) else None


def _acesso_aberto(item, url_principal):
    """(texto do acesso, link aberto) a partir do campo `open_access`.

    O link só é aceito se o `ler` também o aceitaria (`validar_link`: sem
    credenciais, sem parâmetro de segredo, sem invisíveis) e só quando o
    artigo está marcado como aberto. Nada é lido aqui: é só informação.
    """
    aberto = item.get("open_access")
    if not isinstance(aberto, dict) or not isinstance(aberto.get("is_oa"), bool):
        return "", None
    if not aberto["is_oa"]:
        return "acesso fechado", None
    status = aberto.get("oa_status")
    texto = "acesso aberto"
    if isinstance(status, str) and status in _STATUS_ACESSO_ABERTO:
        texto += f" ({status})"
    link, erro = validar_link(aberto.get("oa_url"))
    if erro or link == url_principal or len(link) > MAX_LINK_ABERTO:
        link = None
    return texto, link


def _descrever_artigo(item):
    titulo = item.get("display_name") or item.get("title")
    titulo = limpar_linha(titulo, MAX_SOURCE_TITLE_LENGTH) if isinstance(titulo, str) else ""
    if not titulo:
        return None, None, None

    ano = item.get("publication_year")
    ano = (
        str(ano)
        if isinstance(ano, int) and not isinstance(ano, bool) and 1000 <= ano <= 2100
        else "s/ano"
    )

    nomes = []
    autorias = item.get("authorships")
    if isinstance(autorias, list):
        for autoria in autorias:
            autor = autoria.get("author") if isinstance(autoria, dict) else None
            nome = autor.get("display_name") if isinstance(autor, dict) else None
            if isinstance(nome, str) and nome.strip():
                nomes.append(limpar_linha(nome, 80))
    autores = ", ".join(nomes[:MAX_AUTORES]) + (" et al." if len(nomes) > MAX_AUTORES else "")

    citacoes = item.get("cited_by_count")
    citado = ""
    if isinstance(citacoes, int) and not isinstance(citacoes, bool) and citacoes >= 0:
        citado = f"; citado {citacoes} {'vez' if citacoes == 1 else 'vezes'}"

    url = None
    for candidato in (
        item.get("doi"),
        (item.get("primary_location") or {}).get("landing_page_url")
        if isinstance(item.get("primary_location"), dict) else None,
        item.get("id"),
    ):
        url = _url_http_segura(candidato)
        if url:
            break
    acesso, link_aberto = _acesso_aberto(item, url)
    linha = (
        f"- {titulo} ({ano})"
        + (f" — {autores}" if autores else "")
        + citado
        + (f"; {acesso}" if acesso else "")
    )
    if link_aberto:
        linha += f"\n→ texto aberto: {link_aberto}"
    fonte = {"title": f"{titulo} ({ano})"}
    if url:
        fonte["url"] = url
    return linha, fonte, link_aberto


def buscar_artigos(termo, get=None):
    """Até 5 artigos científicos do OpenAlex sobre o termo."""
    resultado = _resultado("openalex", termo)
    erro = _validar_termo(termo)
    if erro:
        resultado["error"] = erro
        return resultado

    params = {
        "search": termo.strip(),
        "per_page": str(MAX_ARTIGOS),
        # Só campos de primeiro nível: o OpenAlex recusa "open_access.oa_url".
        "select": "id,display_name,publication_year,authorships,doi,"
                  "primary_location,cited_by_count,open_access",
    }
    cabecalhos = {}
    chave = _chave_openalex()
    if chave:
        cabecalhos["Authorization"] = f"Bearer {chave}"
    try:
        dados = _baixar_json(get or httpx.get, OPENALEX_API, params, "o OpenAlex", cabecalhos)
    except ErroFonte as falha:
        resultado["error"] = str(falha)
        return resultado

    itens = dados.get("results")
    linhas, fontes, links_abertos = [], [], []
    if isinstance(itens, list):
        for item in itens[:MAX_ARTIGOS]:
            if not isinstance(item, dict):
                continue
            linha, fonte, link_aberto = _descrever_artigo(item)
            if linha:
                linhas.append(linha)
                fontes.append(fonte)
                if link_aberto:
                    links_abertos.append(link_aberto)

    if not linhas:
        resultado["error"] = "O OpenAlex não encontrou artigos para esse termo."
        resultado["vazio"] = True
        return resultado

    resultado["success"] = True
    resultado["answer"] = limpar_paragrafos("\n".join(linhas), 4000)
    resultado["sources"] = fontes
    resultado["links_abertos"] = links_abertos
    return resultado
