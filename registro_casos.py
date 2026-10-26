"""Registro local de eventos de caso, com metadados estritos e sem texto livre."""

import datetime
import json
import os
import uuid

from caminhos_dados import ancorar, caminho_dados, garantir_pasta
from caso_recente import (
    ANALISE_BLOQUEADA,
    ANALISE_FEITA,
    SITUACAO_FALHOU,
    SITUACAO_IRRELEVANTE,
    SITUACAO_OK,
    TIPOS_ANALISAVEIS,
)


ARQUIVO_CASOS = caminho_dados("quantum_casos.jsonl")
LIMITE_ARQUIVO_BYTES = 2 * 1024 * 1024
LIMITE_LINHA_BYTES = 1024
LIMITE_CONTAGEM = 10000

REGISTRO_GRAVADO = "gravado"
REGISTRO_LIMITE = "limite"
REGISTRO_INVALIDO = "invalido"
REGISTRO_FALHOU = "falhou"

ETAPAS = frozenset({"consulta", "analise", "sintese"})
TESTES = frozenset({
    "pesquisar", "wikipedia", "artigos", "ler", "analisar_fonte", "sintese",
})
PROBLEMAS = frozenset({
    "nenhum", "falha_consulta", "resultado_irrelevante", "analise_bloqueada",
    "sem_evidencia",
})
HIPOTESES = frozenset({
    "pendente", "nenhuma_conferida", "presente", "nao_aplicavel",
})
RESULTADOS = frozenset({
    "ok", "irrelevante", "falhou", "bloqueado", "sem_itens_conferidos",
})
VERIFICACOES = frozenset({"aprovada", "reprovada", "bloqueada", "nao_aplicavel"})
EFEITOS = frozenset({
    "fontes_disponiveis", "analise_exibida", "sintese_exibida", "nenhum",
})

_CAMPOS = (
    "versao", "caso_id", "data_utc", "etapa", "teste", "problema", "hipotese",
    "resultado", "verificacao", "efeito", "dominios_distintos",
    "afirmacoes_conferidas", "hipoteses_conferidas", "cenarios",
)
_CAMPOS_ENUM = {
    "etapa": ETAPAS,
    "teste": TESTES,
    "problema": PROBLEMAS,
    "hipotese": HIPOTESES,
    "resultado": RESULTADOS,
    "verificacao": VERIFICACOES,
    "efeito": EFEITOS,
}
_CAMPOS_CONTAGEM = (
    "dominios_distintos", "afirmacoes_conferidas", "hipoteses_conferidas", "cenarios",
)
_TIPOS_CONSULTA = frozenset({"pesquisar", "wikipedia", "artigos", "ler"})


def validar_evento(evento):
    """Valida e copia um objeto de evento fechado, sem aceitar texto livre."""
    if not isinstance(evento, dict) or set(evento) != set(_CAMPOS):
        raise ValueError("Campos do evento inválidos.")
    if type(evento["versao"]) is not int or evento["versao"] != 1:
        raise ValueError("Versão do evento inválida.")
    caso_id = evento["caso_id"]
    if not isinstance(caso_id, str):
        raise ValueError("Identificador do caso inválido.")
    try:
        if str(uuid.UUID(caso_id)) != caso_id:
            raise ValueError("Identificador do caso inválido.")
    except (ValueError, AttributeError) as erro:
        raise ValueError("Identificador do caso inválido.") from erro

    data_utc = evento["data_utc"]
    if not isinstance(data_utc, str):
        raise ValueError("Data do evento inválida.")
    try:
        if datetime.date.fromisoformat(data_utc).isoformat() != data_utc:
            raise ValueError("Data do evento inválida.")
    except ValueError as erro:
        raise ValueError("Data do evento inválida.") from erro

    for campo, permitidos in _CAMPOS_ENUM.items():
        if not isinstance(evento[campo], str) or evento[campo] not in permitidos:
            raise ValueError(f"Valor inválido em {campo}.")
    if (
        (evento["etapa"] == "consulta" and evento["teste"] not in _TIPOS_CONSULTA)
        or (evento["etapa"] == "analise" and evento["teste"] != "analisar_fonte")
        or (evento["etapa"] == "sintese" and evento["teste"] != "sintese")
    ):
        raise ValueError("Etapa e teste incompatíveis.")
    for campo in _CAMPOS_CONTAGEM:
        valor = evento[campo]
        if type(valor) is not int or not 0 <= valor <= LIMITE_CONTAGEM:
            raise ValueError(f"Contagem inválida em {campo}.")
    if evento["dominios_distintos"] > 5:
        raise ValueError("Contagem inválida em dominios_distintos.")
    return {campo: evento[campo] for campo in _CAMPOS}


def _contagem(caso, campo):
    valor = getattr(caso, campo, 0)
    if type(valor) is not int or not 0 <= valor <= LIMITE_CONTAGEM:
        return None
    return valor


def _dominios_distintos(caso):
    dominios = getattr(caso, "dominios", ())
    if not isinstance(dominios, (tuple, list)):
        return 0
    normalizados = {
        dominio.strip().rstrip(".").casefold()
        for dominio in dominios
        if isinstance(dominio, str) and dominio.strip().isprintable()
    }
    normalizados.discard("")
    return min(len(normalizados), 5)


def montar_evento(caso, etapa):
    """Projeta somente campos permitidos do caso em uma linha de metadados.

    Consulta, motivo, domínios, hash da fonte e quaisquer textos do caso nunca
    são copiados para o evento.
    """
    if not isinstance(etapa, str) or etapa not in ETAPAS:
        return None
    caso_id = getattr(caso, "caso_id", None)
    try:
        if not isinstance(caso_id, str) or str(uuid.UUID(caso_id)) != caso_id:
            return None
    except (ValueError, AttributeError):
        return None

    tipo = getattr(caso, "tipo", None)
    situacao = getattr(caso, "situacao", None)
    analise = getattr(caso, "analise", None)

    if etapa == "consulta":
        if tipo not in _TIPOS_CONSULTA:
            return None
        if situacao == SITUACAO_OK:
            problema, hipotese, resultado = "nenhum", "pendente", "ok"
            verificacao, efeito = "aprovada", "fontes_disponiveis"
        elif situacao == SITUACAO_IRRELEVANTE:
            problema, hipotese, resultado = "resultado_irrelevante", "nao_aplicavel", "irrelevante"
            verificacao, efeito = "reprovada", "nenhum"
        elif situacao == SITUACAO_FALHOU:
            problema, hipotese, resultado = "falha_consulta", "nao_aplicavel", "falhou"
            verificacao, efeito = "reprovada", "nenhum"
        else:
            return None
        teste = tipo
        dominios_distintos = _dominios_distintos(caso)
        afirmacoes = hipoteses = cenarios = 0

    elif etapa == "analise":
        if tipo not in TIPOS_ANALISAVEIS or situacao != SITUACAO_OK:
            return None
        if analise == ANALISE_BLOQUEADA:
            problema, hipotese, resultado = "analise_bloqueada", "nao_aplicavel", "bloqueado"
            verificacao, efeito = "bloqueada", "nenhum"
            afirmacoes = hipoteses = 0
        elif analise == ANALISE_FEITA:
            afirmacoes = _contagem(caso, "afirmacoes")
            hipoteses = _contagem(caso, "hipoteses")
            if afirmacoes is None or hipoteses is None:
                return None
            sem_evidencia = afirmacoes == 0 and hipoteses == 0
            problema = "sem_evidencia" if sem_evidencia else "nenhum"
            hipotese = "presente" if hipoteses else "nenhuma_conferida"
            resultado = "sem_itens_conferidos" if sem_evidencia else "ok"
            verificacao, efeito = "aprovada", "analise_exibida"
        else:
            return None
        teste = "analisar_fonte"
        dominios_distintos = _dominios_distintos(caso)
        cenarios = 0

    else:  # síntese: Caso próprio, criado depois de a saída passar pelas checagens.
        if tipo != "sintese" or situacao != SITUACAO_OK or analise != ANALISE_FEITA:
            return None
        afirmacoes = _contagem(caso, "afirmacoes")
        cenarios = _contagem(caso, "hipoteses")
        if afirmacoes is None or cenarios is None:
            return None
        problema, hipotese, resultado = "nenhum", "nao_aplicavel", "ok"
        verificacao, efeito = "aprovada", "sintese_exibida"
        teste = "sintese"
        dominios_distintos = 0
        hipoteses = 0

    evento = {
        "versao": 1,
        "caso_id": caso_id,
        "data_utc": datetime.datetime.now(datetime.timezone.utc).date().isoformat(),
        "etapa": etapa,
        "teste": teste,
        "problema": problema,
        "hipotese": hipotese,
        "resultado": resultado,
        "verificacao": verificacao,
        "efeito": efeito,
        "dominios_distintos": dominios_distintos,
        "afirmacoes_conferidas": afirmacoes,
        "hipoteses_conferidas": hipoteses,
        "cenarios": cenarios,
    }
    return validar_evento(evento)


def registrar_evento(evento):
    """Acrescenta um evento JSONL; retorna um estado fixo, sem revelar erro local."""
    try:
        registro = validar_evento(evento)
    except (TypeError, ValueError):
        return REGISTRO_INVALIDO

    destino = ancorar(ARQUIVO_CASOS)
    try:
        garantir_pasta(destino)
        try:
            tamanho_atual = os.path.getsize(destino)
        except FileNotFoundError:
            tamanho_atual = 0
        linha = json.dumps(registro, ensure_ascii=True, separators=(",", ":")) + "\n"
        tamanho_linha = len(linha.encode("utf-8"))
        if tamanho_linha > LIMITE_LINHA_BYTES:
            return REGISTRO_INVALIDO
        if tamanho_atual + tamanho_linha > LIMITE_ARQUIVO_BYTES:
            return REGISTRO_LIMITE
        with open(destino, "a", encoding="utf-8", newline="\n") as saida:
            saida.write(linha)
        return REGISTRO_GRAVADO
    except OSError:
        return REGISTRO_FALHOU
