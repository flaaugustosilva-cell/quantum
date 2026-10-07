"""Percepção do computador, somente leitura (T13).

`estado_sistema()` mostra CPU, RAM, disco e os processos que mais usam RAM.
É a primeira ferramenta real do portão de autorização (risco 'leitura').

Regras:
- Usa a biblioteca psutil; não executa comandos nem programas.
- Nunca lê a linha de comando dos processos (pode ter segredos).
- A saída é DADO, não comando: JSON com limite de tamanho e origem="sistema".
  Nada daqui entra no prompt de um modelo, na memória nem vai a uma nuvem.
"""

import json
import os
import unicodedata

import psutil

from autorizacao import RISCO_LEITURA, Ferramenta

NOME_FERRAMENTA = "estado_sistema"
ORIGEM = "sistema"

MAX_PROCESSOS = 20
PADRAO_PROCESSOS = 5
MAX_TAMANHO_JSON = 4000
MAX_TAMANHO_NOME = 60
_MB = 1024 * 1024


class ErroPercepcao(Exception):
    """Falha ao ler o estado do computador (mensagem clara, sem detalhes internos)."""


def _nome_limpo(nome):
    """Nome de processo sem códigos de controle (escapes do terminal)."""
    texto = "".join(
        " " if unicodedata.category(c) in {"Cc", "Cf"} else c
        for c in str(nome or "?")[: MAX_TAMANHO_NOME * 2]
    )
    texto = " ".join(texto.split()) or "?"
    return texto[:MAX_TAMANHO_NOME]


def _mb(valor):
    return round(valor / _MB, 1)


def _eh_ollama(nome):
    return str(nome or "").casefold().startswith("ollama")


def _pasta_do_projeto():
    return os.path.dirname(os.path.abspath(__file__))


def estado_sistema(n_processos=PADRAO_PROCESSOS):
    """Devolve um dict com o estado do computador (sem linha de comando)."""
    try:
        n = int(n_processos)
    except (TypeError, ValueError):
        n = PADRAO_PROCESSOS
    n = max(1, min(n, MAX_PROCESSOS))

    try:
        memoria = psutil.virtual_memory()
        disco = psutil.disk_usage(_pasta_do_projeto())
        cpu = psutil.cpu_percent(interval=0.3)
        lidos = []
        # Só 'pid', 'name' e 'memory_info': 'cmdline' nunca é pedido.
        for processo in psutil.process_iter(["pid", "name", "memory_info"]):
            info = processo.info
            memoria_processo = info.get("memory_info")
            if memoria_processo is None:  # sem permissão para ler este processo
                continue
            lidos.append((info.get("pid"), info.get("name"), memoria_processo.rss))
    except (psutil.Error, OSError, ValueError, AttributeError) as erro:
        raise ErroPercepcao(
            f"Não consegui ler o estado do computador ({type(erro).__name__})."
        ) from None

    lidos.sort(key=lambda item: item[2], reverse=True)
    ollama = [item for item in lidos if _eh_ollama(item[1])]
    return {
        "origem": ORIGEM,
        "cpu_percent": round(float(cpu), 1),
        "ram": {
            "total_mb": _mb(memoria.total),
            "usada_mb": _mb(memoria.total - memoria.available),
            "livre_mb": _mb(memoria.available),
            "percent": round(float(memoria.percent), 1),
        },
        "disco": {
            "total_gb": round(disco.total / _MB / 1024, 1),
            "usado_gb": round(disco.used / _MB / 1024, 1),
            "livre_gb": round(disco.free / _MB / 1024, 1),
            "percent": round(float(disco.percent), 1),
        },
        "processos": [
            {"nome": _nome_limpo(nome), "pid": pid, "ram_mb": _mb(rss)}
            for pid, nome, rss in lidos[:n]
        ],
        "ollama": {
            "presente": bool(ollama),
            "processos": len(ollama),
            "ram_mb": _mb(sum(item[2] for item in ollama)),
        },
    }


def estado_sistema_json(n_processos=PADRAO_PROCESSOS):
    """O estado como texto JSON, nunca maior que MAX_TAMANHO_JSON caracteres."""
    estado = estado_sistema(n_processos)
    while True:
        texto = json.dumps(estado, ensure_ascii=False, separators=(",", ":"))
        if len(texto) <= MAX_TAMANHO_JSON or not estado["processos"]:
            break
        estado["processos"] = estado["processos"][:-1]
        estado["cortado"] = True
    return texto


# A ferramenta que o main registra no portão (risco fixo: leitura).
FERRAMENTA_ESTADO_SISTEMA = Ferramenta(
    nome=NOME_FERRAMENTA,
    risco=RISCO_LEITURA,
    executar=estado_sistema_json,
)
REGISTRO_PERCEPCAO = {NOME_FERRAMENTA: FERRAMENTA_ESTADO_SISTEMA}
