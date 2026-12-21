"""Registro local só de números: tempos e tokens de cada resposta do modelo local.

Soltos (BACKLOG, 13/10/2026; aprovado pelo Flavio em 06/11/2026). Cada linha tem
a versão, o dia (UTC) e até seis números que o Ollama informa. NUNCA entra aqui
pergunta, resposta, consulta, erro, modelo, provedor, nome, hash nem o
identificador de um caso: a linha não se liga a nenhuma conversa.

O gravador só acrescenta no destino fixo `dados/quantum_casos_medidas.jsonl`
(coberto pelo padrão `quantum_casos*` do `.gitignore` e da auditoria do código),
não lê o arquivo de volta, não chama modelo nem rede, pausa em 2 MiB sem apagar
nem rotacionar e recusa linha acima de 1 KiB.
"""

import datetime
import json
import math
import os

from caminhos_dados import ancorar, caminho_dados, garantir_pasta


ARQUIVO_MEDIDAS = caminho_dados("quantum_casos_medidas.jsonl")
LIMITE_ARQUIVO_BYTES = 2 * 1024 * 1024
LIMITE_LINHA_BYTES = 1024

# Campos de segundos (decimais) e de contagem (inteiros). Valem número ou None.
CAMPOS_SEGUNDOS = ("carregar_s", "contexto_s", "gerar_s", "total_s")
CAMPOS_CONTAGEM = ("contexto_tokens", "tokens")
_CAMPOS = ("versao", "data_utc") + CAMPOS_SEGUNDOS + CAMPOS_CONTAGEM

_MAX_SEGUNDOS = 86_400  # um dia: acima disso o número não é uma medição
_MAX_CONTAGEM = 10_000_000

REGISTRO_GRAVADO = "gravado"
REGISTRO_LIMITE = "limite"
REGISTRO_INVALIDO = "invalido"
REGISTRO_FALHOU = "falhou"


def _data_utc():
    return datetime.datetime.now(datetime.timezone.utc).date().isoformat()


def _numero(valor):
    return (
        not isinstance(valor, bool)
        and isinstance(valor, (int, float))
        and math.isfinite(valor)
    )


def validar_medida(medida):
    """Valida e copia uma medida com campos e faixas fechados."""
    if not isinstance(medida, dict):
        raise ValueError("Medida inválida.")
    if set(medida) != set(_CAMPOS):
        raise ValueError("Campos da medida inválidos.")
    if type(medida["versao"]) is not int or medida["versao"] != 1:
        raise ValueError("Versão da medida inválida.")
    data_utc = medida["data_utc"]
    if not isinstance(data_utc, str):
        raise ValueError("Data da medida inválida.")
    try:
        if datetime.date.fromisoformat(data_utc).isoformat() != data_utc:
            raise ValueError("Data da medida inválida.")
    except ValueError as erro:
        raise ValueError("Data da medida inválida.") from erro

    copia = {"versao": 1, "data_utc": data_utc}
    for campo in CAMPOS_SEGUNDOS:
        valor = medida[campo]
        if valor is not None:
            if not _numero(valor) or not 0 <= valor <= _MAX_SEGUNDOS:
                raise ValueError(f"Valor inválido em {campo}.")
            valor = round(float(valor), 3)
        copia[campo] = valor
    for campo in CAMPOS_CONTAGEM:
        valor = medida[campo]
        if valor is not None:
            if type(valor) is not int or not 0 <= valor <= _MAX_CONTAGEM:
                raise ValueError(f"Valor inválido em {campo}.")
        copia[campo] = valor
    if all(copia[campo] is None for campo in _CAMPOS[2:]):
        raise ValueError("Medida sem nenhum número.")
    return copia


def montar_medida(tempo_resposta, medicao):
    """Monta a medida a partir do tempo total e da medição do Ollama.

    Copia só os números conhecidos; qualquer outro campo de `medicao` é
    ignorado. Devolve None se não houver medição ou se algum valor for
    inválido (registrar é opcional e nunca atrapalha a conversa).
    """
    if not isinstance(medicao, dict):
        return None
    bruto = {
        "versao": 1,
        "data_utc": _data_utc(),
        "total_s": tempo_resposta,
    }
    for campo in CAMPOS_SEGUNDOS[:3] + CAMPOS_CONTAGEM:
        bruto[campo] = medicao.get(campo)
    # O Ollama informa contagens inteiras; aceita float inteiro (ex.: 12.0).
    for campo in CAMPOS_CONTAGEM:
        valor = bruto[campo]
        if isinstance(valor, float) and math.isfinite(valor) and valor == int(valor):
            bruto[campo] = int(valor)
    try:
        return validar_medida(bruto)
    except (TypeError, ValueError):
        return None


def registrar_medida(medida):
    """Acrescenta uma linha JSONL; consulta o tamanho, mas nunca lê o arquivo."""
    try:
        registro = validar_medida(medida)
    except (TypeError, ValueError):
        return REGISTRO_INVALIDO

    destino = ancorar(ARQUIVO_MEDIDAS)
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
