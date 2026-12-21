"""T32 — apoio ao QUANTUM "sempre disponível" (`python janela.py --sempre`). Sem Tk.

Este módulo só reúne quatro coisas pequenas, todas testáveis sem tela:

- `conferir_ramo`: só o ramo `main` do Git inicia sozinho (D11). Lê o texto de
  `.git/HEAD`; não roda o Git.
- `pegar_trava` / `liberar_trava`: UMA instância do QUANTUM por pasta (D6). A
  trava é uma trava de 1 byte do Windows (`msvcrt.locking`) num arquivo vazio
  que já vem no Git. O arquivo só é aberto para LEITURA: o código nunca o cria,
  nem o escreve. O Windows solta a trava sozinho quando o processo termina.
- `SaidaParaJanela` e `EntradaVazia`: com `pythonw.exe` não há console; o texto
  que iria para `print` vai para a janela (só na memória, nunca para um arquivo)
  e `input()` devolve fim de arquivo, que o portão já trata como "não" (D5).
- `RelogioInatividade`: quanto tempo passou desde a última mensagem (D9, D10).

Nenhuma porta, nenhuma rede, nenhum `ctypes`, nenhum `subprocess`, nenhum
relógio que faça algo sozinho: este módulo não age, só responde quando o
chamam. Desenho: `docs/t32_sempre_disponivel.md`.
"""

import os
import threading
import time

try:  # só existe no Windows
    import msvcrt
except ImportError:  # pragma: no cover - fora do Windows
    msvcrt = None

PASTA_PROGRAMA = os.path.dirname(os.path.abspath(__file__))
ARQUIVO_TRAVA = os.path.join("ferramentas", "trava_instancia.txt")
RAMO_LIBERADO = "ref: refs/heads/main"
_PREFIXO_RAMO = "ref: refs/heads/"
_MAX_BYTES_HEAD = 200
_MAX_NOME_RAMO = 60
LIMITE_PARADO_S = 3600  # 60 minutos

# Resultados de `pegar_trava` (o segundo item da dupla).
TRAVA_OK = None
TRAVA_OCUPADA = "ocupada"
TRAVA_INDISPONIVEL = "indisponivel"

MSG_JA_ABERTO_TERMINAL = (
    "O QUANTUM já está aberto em outra janela. Feche-o (digite sair) antes de abrir outro."
)
MSG_JA_ABERTO_JANELA = (
    "O QUANTUM já está aberto: clique no botão dele na barra de tarefas."
)
MSG_SEM_TRAVA_SEMPRE = (
    "Não deu para garantir uma só instância do QUANTUM (falta a trava). Nada foi carregado."
)
MSG_SEM_TRAVA_AVISO = (
    "⚠ Não deu para garantir uma só instância do QUANTUM: não abra dois ao mesmo tempo."
)

# A trava aberta fica aqui até o fim do processo (se o arquivo fosse fechado, a trava sairia).
_trava_aberta = None
_trava_do_processo = threading.Lock()


# --- D11: só o ramo main inicia sozinho ----------------------------------------

def _limpar_nome(texto):
    """Nome de ramo seguro para mostrar: sem controle nem invisível, cortado."""
    limpo = "".join(c if (c.isprintable() and c not in "​‌‍⁠﻿") else "?"
                    for c in texto)
    if len(limpo) > _MAX_NOME_RAMO:
        limpo = limpo[:_MAX_NOME_RAMO] + "…"
    return limpo


def conferir_ramo(pasta=None):
    """(liberado, mensagem). Só `ref: refs/heads/main` libera.

    Lê `.git/HEAD` como texto (até 200 bytes). Não roda o Git. Limite aceito:
    mudança sem commit e commit local no `main` não aparecem aqui.
    """
    pasta = pasta or PASTA_PROGRAMA
    caminho = os.path.join(pasta, ".git", "HEAD")
    try:
        with open(caminho, "rb") as arquivo:
            conteudo = arquivo.read(_MAX_BYTES_HEAD + 1)
    except OSError:
        return False, "O início automático só roda no ramo main. Não deu para conferir o ramo. Nada foi carregado."
    if len(conteudo) > _MAX_BYTES_HEAD or not conteudo.strip():
        return False, "O início automático só roda no ramo main. Não deu para conferir o ramo. Nada foi carregado."
    try:
        texto = conteudo.decode("utf-8").strip()
    except UnicodeDecodeError:
        return False, "O início automático só roda no ramo main. Não deu para conferir o ramo. Nada foi carregado."
    if texto == RAMO_LIBERADO:
        return True, ""
    if texto.startswith(_PREFIXO_RAMO):
        nome = _limpar_nome(texto[len(_PREFIXO_RAMO):])
        return False, (
            "O início automático só roda no ramo main. "
            f"Ramo aberto: {nome}. Nada foi carregado."
        )
    return False, "O início automático só roda no ramo main. Não deu para conferir o ramo. Nada foi carregado."


# --- D6: uma instância só --------------------------------------------------------

def pegar_trava(pasta=None):
    """Tenta pegar a trava desta pasta. Devolve `(arquivo, motivo)`.

    - `(arquivo, None)`: pegou; a trava fica presa até `liberar_trava()` ou o fim do processo.
    - `(None, "ocupada")`: outra cópia do QUANTUM está aberta.
    - `(None, "indisponivel")`: não dá para garantir (fora do Windows, arquivo ausente...).

    O arquivo é aberto só para leitura (`"rb"`); este código nunca o cria nem o escreve.
    Uma segunda chamada no mesmo processo, sem `liberar_trava()`, devolve "ocupada".
    """
    global _trava_aberta
    pasta = pasta or PASTA_PROGRAMA
    if msvcrt is None:
        return None, TRAVA_INDISPONIVEL
    caminho = os.path.join(pasta, ARQUIVO_TRAVA)
    with _trava_do_processo:
        if _trava_aberta is not None:
            return None, TRAVA_OCUPADA
        try:
            arquivo = open(caminho, "rb")  # só leitura
        except OSError:
            return None, TRAVA_INDISPONIVEL
        try:
            msvcrt.locking(arquivo.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            arquivo.close()
            return None, TRAVA_OCUPADA
        except Exception:  # noqa: BLE001 - qualquer coisa estranha: não garante
            arquivo.close()
            return None, TRAVA_INDISPONIVEL
        _trava_aberta = arquivo
        return arquivo, TRAVA_OK


def liberar_trava():
    """Solta a trava deste processo (usado ao sair e pelos testes)."""
    global _trava_aberta
    with _trava_do_processo:
        arquivo, _trava_aberta = _trava_aberta, None
    if arquivo is None:
        return
    try:
        arquivo.seek(0)
        msvcrt.locking(arquivo.fileno(), msvcrt.LK_UNLCK, 1)
    except (OSError, ValueError, AttributeError):
        pass
    try:
        arquivo.close()
    except OSError:
        pass


# --- D5: sem console -------------------------------------------------------------

class SaidaParaJanela:
    """Parece um arquivo de texto, mas só empurra o texto para a fila da janela.

    Nunca grava em disco. Aceita qualquer coisa que o `print` mande."""

    encoding = "utf-8"
    errors = "replace"

    def __init__(self, fila):
        self._fila = fila

    def write(self, texto):
        if not isinstance(texto, str):
            texto = str(texto)
        if texto:
            self._fila.put(("texto", texto))
        return len(texto)

    def flush(self):
        return None

    def isatty(self):
        return False

    def writable(self):
        return True

    def readable(self):
        return False

    def fileno(self):
        raise OSError("sem arquivo")


class EntradaVazia:
    """`sys.stdin` do modo sem console: sempre fim de arquivo.

    `input()` levanta `EOFError`, que o portão trata como recusa e o resto do
    código como cancelamento (nunca como aprovação)."""

    encoding = "utf-8"
    errors = "replace"

    def read(self, *_):
        return ""

    def readline(self, *_):
        return ""

    def isatty(self):
        return False

    def readable(self):
        return True

    def writable(self):
        return False

    def fileno(self):
        raise OSError("sem arquivo")


def aviso_de_erro(erro_tipo):
    """Texto fixo mostrado quando algo quebra por dentro (só o TIPO do erro: a
    mensagem pode conter texto digitado)."""
    nome = getattr(erro_tipo, "__name__", None) or "Erro"
    return (
        f"⚠ Erro interno ({nome}). Reinicie o QUANTUM: digite sair e abra de novo.\n"
    )


def instalar_saida_na_janela(sys_modulo, threading_modulo, fila):
    """Troca `stdout`, `stderr` e `stdin` e o gancho de erro dos fios (D5).

    Devolve uma função que desfaz tudo (usada pelos testes). Recebe os módulos
    `sys` e `threading` como parâmetro só para os testes poderem trocar por
    falsos; o código de verdade passa os módulos reais."""
    antes = (
        sys_modulo.stdout, sys_modulo.stderr, sys_modulo.stdin,
        threading_modulo.excepthook,
    )
    saida = SaidaParaJanela(fila)
    sys_modulo.stdout = saida
    sys_modulo.stderr = saida
    sys_modulo.stdin = EntradaVazia()

    def gancho(argumentos):
        fila.put(("texto", aviso_de_erro(argumentos.exc_type)))

    threading_modulo.excepthook = gancho

    def restaurar():
        (sys_modulo.stdout, sys_modulo.stderr, sys_modulo.stdin,
         threading_modulo.excepthook) = antes

    return restaurar


# --- D9 e D10: tempo parado ------------------------------------------------------

class RelogioInatividade:
    """Quanto tempo se passou desde a última mensagem do Flavio.

    Usa a hora do relógio (`time.time`), não o `monotonic`: o `monotonic` do
    Windows pode não contar o tempo em que o notebook dormiu, e dormir é
    justamente o caso comum aqui. Relógio que andou para trás conta como
    "parado" (o lado seguro). O relógio não dispara nada: só responde quando
    perguntam."""

    def __init__(self, agora=time.time, limite_s=LIMITE_PARADO_S):
        self._agora = agora
        self._limite = limite_s
        self._ultimo = agora()
        self._trava = threading.Lock()

    def marcar(self):
        with self._trava:
            self._ultimo = self._agora()

    def parado(self):
        with self._trava:
            decorrido = self._agora() - self._ultimo
        return decorrido >= self._limite or decorrido < 0
