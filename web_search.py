"""Pesquisa web isolada, pela Tavily (precisa da chave TAVILY_API_KEY).

O resultado é conteúdo externo, não verificado: ele é só mostrado ao
usuário. Não entra no prompt de nenhum modelo nem é gravado na memória.

Duas coisas existem para diagnóstico (etapa verificar, só observação):
- a última resposta bruta da Tavily é guardada em `dados/tavily_ultima.json`
  (fora do Git; um arquivo só, sempre sobrescrito; nunca contém a chave);
- `relevancia.py` confere se os resultados têm relação com a consulta, e o
  resultado traz o veredito em `resultado["relevancia"]`.
"""

import json
import os
import re
import unicodedata
from datetime import datetime
from email.utils import parsedate_to_datetime
from urllib.parse import urlsplit

import httpx

from ai_engine import ErroProvedor
from caminhos_dados import ancorar, caminho_dados, garantir_pasta
from limpeza_texto import limpar_linha, limpar_paragrafos, tem_invisiveis
from relevancia import (
    avaliar_resultados,
    numeros_em_comum,
    numeros_marcantes,
    resultados_relevantes,
)

# Tavily: serviço de busca feito para assistentes de IA.
# A chave fica só na variável de ambiente, nunca no código.
TAVILY_URL = "https://api.tavily.com/search"
TAVILY_VARIAVEL_CHAVE = "TAVILY_API_KEY"
TAVILY_TIMEOUT = 20  # segundos
TAVILY_MAX_RESULTADOS = 5
TAVILY_TRECHOS_MOSTRADOS = 3  # trechos das fontes mostrados como resposta
# Caracteres por trecho (Tarefa D: era 400). O trecho aparece inteiro na tela:
# o `analisar nuvem` só envia o que foi mostrado. 3 trechos de 1000 cabem no
# limite de 4000 caracteres por fonte do `analisar` e na janela do modelo local.
TAVILY_MAX_TRECHO = 1000
MAX_CONSULTA = 400  # caracteres
# Tarefa D: consulta que pede atualidade vai como busca de NOTÍCIAS, com janela
# de tempo (a data de cada fonte aparece na tela quando a Tavily a detecta).
_PEDE_ATUALIDADE = re.compile(
    r"\b(?:atual|atuais|atualmente|hoje|agora|recente|recentes|recentemente|"
    r"ultim[oa]s?|noticias?|esta\s+semana|este\s+mes|este\s+ano|"
    r"latest|current|today|news|recent)\b"
)
_PEDE_HOJE = re.compile(r"\b(?:hoje|agora|esta\s+semana|today)\b")
# Roteiro B4 (23/10): "quem é atualmente o presidente do Brasil" ia como notícias
# do último mês e voltava 1 artigo sobre debate, sem dizer quem ocupa o cargo.
# Pergunta sobre QUEM ocupa um posto vai como busca geral (sem filtro de tempo),
# onde aparecem páginas de referência. Precisa de palavra de pergunta E de cargo
# ("quem está à frente nas pesquisas" não é cargo). "hoje"/"agora" continuam com a
# semana, e "notícias", "últimas", "recente" pedem notícia: vencem o cargo.
_PEDE_PERGUNTA = re.compile(r"\b(?:quem|qual|quais|who|which)\b")
_PEDE_CARGO = re.compile(
    r"\b(?:presidente|presidenta|governador|governadora|prefeit[oa]|ministr[oa]s?|"
    r"secretari[oa]|chanceler|primeir[oa]\s+ministr[oa]|papa|rei|rainha|senador[a]?|"
    r"deputad[oa]|ceo|reitor[a]?|governa|preside|president|minister|governor|mayor|"
    r"secretary|chancellor|pope|king|queen)\b"
)
_PEDE_NOTICIA = re.compile(
    r"\b(?:noticias?|ultim[oa]s?|recentes?|recentemente|latest|news|recent)\b"
)
JANELA_SEMANA = ("week", "notícias da última semana")
JANELA_MES = ("month", "notícias do último mês")


def filtro_de_tempo(consulta):
    """(time_range da Tavily, descrição para a tela) ou None.

    "hoje", "agora", "esta semana" -> última semana; "quem é atualmente o
    presidente..." (pergunta + cargo, sem "notícias/últimas") -> sem filtro; "atual", "recente", "notícias",
    "últimos"... -> último mês; o resto não tem filtro.
    """
    if not isinstance(consulta, str):
        return None
    decomposto = unicodedata.normalize("NFD", consulta.lower())
    texto = "".join(c for c in decomposto if unicodedata.category(c) != "Mn")
    if _PEDE_HOJE.search(texto):
        return JANELA_SEMANA
    if (_PEDE_PERGUNTA.search(texto) and _PEDE_CARGO.search(texto)
            and not _PEDE_NOTICIA.search(texto)):
        return None
    if _PEDE_ATUALIDADE.search(texto):
        return JANELA_MES
    return None


def _data_publicacao(valor):
    """'AAAA-MM-DD' a partir do `published_date` da Tavily, ou '' se não der.

    Aceita ISO ("2026-10-20T12:00:00Z") e o formato de e-mail
    ("Mon, 20 Oct 2026 12:00:00 GMT"). Qualquer outra coisa vira '' (nada
    vindo de fora aparece na tela sem passar por aqui).
    """
    if not isinstance(valor, str) or not valor.strip() or len(valor) > 64:
        return ""
    texto = valor.strip()
    try:
        return datetime.fromisoformat(texto.replace("Z", "+00:00")).date().isoformat()
    except ValueError:
        pass
    try:
        return parsedate_to_datetime(texto).date().isoformat()
    except (TypeError, ValueError, IndexError):
        return ""


# Última resposta bruta da Tavily, para conferir o que ela devolveu de fato.
ARQUIVO_RETORNO_BRUTO = caminho_dados("tavily_ultima.json")

MAX_WEB_ANSWER_LENGTH = 4000
MAX_SOURCE_COUNT = 20
MAX_SOURCE_TITLE_LENGTH = 200
MAX_SOURCE_URL_LENGTH = 2048


def _url_http_segura(url):
    """Devolve o link se for HTTP(S) válido e sem invisíveis; senão, None.

    O link nunca é "limpo" para ser aceito: limpar mudaria o endereço (o
    ZWSP some e "exa<ZWSP>mple.com" viraria "example.com"). Por isso só as
    pontas são aparadas e qualquer controle (Cc), formatação invisível (Cf)
    ou espaço dentro do link o recusa. O texto devolvido é exatamente o que
    foi validado. Limite conhecido: invisíveis fora de Cc/Cf, homóglifos e
    "usuario@" no endereço passam (ver "Depois" no BACKLOG-REFERENCIA.md).
    """
    if not isinstance(url, str) or len(url) > MAX_SOURCE_URL_LENGTH:
        return None
    limpa = url.strip()
    if tem_invisiveis(limpa):
        return None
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


def _gravar_retorno_bruto(pergunta, dados, parametros=None):
    """Guarda a última resposta bruta da Tavily (só para diagnóstico).

    Melhor esforço: qualquer falha ao gravar é ignorada e a pesquisa segue.
    A chave da Tavily nunca entra aqui (ela só vai no cabeçalho do pedido).
    Com `ARQUIVO_RETORNO_BRUTO` em None (a suíte de testes faz isso) não grava.
    """
    if not ARQUIVO_RETORNO_BRUTO:
        return
    try:
        garantir_pasta(ARQUIVO_RETORNO_BRUTO)
        registro = {
            "hora": datetime.now().astimezone().isoformat(timespec="seconds"),
            "consulta": pergunta,
            # O que foi pedido à Tavily (sem a chave, que vai só no cabeçalho).
            "parametros": parametros or {},
            "resposta_bruta": dados,
        }
        with open(ancorar(ARQUIVO_RETORNO_BRUTO), "w", encoding="utf-8") as arquivo:
            json.dump(registro, arquivo, ensure_ascii=False, indent=2)
    except (OSError, TypeError, ValueError):
        pass


def _dominio(url):
    try:
        dominio = urlsplit(url).hostname or ""
    except ValueError:
        return ""
    return dominio.removeprefix("www.")


def _dias_atras(data):
    """Para ordenar do mais novo ao mais velho; sem data fica por último."""
    try:
        return -datetime.fromisoformat(data).toordinal()
    except (TypeError, ValueError):
        return 0


def ordem_para_tela(trechos, datas, relevantes=None, quantos=TAVILY_TRECHOS_MOSTRADOS):
    """Linha 19b (D1): índices dos trechos, com os `quantos` mostrados primeiro.

    Só os trechos mostrados vão ao `analisar` e à síntese. Em vez dos 3 primeiros da
    Tavily: o 1º relevante dela (o mais ligado à consulta) e, em cada vaga seguinte, o
    relevante (`relevancia.resultados_relevantes`), de outro domínio, que não repete os
    números de um escolhido (o mesmo estudo em outro site) e mais novo, nessa ordem; o
    empate fica com a ordem da Tavily. Os escolhidos seguem a ordem da Tavily; os outros
    vêm depois (a relevância vê todos).
    """
    total = len(trechos)
    if total <= quantos:
        return list(range(total))
    relevantes = relevantes if relevantes is not None else [True] * total
    dominios = [_dominio(trecho["url"]) for trecho in trechos]
    numeros = [numeros_marcantes(trecho["texto"]) for trecho in trechos]
    escolhidos = [next((i for i in range(total) if relevantes[i]), 0)]

    def chave(i):
        return (
            not relevantes[i],
            any(dominios[i] == dominios[j] for j in escolhidos),
            any(numeros_em_comum(numeros[i], numeros[j]) for j in escolhidos),
            not datas[i],
            _dias_atras(datas[i]),
            i,
        )

    while len(escolhidos) < quantos:
        restantes = [i for i in range(total) if i not in escolhidos]
        escolhidos.append(min(restantes, key=chave))
    escolhidos.sort()
    return escolhidos + [i for i in range(total) if i not in escolhidos]


def _pesquisar_tavily(pergunta, chave, post=None, tempo=None):
    """Chama a Tavily e devolve (resposta, fontes, trechos).

    `tempo` é o `time_range` da Tavily ("week", "month") ou None. Com ele a
    busca é de notícias da janela pedida; páginas sem data detectável ficam
    (descartá-las deixou só 1 resultado na medição de 23/10). Erros viram
    ErroProvedor. A resposta bruta fica em `ARQUIVO_RETORNO_BRUTO`.
    """
    post = post or httpx.post
    parametros = {
        "query": pergunta,
        "search_depth": "basic",
        "max_results": TAVILY_MAX_RESULTADOS,
        # O resumo pronto da Tavily vem em inglês; mostramos os
        # trechos das próprias fontes, que vêm no idioma delas.
        "include_answer": False,
        # A data (estimada pela Tavily) de cada fonte aparece na tela.
        "include_published_date": True,
    }
    if tempo:
        parametros.update({
            "topic": "news",
            "time_range": tempo,
        })
    try:
        resposta_http = post(
            TAVILY_URL,
            headers={"Authorization": f"Bearer {chave}"},
            json=parametros,
            timeout=TAVILY_TIMEOUT,
            trust_env=False,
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
    _gravar_retorno_bruto(pergunta, dados, parametros)

    fontes = []
    linhas_resposta = []
    trechos = []
    datas_trechos = []
    vistos = set()
    resultados = dados.get("results")
    if not isinstance(resultados, list):
        resultados = []
    for item in resultados[:MAX_SOURCE_COUNT]:
        if not isinstance(item, dict) or len(fontes) >= TAVILY_MAX_RESULTADOS:
            continue
        titulo = item.get("title")
        titulo = (
            limpar_linha(titulo, MAX_SOURCE_TITLE_LENGTH)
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
        data = _data_publicacao(item.get("published_date"))
        if data:
            fonte["date"] = data
        fontes.append(fonte)
        conteudo = item.get("content")
        if isinstance(conteudo, str) and conteudo.strip():
            # Mesma limpeza do que aparece na tela: o que o modelo recebe
            # na `analisar` não pode ter códigos de terminal nem invisíveis.
            trecho = " ".join(
                limpar_paragrafos(conteudo, TAVILY_MAX_TRECHO * 2).split()
            )
            if not trecho:
                continue
            if len(trecho) > TAVILY_MAX_TRECHO:
                trecho = trecho[:TAVILY_MAX_TRECHO].rstrip() + "…"
            # A data fica só nas fontes (tela): o que vai ao `analisar` não muda.
            trechos.append({"titulo": titulo, "url": url, "texto": trecho})
            datas_trechos.append(data)
            linhas_resposta.append(f"- {titulo or url}: {trecho}")

    ordem = ordem_para_tela(trechos, datas_trechos, resultados_relevantes(pergunta, trechos))
    trechos = [trechos[i] for i in ordem]
    linhas_resposta = [linhas_resposta[i] for i in ordem]
    resposta = "\n".join(linhas_resposta[:TAVILY_TRECHOS_MOSTRADOS])
    resposta = limpar_paragrafos(resposta, MAX_WEB_ANSWER_LENGTH)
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
        "filtro": None,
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
        tempo = filtro_de_tempo(pergunta)
        try:
            resposta, fontes, trechos = _pesquisar_tavily(
                pergunta.strip(), chave, post, tempo=tempo[0] if tempo else None
            )
        except ErroProvedor as erro:
            resultado["error"] = str(erro) + (
                f" (Filtro usado: {tempo[1]}.)" if tempo else ""
            )
            return resultado
        resultado["success"] = True
        resultado["answer"] = resposta
        resultado["sources"] = fontes
        resultado["trechos"] = trechos
        resultado["filtro"] = tempo[1] if tempo else None
        # Portão de relevância: quem usa o resultado decide o que fazer com o
        # veredito (o QUANTUM para antes de analisar quando `ok` é False).
        ok, detalhes = avaliar_resultados(pergunta.strip(), trechos)
        resultado["relevancia"] = {"ok": ok, **detalhes}
        return resultado

    resultado["error"] = (
        f"Nenhum serviço de pesquisa web configurado. Configure a variável "
        f"{TAVILY_VARIAVEL_CHAVE} para usar a pesquisa."
    )
    return resultado
