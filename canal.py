"""Canal de entrada e saída do QUANTUM (T30a; módulo próprio desde a rodada 002).

É o único lugar do núcleo com `print` e `input`. Quem mostra ou pergunta usa `escrever` e
`perguntar`; quem abre a conversa (terminal ou janela) escolhe o canal com `usar_canal`.
Este arquivo não conhece o portão, a memória nem os modelos.
"""

import contextlib
import contextvars

# --- T30a: canal de entrada e saída ------------------------------------------
# Tudo o que o QUANTUM mostra ou pergunta passa por `escrever` e `perguntar`.
# O canal padrão é o terminal (print e input, procurados na hora da chamada:
# os testes e o avaliar_roteiro.py trocam `print` e `input`). Outra entrada
# (a interface da T30) usa outro canal, sem mudar nenhuma regra. `print` e
# `input` só podem aparecer dentro de CanalTerminal (um teste confere).


class CanalTerminal:
    """Canal do terminal: escreve com print() e pergunta com input()."""

    def escrever(self, *args, **kwargs):
        print(*args, **kwargs)

    def perguntar(self, prompt=""):
        return input(prompt)

    def descartar_pendentes(self):
        """Joga fora o que foi colado a mais no terminal e ainda não foi lido (T29).

        Evita que linhas coladas depois do `fim` de uma nota sejam lidas como o `sim` do
        portão ou como conversa. Devolve quantos caracteres foram descartados (nunca os mostra).
        """
        total = 0
        try:
            import msvcrt  # Windows
            while msvcrt.kbhit():
                msvcrt.getwch()
                total += 1
            return total
        except ImportError:
            pass
        except OSError:
            return total
        try:
            import select
            import sys
            while select.select([sys.stdin], [], [], 0)[0]:
                if not sys.stdin.read(1):
                    break
                total += 1
        except (ImportError, OSError, ValueError):
            pass
        return total


class CanalColetor:
    """Guarda o que seria mostrado numa lista; não usa print() nem input().

    Serve aos testes e à futura interface. Não há terminal para perguntar:
    `perguntar` entrega as `respostas` combinadas, uma por vez, e quando elas
    acabam levanta EOFError, que o código já trata como "sem resposta" (o
    portão recusa a ação; a análise e o registro de experiência cancelam).
    """

    def __init__(self, respostas=()):
        self.saida = []
        self.perguntas = []
        self._respostas = list(respostas)

    def escrever(self, *args, sep=" ", end="\n", **_):
        self.saida.append(sep.join(str(parte) for parte in args) + end)

    def perguntar(self, prompt=""):
        self.perguntas.append(prompt)
        if not self._respostas:
            raise EOFError("sem terminal para perguntar")
        return self._respostas.pop(0)

    def descartar_pendentes(self):
        return 0  # nada fica "colado" num canal de testes

    def texto(self):
        return "".join(self.saida)


_canal_ativo = contextvars.ContextVar("canal_quantum", default=CanalTerminal())


def escrever(*args, **kwargs):
    """Mostra uma saída pelo canal ativo (o terminal, se nenhum foi escolhido)."""
    _canal_ativo.get().escrever(*args, **kwargs)


def escrever_publico(*args, **kwargs):
    """Saída de origem pública conhecida: a única que um chamado de longe lê em voz alta (A12.1).

    Use só para texto fixo do código ou feito sem nada do Flavio. Canal que não separa a origem só escreve.
    """
    canal = _canal_ativo.get()
    getattr(canal, "escrever_publico", canal.escrever)(*args, **kwargs)


def perguntar(prompt=""):
    """Pergunta pelo canal ativo (o terminal, se nenhum foi escolhido)."""
    return _canal_ativo.get().perguntar(prompt)


@contextlib.contextmanager
def usar_canal(canal):
    """Dentro do bloco, `escrever` e `perguntar` usam este canal."""
    token = _canal_ativo.set(canal)
    try:
        yield canal
    finally:
        _canal_ativo.reset(token)
