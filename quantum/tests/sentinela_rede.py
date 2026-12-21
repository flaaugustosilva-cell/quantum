"""Sentinela de sockets: bloqueia qualquer conexão de REDE tentada pela suíte.

Exceção única (02.2c, 19/12/2026): socket `AF_UNIX` com caminho de arquivo DENTRO da pasta temporária, que não sai
da máquina. É o canal local do guardião nos testes (no Windows o guardião usa pipe nomeado, sem socket). Outros
sockets locais (D-Bus, docker.sock, nome abstrato) continuam bloqueados.
"""

import os
import socket
import sys
import tempfile


_tentativas = 0
_instalada = False


def _unix_temporario(sock, endereco):
    if getattr(socket, "AF_UNIX", None) is None or getattr(sock, "family", None) != socket.AF_UNIX:
        return False
    if isinstance(endereco, bytes):
        endereco = os.fsdecode(endereco)
    if not isinstance(endereco, str) or not endereco or endereco.startswith("\0"):
        return False
    temporaria = os.path.realpath(tempfile.gettempdir())
    caminho = os.path.realpath(endereco)
    return caminho.startswith(temporaria + os.sep)


def _bloquear_conexao(evento, argumentos):
    global _tentativas
    if evento == "socket.connect":
        sock, endereco = argumentos
        if _unix_temporario(sock, endereco):
            return
        _tentativas += 1
        raise RuntimeError("A sentinela dos testes bloqueou uma conexão de socket.")


def instalar():
    """Instala uma trava de processo contra chamadas a `socket.connect`."""
    global _instalada
    if not _instalada:
        sys.addaudithook(_bloquear_conexao)
        _instalada = True


def tentativas_de_conexao():
    return _tentativas
