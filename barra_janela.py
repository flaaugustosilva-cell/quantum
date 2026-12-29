"""A barra de título da janela na cor do tema. A auditoria exige exatamente este código (exceção fechada)."""
import ctypes
from ctypes import wintypes


def pintar(janela, fundo, texto, escura):
    """Pinta a barra de título de uma janela do Tk. Devolve False se o Windows recusar algum dos três ajustes."""
    try:
        dwmapi = ctypes.WinDLL("dwmapi")
        alca = wintypes.HWND(int(janela.wm_frame(), 16))
        feito = True
        # 20: botões claros ou escuros; 35: cor da barra; 36: cor do título. A cor vai como 0x00BBGGRR.
        for atributo, valor in ((20, int(escura)), (35, int(fundo[5:7] + fundo[3:5] + fundo[1:3], 16)),
                                (36, int(texto[5:7] + texto[3:5] + texto[1:3], 16))):
            numero = wintypes.DWORD(valor)
            resposta = dwmapi.DwmSetWindowAttribute(alca, atributo, ctypes.byref(numero), ctypes.sizeof(numero))
            feito = resposta == 0 and feito
        return feito
    except (AttributeError, OSError, ValueError):
        return False
