"""Consulta de CVE no NVD (T20a): `cve CVE-AAAA-NNNN`.

Só o código do CVE, validado por uma regex fechada, sai do computador, e só para
o NVD (NIST), num endereço fixo. O resultado é conteúdo externo, não verificado:
é limpo, limitado e só mostrado ao usuário. Não entra no prompt de nenhum modelo,
não é gravado na memória nem nos fatos e não vira "última fonte" do `analisar`.
O NVD não é um provedor de conversa e fica fora de `PROVEDORES_NUVEM`: nunca
recebe contexto, histórico, nome nem fatos.
"""

import re

import httpx

from fontes_cientificas import ErroFonte, _baixar_json, _resultado
from leitor_paginas import validar_link
from limpeza_texto import limpar_linha, limpar_paragrafos

NVD_API = "https://services.nvd.nist.gov/rest/json/cves/2.0"
NVD_PAGINA = "https://nvd.nist.gov/vuln/detail/"
NOME_SERVICO = "o NVD"
MAX_DESCRICAO = 1200  # caracteres
MAX_REFERENCIAS = 3
MAX_CWE = 3
MAX_LINK_REFERENCIA = 300

# Regex fechada: só dígitos ASCII (nunca os dígitos de outros alfabetos).
_PADRAO_CVE = re.compile(r"CVE-[0-9]{4}-[0-9]{4,7}", re.ASCII)
_PADRAO_DATA = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", re.ASCII)
_PADRAO_VETOR = re.compile(r"CVSS:[0-9]\.[0-9]/[A-Za-z0-9:/]{1,200}", re.ASCII)
_PADRAO_CWE = re.compile(r"CWE-[0-9]{1,5}|NVD-CWE-Other|NVD-CWE-noinfo", re.ASCII)
_PADRAO_STATUS = re.compile(r"[A-Za-z ]{1,40}", re.ASCII)
_SEVERIDADES = frozenset({"NONE", "LOW", "MEDIUM", "HIGH", "CRITICAL"})
# Do CVSS mais novo para o mais antigo.
_CHAVES_CVSS = ("cvssMetricV40", "cvssMetricV31", "cvssMetricV30", "cvssMetricV2")


def normalizar_codigo(texto):
    """O código CVE em maiúsculas se `texto` for exatamente um; senão, None.

    Nada além do formato `CVE-AAAA-NNNN` (4 a 7 dígitos no fim) é aceito: texto
    livre, espaços internos, parâmetros e dígitos que não sejam ASCII são
    recusados, para a consulta ser sempre o endereço fixo do NVD mais um código.
    """
    if not isinstance(texto, str):
        return None
    candidato = texto.strip().upper()
    return candidato if _PADRAO_CVE.fullmatch(candidato) else None


def _numero(valor):
    ok = isinstance(valor, (int, float)) and not isinstance(valor, bool)
    return ok and 0 <= valor <= 10


def _pontuacao(metricas):
    """Primeira pontuação CVSS válida, como (versão, nota, gravidade, vetor)."""
    if not isinstance(metricas, dict):
        return None
    for chave in _CHAVES_CVSS:
        lista = metricas.get(chave)
        if not isinstance(lista, list):
            continue
        # A nota "Primary" (a do próprio NVD) vem antes das secundárias.
        ordenada = sorted(
            lista, key=lambda i: not (isinstance(i, dict) and i.get("type") == "Primary"))
        for item in ordenada:
            dados = item.get("cvssData") if isinstance(item, dict) else None
            if not isinstance(dados, dict) or not _numero(dados.get("baseScore")):
                continue
            gravidade = dados.get("baseSeverity", item.get("baseSeverity"))
            if not isinstance(gravidade, str) or gravidade not in _SEVERIDADES:
                gravidade = None
            vetor = dados.get("vectorString")
            if not (isinstance(vetor, str) and _PADRAO_VETOR.fullmatch(vetor)):
                vetor = None
            versao = chave.replace("cvssMetricV", "")
            versao = {"40": "4.0", "31": "3.1", "30": "3.0", "2": "2.0"}[versao]
            return versao, float(dados["baseScore"]), gravidade, vetor
    return None


def _data(valor):
    if isinstance(valor, str) and _PADRAO_DATA.fullmatch(valor[:10]):
        return valor[:10]
    return None


def _descricao(cve):
    lista = cve.get("descriptions")
    if not isinstance(lista, list):
        return ""
    textos = {}
    for item in lista:
        if isinstance(item, dict) and isinstance(item.get("lang"), str) \
                and isinstance(item.get("value"), str):
            textos.setdefault(item["lang"].lower(), item["value"])
    texto = textos.get("pt") or textos.get("en") or next(iter(textos.values()), "")
    # Uma linha só: a descrição não pode imitar os campos do resumo (gravidade, links).
    return limpar_linha(texto, MAX_DESCRICAO)[:MAX_DESCRICAO].strip()


def _fraquezas(cve):
    achadas = []
    lista = cve.get("weaknesses")
    for item in lista if isinstance(lista, list) else []:
        descricoes = item.get("description") if isinstance(item, dict) else None
        for desc in descricoes if isinstance(descricoes, list) else []:
            valor = desc.get("value") if isinstance(desc, dict) else None
            if isinstance(valor, str) and _PADRAO_CWE.fullmatch(valor) \
                    and valor not in achadas:
                achadas.append(valor)
    return achadas[:MAX_CWE]


def _referencias(cve):
    links = []
    lista = cve.get("references")
    for item in lista if isinstance(lista, list) else []:
        url = item.get("url") if isinstance(item, dict) else None
        link, erro = validar_link(url)
        if not erro and len(link) <= MAX_LINK_REFERENCIA and link not in links:
            links.append(link)
        if len(links) >= MAX_REFERENCIAS:
            break
    return links


def buscar_cve(codigo, get=None):
    """Resumo de um CVE no NVD. `codigo` precisa passar em `normalizar_codigo`."""
    normalizado = normalizar_codigo(codigo)
    resultado = _resultado("nvd", normalizado or "")
    if normalizado is None:
        resultado["error"] = (
            "Código inválido. Use o formato CVE-AAAA-NNNN, por exemplo: "
            "cve CVE-2021-44228"
        )
        return resultado

    try:
        dados = _baixar_json(
            get or httpx.get, NVD_API, {"cveId": normalizado}, NOME_SERVICO
        )
    except ErroFonte as falha:
        resultado["error"] = str(falha)
        return resultado

    itens = dados.get("vulnerabilities")
    cve = None
    for item in itens if isinstance(itens, list) else []:
        candidato = item.get("cve") if isinstance(item, dict) else None
        # O CVE devolvido tem de ser o pedido: nada de resposta trocada.
        if isinstance(candidato, dict) and candidato.get("id") == normalizado:
            cve = candidato
            break
    if cve is None:
        resultado["error"] = f"O NVD não encontrou o {normalizado}."
        resultado["vazio"] = True
        return resultado

    linhas = [normalizado]
    descricao = _descricao(cve)
    if descricao:
        linhas.append(f"Descrição: {descricao}")
    nota = _pontuacao(cve.get("metrics"))
    if nota:
        versao, valor, gravidade, vetor = nota
        linha = f"Gravidade (CVSS {versao}): {valor:.1f}"
        if gravidade:
            linha += f" — {gravidade}"
        linhas.append(linha)
        if vetor:
            linhas.append(f"Vetor: {vetor}")
    else:
        linhas.append("Gravidade: o NVD ainda não publicou pontuação CVSS.")
    publicado, alterado = _data(cve.get("published")), _data(cve.get("lastModified"))
    if publicado:
        linhas.append(f"Publicado em: {publicado}")
    if alterado:
        linhas.append(f"Última alteração: {alterado}")
    status = cve.get("vulnStatus")
    if isinstance(status, str) and _PADRAO_STATUS.fullmatch(status):
        linhas.append(f"Situação no NVD: {limpar_linha(status, 40)}")
    fraquezas = _fraquezas(cve)
    if fraquezas:
        linhas.append("Tipo de fraqueza: " + ", ".join(fraquezas))
    for link in _referencias(cve):
        linhas.append(f"→ referência: {link}")

    resultado["success"] = True
    resultado["answer"] = limpar_paragrafos("\n".join(linhas), 4000)
    resultado["sources"] = [
        {"title": f"{normalizado} — NVD (NIST)", "url": NVD_PAGINA + normalizado}
    ]
    return resultado
