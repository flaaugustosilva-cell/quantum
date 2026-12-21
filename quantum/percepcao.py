"""Percepção do computador, somente leitura (T13).

`estado_sistema()` mostra CPU, RAM, disco, os processos que mais usam RAM e as
portas em escuta (T20c: só estado LISTEN; endereço, porta e nome do processo).
É a primeira ferramenta real do portão de autorização (risco 'leitura').

Regras:
- Usa a biblioteca psutil; não executa comandos nem programas.
- Nunca lê a linha de comando dos processos (pode ter segredos).
- As portas vêm do sistema operacional (psutil), sem enviar nada pela rede: não
  conecta, não varre e não testa nenhuma porta.
- A saída é DADO, não comando: JSON com limite de tamanho e origem="sistema".
  Nada daqui entra no prompt de um modelo, na memória nem vai a uma nuvem.
"""

import json
import os

import psutil

from autorizacao import RISCO_LEITURA, Ferramenta
from limpeza_texto import limpar_linha

NOME_FERRAMENTA = "estado_sistema"
ORIGEM = "sistema"

MAX_PROCESSOS = 20
PADRAO_PROCESSOS = 5
MAX_TAMANHO_JSON = 4000
MAX_TAMANHO_NOME = 60
MAX_PORTAS = 30
_MB = 1024 * 1024


class ErroPercepcao(Exception):
    """Falha ao ler o estado do computador (mensagem clara, sem detalhes internos)."""


def _nome_limpo(nome):
    """Nome de processo sem códigos de controle (escapes do terminal)."""
    return limpar_linha(str(nome or "?"), MAX_TAMANHO_NOME) or "?"


def _mb(valor):
    return round(valor / _MB, 1)


def _eh_ollama(nome):
    return str(nome or "").casefold().startswith("ollama")


def _pasta_do_projeto():
    return os.path.dirname(os.path.abspath(__file__))


def _portas_em_escuta():
    """Portas em estado LISTEN: {"permissao", "total", "lista"}.

    `lista` tem endereço, porta, pid e nome do processo (nunca a linha de
    comando), sem repetições e em ordem de porta. Se o sistema negar o acesso,
    `permissao` é False e a lista fica vazia.
    """
    try:
        conexoes = psutil.net_connections(kind="inet")
    except RuntimeError as erro:
        # A API do Windows pode falhar sem informar a causa. Não inferir
        # ausência de portas nem atribuir a falha a uma falta de permissão.
        if str(erro) not in ("GetExtendedTcpTable failed", "GetExtendedUdpTable failed"):
            raise
        return {"permissao": None, "total": None, "lista": []}
    except (psutil.AccessDenied, PermissionError):
        return {"permissao": False, "total": 0, "lista": []}
    except (psutil.Error, OSError, ValueError, AttributeError) as erro:
        raise ErroPercepcao(
            f"Não consegui ler as portas em escuta ({type(erro).__name__})."
        ) from None

    vistas = set()
    nomes = {}
    portas = []
    for conexao in conexoes:
        if conexao.status != psutil.CONN_LISTEN or not conexao.laddr:
            continue
        endereco, porta = conexao.laddr[0], conexao.laddr[1]
        chave = (endereco, porta, conexao.pid)
        if chave in vistas:
            continue
        vistas.add(chave)
        pid = conexao.pid
        if pid not in nomes:
            try:
                nomes[pid] = psutil.Process(pid).name() if pid else None
            except (psutil.Error, OSError, ValueError):
                nomes[pid] = None  # sem permissão ou o processo já acabou
        portas.append({
            "endereco": limpar_linha(str(endereco), MAX_TAMANHO_NOME) or "?",
            "porta": int(porta),
            "pid": pid,
            "nome": _nome_limpo(nomes[pid]) if nomes[pid] else "?",
        })
    portas.sort(key=lambda item: (item["porta"], item["endereco"]))
    return {"permissao": True, "total": len(portas), "lista": portas[:MAX_PORTAS]}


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

    portas = _portas_em_escuta()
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
        "portas": portas,
    }


def estado_sistema_json(n_processos=PADRAO_PROCESSOS):
    """O estado como texto JSON, nunca maior que MAX_TAMANHO_JSON caracteres."""
    estado = estado_sistema(n_processos)
    while True:
        texto = json.dumps(estado, ensure_ascii=False, separators=(",", ":"))
        lista_portas = estado["portas"]["lista"]
        if len(texto) <= MAX_TAMANHO_JSON or not (estado["processos"] or lista_portas):
            break
        if lista_portas:
            estado["portas"]["lista"] = lista_portas[:-1]
        else:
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
