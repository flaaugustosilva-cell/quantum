"""Leitura de páginas via Jina Reader; o texto retornado é só para exibição."""

import json
import os
import re
from urllib.parse import parse_qsl, urlsplit

import httpx

from autorizacao import Ferramenta, RISCO_IRREVERSIVEL
import texto_pagina
import triagem_link
from limpeza_texto import limpar_paragrafos
from web_search import _url_http_segura

JINA_URL = "https://r.jina.ai/"
# Tempo que a Jina tem para carregar a página.
JINA_TIMEOUT = 15
# Tempo total que o QUANTUM espera pela resposta completa.
TEMPO_TOTAL_SEGUNDOS = 40
HTTPX_TIMEOUT = httpx.Timeout(TEMPO_TOTAL_SEGUNDOS, connect=10)
MAX_URL_LENGTH = 2048
MAX_RESPOSTA_BYTES = 2 * 1024 * 1024
MAX_TEXTO = 20_000
MAX_SIMULACAO_PORTAO = 2000
TAMANHO_BLOCO_BYTES = 64 * 1024
NOME_FERRAMENTA = "ler_pagina"
AVISO_ENVIO = (
    "⚠️ O link será enviado à Jina Reader (Jina AI/Elastic), "
    "que vai ler a página."
)
ERRO_LINK_SENSIVEL = (
    "Esse link parece conter uma chave ou senha; não vou enviá-lo."
)

_PARAMETROS_SENSIVEIS = (
    "key",
    "token",
    "senha",
    "password",
    "secret",
    "chave",
    "sig",
    "signature",
    "auth",
    "session",
)


def validar_link(url):
    """Retorna o link seguro ou uma mensagem; nunca transmite dados inválidos."""
    if (
        not isinstance(url, str)
        or not url
        or len(url) > MAX_URL_LENGTH
        or any(caractere.isspace() for caractere in url)
    ):
        return None, f"O link deve ter até {MAX_URL_LENGTH} caracteres, sem espaços."

    link_seguro = _url_http_segura(url)
    if link_seguro is None or link_seguro != url:
        return None, "Link inválido. Use um endereço HTTP ou HTTPS válido."

    try:
        partes = urlsplit(link_seguro)
        tem_credenciais = partes.username is not None or partes.password is not None
        tem_parametro_sensivel = any(
            trecho in nome.casefold()
            for nome, _ in parse_qsl(partes.query, keep_blank_values=True)
            for trecho in _PARAMETROS_SENSIVEIS
        )
    except ValueError:
        return None, "Link inválido. Use um endereço HTTP ou HTTPS válido."

    if tem_credenciais or tem_parametro_sensivel:
        return None, ERRO_LINK_SENSIVEL
    return link_seguro, None


def _corpo_json(url):
    return json.dumps(
        {"url": url}, ensure_ascii=False, separators=(",", ":")
    ).encode("utf-8")


def _montar_cabecalhos(url):
    corpo = _corpo_json(url)
    cabecalhos = {
        "Host": "r.jina.ai",
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Accept-Encoding": "identity",
        "Connection": "keep-alive",
        "User-Agent": "QUANTUM",
        "Content-Length": str(len(corpo)),
        "X-Robots-Txt": "QUANTUM",
        "DNT": "1",
        "X-Retain-Images": "none",
        "X-Timeout": str(JINA_TIMEOUT),
        "X-Return-Format": "text",
    }
    chave = os.environ.get("JINA_API_KEY", "").strip()
    if chave:
        if not re.fullmatch(r"[!#-&(-~]+", chave):
            return None, (
                "A configuração opcional JINA_API_KEY não é válida; "
                "nada foi enviado."
            )
        cabecalhos["Authorization"] = f"Bearer {chave}"
    return cabecalhos, None


def _simular_leitura(url):
    cabecalhos, erro = _montar_cabecalhos(url)
    if erro:
        raise ValueError(erro)
    cabecalhos_simulados = dict(cabecalhos)
    if "Authorization" in cabecalhos_simulados:
        cabecalhos_simulados["Authorization"] = "Bearer ***"
    cabecalhos_texto = ", ".join(
        f"{nome}: {valor}" for nome, valor in cabecalhos_simulados.items()
    )
    corpo = json.dumps({"url": url}, ensure_ascii=False, separators=(",", ":"))
    simulacao = (
        f"POST {JINA_URL}\n"
        f"Destino: r.jina.ai\n"
        "Link enviado: valor do campo `url` no corpo JSON abaixo\n"
        f"Cabeçalhos: {cabecalhos_texto}\n"
        f"Corpo JSON: {corpo}\n"
        f"{triagem_link.linha_simulacao(url)}"
    )
    if len(simulacao) > MAX_SIMULACAO_PORTAO:
        raise ValueError("A simulação não comporta o link completo.")
    return simulacao


def erro_simulacao_leitura(url):
    """Falha fechada se o portão não conseguir mostrar o pedido completo."""
    _, erro = _montar_cabecalhos(url)
    if erro:
        return erro
    try:
        _simular_leitura(url)
    except ValueError:
        return (
            "O link é válido, mas longo demais para o portão mostrar o pedido "
            "completo; tente um link mais curto."
        )
    return None


def ler_pagina(url):
    """Lê uma página pela Jina com limites rígidos, sem seguir redirecionamentos."""
    link, erro = validar_link(url)
    if erro:
        return {"success": False, "answer": "", "url": "", "error": erro}

    erro = erro_simulacao_leitura(link)
    if erro:
        return {"success": False, "answer": "", "url": link, "error": erro}

    cabecalhos, erro = _montar_cabecalhos(link)
    if erro:
        return {"success": False, "answer": "", "url": link, "error": erro}

    corpo = _corpo_json(link)
    recebido = bytearray()
    try:
        with httpx.stream(
            "POST",
            JINA_URL,
            content=corpo,
            headers=cabecalhos,
            timeout=HTTPX_TIMEOUT,
            follow_redirects=False,
            trust_env=False,
        ) as resposta:
            status = resposta.status_code
            if 300 <= status < 400:
                return {
                    "success": False,
                    "answer": "",
                    "url": link,
                    "error": (
                        "a Jina devolveu um redirecionamento; nada foi seguido"
                    ),
                }
            if status == 429:
                return {
                    "success": False,
                    "answer": "",
                    "url": link,
                    "error": "A Jina Reader atingiu o limite de pedidos (HTTP 429).",
                }
            if not 200 <= status < 300:
                return {
                    "success": False,
                    "answer": "",
                    "url": link,
                    "error": f"A Jina Reader respondeu com erro HTTP {status}.",
                }

            for trecho in resposta.iter_bytes(chunk_size=TAMANHO_BLOCO_BYTES):
                recebido.extend(trecho)
                if len(recebido) > MAX_RESPOSTA_BYTES:
                    return {
                        "success": False,
                        "answer": "",
                        "url": link,
                        "error": "A resposta da página passou do limite de 2 MB.",
                    }
    except httpx.TimeoutException:
        return {
            "success": False,
            "answer": "",
            "url": link,
            "error": (
                "A leitura da página demorou demais "
                f"(limite de {TEMPO_TOTAL_SEGUNDOS} segundos)."
            ),
        }
    except httpx.RequestError:
        return {
            "success": False,
            "answer": "",
            "url": link,
            "error": "Não foi possível conectar à Jina Reader.",
        }

    try:
        dados = json.loads(recebido.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return {
            "success": False,
            "answer": "",
            "url": link,
            "error": "A Jina Reader devolveu uma resposta inválida.",
        }

    dados_pagina = dados.get("data") if isinstance(dados, dict) else None
    conteudo = None
    if isinstance(dados_pagina, dict):
        for campo in ("text", "content"):
            valor = dados_pagina.get(campo)
            if isinstance(valor, str) and valor.strip():
                conteudo = valor
                break

    if conteudo is None:
        campos = []
        if isinstance(dados_pagina, dict):
            campos = [
                limpar_paragrafos(str(nome), 100)
                for nome in list(dados_pagina)[:10]
            ]
        lista_campos = ", ".join(campo for campo in campos if campo)
        detalhe = (
            f" (campos recebidos: {lista_campos})" if lista_campos else ""
        )
        return {
            "success": False,
            "answer": "",
            "url": link,
            "error": f"A Jina Reader não devolveu texto{detalhe}.",
        }

    limpo = limpar_paragrafos(
        texto_pagina.marcar_hifen_invisivel(conteudo), MAX_TEXTO + 1
    )
    cortado = len(limpo) > MAX_TEXTO
    # Arruma só o que vai à tela. Separar um cabeçalho pode somar quebras de linha.
    limpo = texto_pagina.arrumar(limpo[:MAX_TEXTO])
    if len(limpo) > MAX_TEXTO:
        cortado = True
        limpo = limpo[:MAX_TEXTO]
    if not limpo:
        return {
            "success": False,
            "answer": "",
            "url": link,
            "error": "A Jina Reader não devolveu texto (conteúdo vazio após limpeza).",
        }
    return {
        "success": True,
        "answer": limpo,
        "url": link,
        "truncated": cortado,
        "error": None,
    }


FERRAMENTA_LEITOR_PAGINAS = Ferramenta(
    nome=NOME_FERRAMENTA,
    risco=RISCO_IRREVERSIVEL,
    executar=ler_pagina,
    simular=_simular_leitura,
)
REGISTRO_LEITOR_PAGINAS = {NOME_FERRAMENTA: FERRAMENTA_LEITOR_PAGINAS}
