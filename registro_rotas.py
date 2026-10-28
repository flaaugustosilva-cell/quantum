"""Registro local de rotas concluídas e correções humanas, sem texto livre."""

import datetime
import json
import os
import uuid

from caminhos_dados import ancorar, caminho_dados, garantir_pasta


ARQUIVO_ROTAS = caminho_dados("quantum_casos_rotas.jsonl")
LIMITE_ARQUIVO_BYTES = 2 * 1024 * 1024
LIMITE_LINHA_BYTES = 1024

ROTAS = frozenset({"local_rapido", "local_inteligente", "nuvem_automatica"})
VERIFICACOES = frozenset({
    "ok", "problemas", "inconclusivo", "indisponivel",
    "resposta_invalida", "nao_verificada",
})
_CAMPOS_EVENTO = {
    "desfecho": (
        "versao", "caso_id", "data_utc", "evento", "rota_proposta",
        "rota_usada", "verificacao",
    ),
    "correcao": (
        "versao", "caso_id", "data_utc", "evento", "rota_corrigida",
    ),
}

REGISTRO_GRAVADO = "gravado"
REGISTRO_LIMITE = "limite"
REGISTRO_INVALIDO = "invalido"
REGISTRO_FALHOU = "falhou"


def novo_caso_id():
    """Cria um identificador aleatório que não depende do conteúdo da conversa."""
    return str(uuid.uuid4())


def _id_valido(caso_id):
    if not isinstance(caso_id, str):
        return False
    try:
        return str(uuid.UUID(caso_id)) == caso_id
    except (ValueError, AttributeError):
        return False


def _data_utc():
    return datetime.datetime.now(datetime.timezone.utc).date().isoformat()


def validar_evento(evento):
    """Valida e copia um evento com campos e valores fechados."""
    if not isinstance(evento, dict):
        raise ValueError("Evento inválido.")
    tipo = evento.get("evento")
    if not isinstance(tipo, str) or tipo not in _CAMPOS_EVENTO:
        raise ValueError("Tipo de evento inválido.")
    campos = _CAMPOS_EVENTO[tipo]
    if set(evento) != set(campos):
        raise ValueError("Campos do evento inválidos.")
    if type(evento["versao"]) is not int or evento["versao"] != 1:
        raise ValueError("Versão do evento inválida.")
    if not _id_valido(evento["caso_id"]):
        raise ValueError("Identificador do caso inválido.")

    data_utc = evento["data_utc"]
    if not isinstance(data_utc, str):
        raise ValueError("Data do evento inválida.")
    try:
        if datetime.date.fromisoformat(data_utc).isoformat() != data_utc:
            raise ValueError("Data do evento inválida.")
    except ValueError as erro:
        raise ValueError("Data do evento inválida.") from erro

    if tipo == "desfecho":
        for campo in ("rota_proposta", "rota_usada"):
            if not isinstance(evento[campo], str) or evento[campo] not in ROTAS:
                raise ValueError(f"Rota inválida em {campo}.")
        if (
            not isinstance(evento["verificacao"], str)
            or evento["verificacao"] not in VERIFICACOES
        ):
            raise ValueError("Estado de verificação inválido.")
    elif (
        not isinstance(evento["rota_corrigida"], str)
        or evento["rota_corrigida"] not in ROTAS
    ):
        raise ValueError("Rota corrigida inválida.")

    return {campo: evento[campo] for campo in campos}


def montar_evento_desfecho(caso_id, rota_proposta, rota_usada, verificacao):
    """Monta o evento final da resposta sem copiar seu texto ou diagnóstico."""
    return validar_evento({
        "versao": 1,
        "caso_id": caso_id,
        "data_utc": _data_utc(),
        "evento": "desfecho",
        "rota_proposta": rota_proposta,
        "rota_usada": rota_usada,
        "verificacao": verificacao,
    })


def montar_evento_correcao(caso_id, rota_corrigida):
    """Monta uma correção humana fechada, ligada ao UUID da resposta."""
    return validar_evento({
        "versao": 1,
        "caso_id": caso_id,
        "data_utc": _data_utc(),
        "evento": "correcao",
        "rota_corrigida": rota_corrigida,
    })


def registrar_evento(evento):
    """Acrescenta JSONL; consulta o tamanho, mas nunca lê o arquivo de dados."""
    try:
        registro = validar_evento(evento)
    except (TypeError, ValueError):
        return REGISTRO_INVALIDO

    destino = ancorar(ARQUIVO_ROTAS)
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
