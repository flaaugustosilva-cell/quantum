"""Sentinela de sockets: bloqueia qualquer conexão tentada pela suíte."""

import sys


_tentativas = 0
_instalada = False


def _bloquear_conexao(evento, argumentos):
    global _tentativas
    if evento == "socket.connect":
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
