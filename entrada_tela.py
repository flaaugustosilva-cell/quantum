"""P12 (21/12/2026): mãos do QUANTUM no Windows (mouse e teclado), SÓ chamadas pela ação aprovada.

Este módulo é a única parte do QUANTUM que move o mouse ou aperta teclas. Ele não decide nada:
quem decide é o Flavio, no guardião, ação por ação (`agir_tela.py`). Cada função começa com
`porta_acao.exigir_autorizacao("acao_tela")`: fora da execução aprovada pela porta única, recusa.
A exceção é `usar_pixels_reais`, que só acerta a nitidez da janela: não lê, não move e não aperta nada. As três que só leem
a janela (qual está em frente, onde está e de qual programa é) também aceitam as ferramentas de `LEITURAS_DA_JANELA`;
a do programa aceita ainda `ler_botoes_tela` (etapa 1 da tela, `botoes_tela.py`).

`ctypes` aqui é uma exceção FECHADA da auditoria (R1, `auditoria_codigo._CTYPES_PERMITIDO`): só
`WinDLL("user32")` e `WinDLL("kernel32")`, e só as funções da lista. Da `kernel32` (22b) só a consulta do nome do programa
dono da janela: `OpenProcess` com 0x1000, que não lê memória, não escreve e não encerra nada. Sem gancho de teclado (nada lê o que se digita): o Esc
é conferido por `GetAsyncKeyState` só enquanto uma ação aprovada está rodando.

Etapa do ciclo: agir. Nível de autonomia: 3 (cada ação aprovada pelo Flavio; nunca delegável).
"""

import struct
import time

import porta_acao
from botoes_tela import NOME_ABRIR, NOME_BARRA, NOME_LER

NOME_FERRAMENTA = "acao_tela"
NOME_TAREFA = "tarefa_tela"  # etapa 3 da tela: a lista de ações aprovada uma vez (`tarefa_tela.py`)
# Ferramentas que só leem qual janela está em frente e onde ela está: não alcançam mouse, teclas nem o Esc.
NOME_ESCOLHER = "escolher_janela_tela"
NOME_CAPTURAR = "capturar_janela_tela"
LEITURAS_DA_JANELA = (NOME_ESCOLHER, NOME_CAPTURAR)
CLASSE_DA_BARRA = "Shell_TrayWnd"  # a barra de tarefas do Windows

VK_ESC = 0x1B
VK_SHIFT = 0x10
# Só teclas sem efeito de sistema: nada de Win, Alt, Ctrl (Alt+F4, Win+R, Ctrl+W ficam fora da v1).
TECLAS = {
    "enter": 0x0D, "tab": 0x09, "backspace": 0x08, "espaco": 0x20,
    "esquerda": 0x25, "cima": 0x26, "direita": 0x27, "baixo": 0x28,
    "home": 0x24, "end": 0x23, "pageup": 0x21, "pagedown": 0x22,
}
_KEYUP = 0x0002
_LETRA = 0x0004  # KEYEVENTF_UNICODE: a letra vai pronta, com acento, sem passar por atalho de teclado
_DONA, _PROXIMA, _RAIZ = 4, 2, 2  # GetWindow: quem abriu a janela, a de baixo; GetAncestor: a janela inteira
MAX_JANELAS = 2000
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


def usar_pixels_reais():
    """Rodada 004: só declara que este programa desenha em pixels reais (o pedido já feito em `_bibliotecas`).

    Não lê a tela, não move o mouse e não aperta teclas; por isso não passa pela porta. A janela chama antes de
    abrir, porque o Windows só aceita o pedido antes da primeira janela."""
    ctypes, wintypes, user32, kernel32 = _bibliotecas()


class EntradaWindows:
    """Implementação real (só Windows). Os testes usam uma entrada falsa com os mesmos métodos."""

    def janela_em_frente(self):
        """(identificador, título) da janela em primeiro plano. Só leitura."""
        porta_acao.exigir_autorizacao(NOME_FERRAMENTA, NOME_TAREFA, NOME_ABRIR, *LEITURAS_DA_JANELA)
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
        porta_acao.exigir_autorizacao(NOME_FERRAMENTA, NOME_TAREFA, NOME_ABRIR, NOME_BARRA, NOME_LER, *LEITURAS_DA_JANELA)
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
        porta_acao.exigir_autorizacao(NOME_FERRAMENTA, NOME_TAREFA, NOME_ABRIR)
        ctypes, wintypes, user32, kernel32 = _bibliotecas()
        return bool(user32.GetAsyncKeyState(VK_ESC) & 0x8001)

    def clicar(self, x, y, conferir=None):
        """`conferir` roda com o mouse já no ponto, logo antes de apertar: se levantar erro, não há clique."""
        porta_acao.exigir_autorizacao(NOME_FERRAMENTA, NOME_TAREFA, NOME_ABRIR)
        ctypes, wintypes, user32, kernel32 = _bibliotecas()
        user32.SetCursorPos(int(x), int(y))
        time.sleep(0.05)
        if conferir is not None:
            conferir()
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
        porta_acao.exigir_autorizacao(NOME_FERRAMENTA, NOME_TAREFA)
        ctypes, wintypes, user32, kernel32 = _bibliotecas()
        if shift:
            user32.keybd_event(VK_SHIFT, 0, 0, 0)
        user32.keybd_event(vk, 0, 0, 0)
        user32.keybd_event(vk, 0, _KEYUP, 0)
        if shift:
            user32.keybd_event(VK_SHIFT, 0, _KEYUP, 0)
        time.sleep(PAUSA_TECLA_S)

    # -- só para a tarefa aprovada (etapa 3) -----------------------------------------------------------
    def escrever_letra(self, letra):
        """Digita uma letra qualquer, com acento. Nunca vira atalho: não é tecla, é a letra pronta."""
        porta_acao.exigir_autorizacao(NOME_TAREFA)
        ctypes, wintypes, user32, kernel32 = _bibliotecas()
        eventos, unidades = b"", letra.encode("utf-16-le")
        for sinal in (_LETRA, _LETRA | _KEYUP):
            for i in range(0, len(unidades), 2):
                codigo = int.from_bytes(unidades[i:i + 2], "little")
                eventos += struct.pack("<IIHHIIIQQ", 1, 0, 0, codigo, sinal, 0, 0, 0, 0)  # INPUT de teclado, 40 bytes
        quantos = len(eventos) // 40
        if user32.SendInput(quantos, ctypes.create_string_buffer(eventos, len(eventos)), 40) != quantos:
            raise Cancelada("O Windows não aceitou a digitação nessa janela.")
        time.sleep(PAUSA_TECLA_S)

    def janelas_abertas_por(self, janela):
        """Janelas visíveis que a escolhida abriu (menus, diálogos), a de cima primeiro. Só leitura."""
        porta_acao.exigir_autorizacao(NOME_TAREFA, NOME_LER)
        ctypes, wintypes, user32, kernel32 = _bibliotecas()
        achadas, atual = [], user32.GetTopWindow(None)
        for _ in range(MAX_JANELAS):
            if not atual:
                break
            if atual != janela and user32.IsWindowVisible(atual):
                dona = atual
                for _ in range(10):
                    dona = user32.GetWindow(dona, _DONA)
                    if not dona or dona == janela:
                        break
                if dona == janela:
                    achadas.append(int(atual))
            atual = user32.GetWindow(atual, _PROXIMA)
        return achadas

    def janela_no_ponto(self, x, y):
        """A janela inteira que receberia um clique nesse ponto. Só leitura."""
        porta_acao.exigir_autorizacao(NOME_TAREFA, NOME_ABRIR)
        ctypes, wintypes, user32, kernel32 = _bibliotecas()
        return int(user32.GetAncestor(user32.WindowFromPoint(wintypes.POINT(int(x), int(y))), _RAIZ) or 0)

    # -- só para abrir programas pela barra de tarefas (etapa 5) ---------------------------------------
    def barra_de_tarefas(self):
        """A janela da barra de tarefas, ou 0. Só leitura."""
        porta_acao.exigir_autorizacao(NOME_ABRIR, NOME_BARRA)
        ctypes, wintypes, user32, kernel32 = _bibliotecas()
        classe, atual = ctypes.create_unicode_buffer(257), user32.GetTopWindow(None)
        for _ in range(MAX_JANELAS):
            if not atual:
                break
            if user32.GetClassNameW(atual, classe, 257) and classe.value == CLASSE_DA_BARRA:
                return int(atual)
            atual = user32.GetWindow(atual, _PROXIMA)
        return 0

    def janelas_com_titulo(self):
        """[(identificador, título)] das janelas visíveis que têm título: diz se a que apareceu é nova. Só leitura."""
        porta_acao.exigir_autorizacao(NOME_ABRIR)
        ctypes, wintypes, user32, kernel32 = _bibliotecas()
        achadas, texto, atual = [], ctypes.create_unicode_buffer(256), user32.GetTopWindow(None)
        for _ in range(MAX_JANELAS):
            if not atual:
                break
            if user32.IsWindowVisible(atual) and user32.GetWindowTextW(atual, texto, 256) and texto.value.strip():
                achadas.append((int(atual), texto.value))
            atual = user32.GetWindow(atual, _PROXIMA)
        return achadas
