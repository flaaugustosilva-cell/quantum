"""P12 (21/12/2026): mãos do QUANTUM no Windows (mouse e teclado), SÓ chamadas pela ação aprovada.

Este módulo é a única parte do QUANTUM que move o mouse ou aperta teclas. Ele não decide nada:
quem decide é o Flavio, no guardião, ação por ação (`agir_tela.py`). Cada função começa com
`porta_acao.exigir_autorizacao("acao_tela")`: fora da execução aprovada pela porta única, recusa. As três que só leem
a janela (qual está em frente, onde está e de qual programa é) também aceitam as ferramentas de `LEITURAS_DA_JANELA`;
a do programa aceita ainda `ler_botoes_tela` (etapa 1 da tela, `botoes_tela.py`).

`ctypes` aqui é uma exceção FECHADA da auditoria (R1, `auditoria_codigo._CTYPES_PERMITIDO`): só
`WinDLL("user32")` e `WinDLL("kernel32")`, e só as funções da lista. Da `kernel32` (22b) só a consulta do nome do programa
dono da janela: `OpenProcess` com 0x1000, que não lê memória, não escreve e não encerra nada. Sem gancho de teclado (nada lê o que se digita): o Esc
é conferido por `GetAsyncKeyState` só enquanto uma ação aprovada está rodando.

Etapa do ciclo: agir. Nível de autonomia: 3 (cada ação aprovada pelo Flavio; nunca delegável).
"""

import time

import porta_acao
from botoes_tela import NOME_LER

NOME_FERRAMENTA = "acao_tela"
# Ferramentas que só leem qual janela está em frente e onde ela está: não alcançam mouse, teclas nem o Esc.
NOME_ESCOLHER = "escolher_janela_tela"
NOME_CAPTURAR = "capturar_janela_tela"
LEITURAS_DA_JANELA = (NOME_ESCOLHER, NOME_CAPTURAR)

VK_ESC = 0x1B
VK_SHIFT = 0x10
# Só teclas sem efeito de sistema: nada de Win, Alt, Ctrl (Alt+F4, Win+R, Ctrl+W ficam fora da v1).
TECLAS = {
    "enter": 0x0D, "tab": 0x09, "backspace": 0x08, "espaco": 0x20,
    "esquerda": 0x25, "cima": 0x26, "direita": 0x27, "baixo": 0x28,
    "home": 0x24, "end": 0x23, "pageup": 0x21, "pagedown": 0x22,
}
_KEYUP = 0x0002
_MOUSE_ESQ_DESCE = 0x0002
_MOUSE_ESQ_SOBE = 0x0004
PAUSA_TECLA_S = 0.03


class Cancelada(Exception):
    """O Flavio apertou Esc no meio da ação (ou a janela mudou): o resto não é feito."""


def _bibliotecas():
    import ctypes
    from ctypes import wintypes
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    # Pixels físicos, iguais aos da captura do Pillow (com escala 125%/150% o clique não se desloca).
    user32.SetProcessDPIAware()
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    return ctypes, wintypes, user32, kernel32


class EntradaWindows:
    """Implementação real (só Windows). Os testes usam uma entrada falsa com os mesmos métodos."""

    def janela_em_frente(self):
        """(identificador, título) da janela em primeiro plano. Só leitura."""
        porta_acao.exigir_autorizacao(NOME_FERRAMENTA, *LEITURAS_DA_JANELA)
        ctypes, wintypes, user32, kernel32 = _bibliotecas()
        janela = user32.GetForegroundWindow()
        texto = ctypes.create_unicode_buffer(256)
        user32.GetWindowTextW(janela, texto, 256)
        return int(janela or 0), texto.value

    def retangulo(self, janela):
        """(esquerda, topo, direita, baixo) da ÁREA INTERNA da janela (sem a barra de título e seus botões)."""
        porta_acao.exigir_autorizacao(NOME_FERRAMENTA, *LEITURAS_DA_JANELA)
        ctypes, wintypes, user32, kernel32 = _bibliotecas()
        caixa = wintypes.RECT()
        canto = wintypes.POINT()
        if not user32.GetClientRect(janela, ctypes.byref(caixa)) or not user32.ClientToScreen(janela, ctypes.byref(canto)):
            return None
        return canto.x, canto.y, canto.x + caixa.right, canto.y + caixa.bottom

    def programa_da_janela(self, janela):
        """{"programa", "processo", "classe"} do dono da janela, ou None se algo não pôde ser lido. Só leitura.

        Só o NOME do arquivo sai daqui: o caminho do programa pode trazer o nome da conta."""
        porta_acao.exigir_autorizacao(NOME_FERRAMENTA, NOME_LER, *LEITURAS_DA_JANELA)
        ctypes, wintypes, user32, kernel32 = _bibliotecas()
        classe = ctypes.create_unicode_buffer(257)
        numero = wintypes.DWORD(0)
        if not user32.GetClassNameW(janela, classe, 257):
            return None
        if not user32.GetWindowThreadProcessId(janela, ctypes.byref(numero)) or not numero.value:
            return None
        processo = kernel32.OpenProcess(0x1000, False, numero.value)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not processo:
            return None
        try:
            caminho = ctypes.create_unicode_buffer(32768)
            tamanho = wintypes.DWORD(32768)
            if not kernel32.QueryFullProcessImageNameW(wintypes.HANDLE(processo), 0, caminho, ctypes.byref(tamanho)):
                return None
            programa = caminho.value.replace("/", "\\").rsplit("\\", 1)[-1]
        finally:
            kernel32.CloseHandle(wintypes.HANDLE(processo))
        if not programa:
            return None
        return {"programa": programa, "processo": int(numero.value), "classe": classe.value}

    def esc_apertado(self):
        porta_acao.exigir_autorizacao(NOME_FERRAMENTA)
        ctypes, wintypes, user32, kernel32 = _bibliotecas()
        return bool(user32.GetAsyncKeyState(VK_ESC) & 0x8001)

    def clicar(self, x, y):
        porta_acao.exigir_autorizacao(NOME_FERRAMENTA)
        ctypes, wintypes, user32, kernel32 = _bibliotecas()
        user32.SetCursorPos(int(x), int(y))
        time.sleep(0.05)
        user32.mouse_event(_MOUSE_ESQ_DESCE, 0, 0, 0, 0)
        user32.mouse_event(_MOUSE_ESQ_SOBE, 0, 0, 0, 0)

    def codigo_da_letra(self, letra):
        """(vk, shift) para digitar a letra no teclado atual, ou None se precisa de acento/AltGr."""
        porta_acao.exigir_autorizacao(NOME_FERRAMENTA)
        ctypes, wintypes, user32, kernel32 = _bibliotecas()
        valor = user32.VkKeyScanW(ord(letra))
        if valor == -1 or valor & 0xFFFF == 0xFFFF:
            return None
        vk, estado = valor & 0xFF, (valor >> 8) & 0xFF
        if estado & ~0x01:  # Ctrl/Alt/AltGr: fora da v1
            return None
        return vk, bool(estado & 0x01)

    def apertar(self, vk, shift=False):
        porta_acao.exigir_autorizacao(NOME_FERRAMENTA)
        ctypes, wintypes, user32, kernel32 = _bibliotecas()
        if shift:
            user32.keybd_event(VK_SHIFT, 0, 0, 0)
        user32.keybd_event(vk, 0, 0, 0)
        user32.keybd_event(vk, 0, _KEYUP, 0)
        if shift:
            user32.keybd_event(VK_SHIFT, 0, _KEYUP, 0)
        time.sleep(PAUSA_TECLA_S)
