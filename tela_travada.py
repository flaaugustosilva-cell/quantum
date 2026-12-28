"""O Windows está com a tela travada (Win+L)?

Com a tela travada, a voz não ouve nem fala: quem está perto não pode pedir ao QUANTUM que leia a conversa.
Só procura, na lista de processos, o programa da tela de bloqueio do Windows. Não abre, não altera e não guarda nada.
"""

import os
import threading
import time

PROGRAMA = "logonui.exe"  # o Windows o mantém aberto enquanto a tela está travada
INTERVALO_S = 2.0


def procurar():
    """True se a tela de bloqueio está aberta. No Windows, sem conseguir conferir, vale como travada."""
    if os.name != "nt":
        return False
    try:
        import psutil
        return any((p.info["name"] or "").casefold() == PROGRAMA for p in psutil.process_iter(["name"]))
    except Exception:  # noqa: BLE001
        return True


class TelaTravada:
    """A resposta mais recente. A procura roda num fio à parte, para não prender a janela, e só enquanto alguém pergunta."""

    def __init__(self, procurar=procurar, relogio=time.monotonic):
        self._procurar = procurar
        self._relogio = relogio
        self._procurando = threading.Lock()
        self._valor = None
        self._quando = None

    def agora(self):
        """Sem resposta dos últimos segundos (acabou de começar, computador que dormiu), vale como travada."""
        idade = None if self._quando is None else self._relogio() - self._quando
        if (idade is None or idade >= INTERVALO_S) and self._procurando.acquire(blocking=False):
            try:
                threading.Thread(target=self._atualizar, name="tela-travada", daemon=True).start()
            except RuntimeError:
                self._procurando.release()
        return self._valor is not False or idade is None or idade > 3 * INTERVALO_S

    def _atualizar(self):
        try:
            self._valor = self._procurar()
            self._quando = self._relogio()
        finally:
            self._procurando.release()
