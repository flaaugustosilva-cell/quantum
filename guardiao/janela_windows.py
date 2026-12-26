"""Janela de botões do guardião no Windows (24/12/2026): desenha e lê o mouse. Quem decide é `botoes.py`.

Etapa do ciclo: agir. Nível de autonomia: não muda. Terceiro e último módulo autorizado a usar `ctypes` (lista fechada em
`auditoria_codigo._CTYPES_PERMITIDO`): só cria, desenha e lê a PRÓPRIA janela. Não aperta tecla nem mouse, não lê o teclado,
não põe gancho e não mexe na janela de outro programa.

Por que não usar botões prontos do Windows (nem `tkinter`): um botão pronto pode ser "apertado" por uma mensagem de outro
programa, sem mouse nenhum. Aqui os botões são só desenho, e cada clique é conferido, na hora em que sai da fila, com
`GetCurrentInputMessageSource`, a função do Windows que diz de onde o clique veio:
- "mao": mouse ou touchpad de verdade. Exceção que o Windows não distingue: programa instalado com permissão especial de
  acessibilidade (UIAccess: assinado e dentro de Arquivos de Programas, o que exige administrador), como o teclado virtual;
- "toque": tela de toque ou caneta; não autoriza, porque há funções do Windows que simulam toque;
- "programa": simulado (`SendInput`, `mouse_event`), como fazem o `agir` e os programas que controlam a tela;
- "sistema" ou "desconhecida": o resto, inclusive mensagem forjada (`PostMessage`). Não autoriza.
"""

import os

from guardiao.botoes import ErroJanela

_ORIGENS = {1: "mao", 2: "programa", 4: "sistema"}
_APARELHOS = (2, 16)                             # mouse e touchpad
_LARGURA, _ALTURA, _LETRA = 760, 600, 15         # em 96 dpi
_WM_PAINT, _WM_TIMER, _WM_COMMAND, _WM_SYSCOMMAND, _WM_NCLBUTTONDOWN = 0x0F, 0x113, 0x111, 0x112, 0xA1
_WM_MOVE, _WM_DESCE, _WM_SOBE, _WM_DUPLO, _WM_RODA = 0x200, 0x201, 0x202, 0x203, 0x20A
_ESPERA_GUARDAR = 7      # voltas do relógio da janela, de 0,1 s
_FUNDO, _TEXTO, _BRANCO, _APAGADO = 0xFFFFFF, 0x382018, 0xFFFFFF, 0xC8C4C0      # 0xBBGGRR
_CORES = {"autoriza": 0x3C6E1B, "recusa": 0x5A504A, "freio": 0x1E26B3, "comum": 0x8A4A2B}


def disponivel():
    return os.name == "nt"


def _bibliotecas():
    import ctypes
    from ctypes import wintypes
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    gdi32 = ctypes.WinDLL("gdi32", use_last_error=True)
    # Identificadores têm 64 bits: sem isto o Python cortaria pela metade.
    user32.CreateWindowExW.restype = wintypes.HANDLE
    user32.WindowFromPoint.restype = wintypes.HANDLE
    user32.BeginPaint.restype = wintypes.HANDLE
    user32.GetDC.restype = wintypes.HANDLE
    gdi32.CreateFontW.restype = wintypes.HANDLE
    gdi32.CreateSolidBrush.restype = wintypes.HANDLE
    gdi32.CreateCompatibleDC.restype = wintypes.HANDLE
    gdi32.CreateCompatibleBitmap.restype = wintypes.HANDLE
    gdi32.SelectObject.restype = wintypes.HANDLE
    return ctypes, wintypes, user32, gdi32


def _com_sinal(valor):
    valor &= 0xFFFF
    return valor - 0x10000 if valor & 0x8000 else valor


class JanelaWindows:
    def __init__(self):
        self._janela = None
        self._fonte = self._fonte_botao = None
        self._letra = (8, 16)
        self._suja = False
        self._roda = 0
        self._guardar_em = None          # voltas que faltam para esconder de novo
        self._guardar = False            # foi o pedido que trouxe a janela: depois da resposta, ela some

    # ------------------------------------------------------------------ abrir e fechar
    def abrir(self, titulo):
        ctypes, wintypes, user32, gdi32 = _bibliotecas()
        user32.SetProcessDPIAware()
        tela = wintypes.HANDLE(user32.GetDC(None))
        dpi = gdi32.GetDeviceCaps(tela, 90) or 96
        user32.ReleaseDC(None, tela)

        def px(n):
            return n * dpi // 96
        largura = min(px(_LARGURA), user32.GetSystemMetrics(0) - px(20))
        altura = min(px(_ALTURA), user32.GetSystemMetrics(1) - px(80))
        # Classe pronta "#32770" (janela de diálogo): dispensa função de janela própria. Borda fixa, com minimizar e fechar.
        janela = user32.CreateWindowExW(0, "#32770", titulo, 0x00CA0000, px(40), px(30), largura, altura,
                                        None, None, None, None)
        if not janela:
            raise ErroJanela("CreateWindowExW")
        self._janela = wintypes.HANDLE(janela)
        self._fonte = wintypes.HANDLE(gdi32.CreateFontW(-px(_LETRA), 0, 0, 0, 400, 0, 0, 0, 1, 0, 0, 5, 1, "Consolas"))
        self._fonte_botao = wintypes.HANDLE(
            gdi32.CreateFontW(-px(_LETRA), 0, 0, 0, 600, 0, 0, 0, 1, 0, 0, 5, 0, "Segoe UI"))
        dc = wintypes.HANDLE(user32.GetDC(self._janela))
        antiga = gdi32.SelectObject(dc, self._fonte)
        medida = wintypes.SIZE()
        gdi32.GetTextExtentPoint32W(dc, "M" * 20, 20, ctypes.byref(medida))
        gdi32.SelectObject(dc, wintypes.HANDLE(antiga))
        user32.ReleaseDC(self._janela, dc)
        if medida.cx < 20 or medida.cy < 1:
            raise ErroJanela("letra")
        self._letra = (-(-medida.cx // 20), medida.cy)
        if not user32.SetTimer(self._janela, 1, 100, None):
            raise ErroJanela("SetTimer")
        # Nasce escondida, fora até da barra de tarefas (pedido do Flavio de 26/12/2026: nenhuma janela separada). Traz a janela:
        # um pedido (`chamar`) ou o atalho "QUANTUM Guardião" do menu Iniciar, que não depende do QUANTUM. Escondida, não autoriza:
        # `descoberto` falha em todos os pontos.
        user32.ShowWindow(self._janela, 0)

    def fechar(self):
        if self._janela is not None:
            ctypes, wintypes, user32, gdi32 = _bibliotecas()
            user32.DestroyWindow(self._janela)
            gdi32.DeleteObject(self._fonte)
            gdi32.DeleteObject(self._fonte_botao)
            self._janela = None

    # ------------------------------------------------------------------ medidas e situação
    def medidas(self):
        ctypes, wintypes, user32, gdi32 = _bibliotecas()
        caixa = wintypes.RECT()
        if not user32.GetClientRect(self._janela, ctypes.byref(caixa)):
            raise ErroJanela("GetClientRect")
        return max(caixa.right, 200), max(caixa.bottom, 200), self._letra[0], self._letra[1]

    def lugar(self):
        """Onde a janela está; None se minimizada ou com uma parte fora da tela."""
        ctypes, wintypes, user32, gdi32 = _bibliotecas()
        caixa = wintypes.RECT()
        if user32.IsIconic(self._janela) or not user32.GetWindowRect(self._janela, ctypes.byref(caixa)):
            return None
        interna = wintypes.RECT()
        canto = wintypes.POINT()
        if not user32.GetClientRect(self._janela, ctypes.byref(interna)) \
                or not user32.ClientToScreen(self._janela, ctypes.byref(canto)):
            return None
        x, y = user32.GetSystemMetrics(76), user32.GetSystemMetrics(77)            # todos os monitores juntos
        if canto.x < x or canto.y < y or canto.x + interna.right > x + user32.GetSystemMetrics(78) \
                or canto.y + interna.bottom > y + user32.GetSystemMetrics(79):
            return None
        return caixa.left, caixa.top, caixa.right, caixa.bottom

    def descoberto(self, pontos):
        """True se, em todos os pontos, a janela da frente é esta."""
        ctypes, wintypes, user32, gdi32 = _bibliotecas()
        canto = wintypes.POINT()
        if not user32.ClientToScreen(self._janela, ctypes.byref(canto)):
            return False
        for x, y in pontos:
            if user32.WindowFromPoint(wintypes.POINT(canto.x + x, canto.y + y)) != self._janela.value:
                return False
        return True

    def cabe(self, linha):
        """True se a linha, com a letra de verdade, cabe na largura da janela."""
        ctypes, wintypes, user32, gdi32 = _bibliotecas()
        dc = wintypes.HANDLE(user32.GetDC(self._janela))
        antiga = wintypes.HANDLE(gdi32.SelectObject(dc, self._fonte))
        medida = wintypes.SIZE()
        tamanho = len(linha.encode("utf-16-le")) // 2
        feito = not tamanho or gdi32.GetTextExtentPoint32W(dc, linha, tamanho, ctypes.byref(medida))
        gdi32.SelectObject(dc, antiga)
        user32.ReleaseDC(self._janela, dc)
        return bool(feito) and medida.cx + 3 * self._letra[0] <= self.medidas()[0]

    def pede_desenho(self):
        suja, self._suja = self._suja, False
        return suja

    def chamar(self):
        """Pedido novo: a janela aparece por cima, sem tirar o teclado do programa em uso, e avisa com som."""
        ctypes, wintypes, user32, gdi32 = _bibliotecas()
        # Outro pedido enquanto ela esperava para se esconder: fica na tela agora e ainda some depois.
        minimizada = bool(user32.IsIconic(self._janela))
        estava_na_tela = bool(user32.ShowWindow(self._janela, 4))              # mostra e restaura; devolve se já era visível
        self._guardar = self._guardar or self._guardar_em is not None or minimizada or not estava_na_tela
        self._guardar_em = None
        user32.SetWindowPos(self._janela, wintypes.HANDLE(-1), 0, 0, 0, 0, 0x13)
        user32.FlashWindow(self._janela, True)
        user32.MessageBeep(0x40)

    def soltar(self):
        """Pedido respondido: deixa de ficar por cima dos outros programas e, se estava escondida ou minimizada, some."""
        ctypes, wintypes, user32, gdi32 = _bibliotecas()
        user32.SetWindowPos(self._janela, wintypes.HANDLE(-2), 0, 0, 0, 0, 0x13)
        if self._guardar:
            self._guardar = False
            # Um instante depois: o segundo clique de um clique duplo ainda cai aqui, não no programa de trás.
            self._guardar_em = _ESPERA_GUARDAR

    def esconder(self):
        """O X da janela: ela some, e o guardião continua atendendo."""
        ctypes, wintypes, user32, gdi32 = _bibliotecas()
        self._guardar, self._guardar_em = False, None
        user32.SetWindowPos(self._janela, wintypes.HANDLE(-2), 0, 0, 0, 0, 0x13)
        user32.ShowWindow(self._janela, 0)

    # ------------------------------------------------------------------ mouse
    def esperar(self):
        """Próximo acontecimento: (tipo, x, y, origem, há quantos segundos aconteceu). Volta pelo menos a cada 0,1 s ("tique")."""
        ctypes, wintypes, user32, gdi32 = _bibliotecas()
        msg = wintypes.MSG()
        while True:
            if user32.GetMessageW(ctypes.byref(msg), None, 0, 0) <= 0:
                return "fechou", 0, 0, "", 0.0
            tipo = msg.message
            if msg.hWnd != self._janela.value or tipo != _WM_MOVE:       # mover o mouse não pede nada
                break
        if msg.hWnd == self._janela.value:
            if tipo in (_WM_DESCE, _WM_DUPLO, _WM_SOBE, _WM_RODA):
                fonte = (wintypes.DWORD * 2)()
                origem = "desconhecida"
                if user32.GetCurrentInputMessageSource(ctypes.byref(fonte)):
                    origem = _ORIGENS.get(fonte[1], "desconhecida")
                    if origem == "mao" and fonte[0] not in _APARELHOS:
                        origem = "toque"
                if tipo == _WM_RODA:
                    self._roda += _com_sinal(msg.wParam >> 16)
                    linhas = int(self._roda / 40)                         # 3 linhas por passo da roda
                    self._roda -= linhas * 40
                    return "roda", 0, linhas, origem, 0.0
                x, y = _com_sinal(msg.lParam), _com_sinal(msg.lParam >> 16)
                # O clique pode ter ficado na fila enquanto a janela estava ocupada: quem decide precisa saber a idade dele.
                kernel32 = ctypes.WinDLL("kernel32")
                idade = (kernel32.GetTickCount() - msg.time) & 0xFFFFFFFF
                if idade >= 0x80000000:                                   # o relógio leu um instante antes do clique
                    idade = 0
                return ("sobe" if tipo == _WM_SOBE else "desce"), x, y, origem, idade / 1000
            if tipo == _WM_PAINT:
                pintura = ctypes.create_string_buffer(72)                       # PAINTSTRUCT
                user32.BeginPaint(self._janela, pintura)
                user32.EndPaint(self._janela, pintura)
                self._suja = True
                return "tique", 0, 0, "", 0.0
            if tipo == _WM_TIMER:
                if self._guardar_em is not None:
                    self._guardar_em -= 1
                    if self._guardar_em <= 0:
                        self._guardar_em = None
                        user32.ShowWindow(self._janela, 0)
                return "tique", 0, 0, "", 0.0
            if (tipo == _WM_NCLBUTTONDOWN and msg.wParam == 20) or (tipo == _WM_COMMAND and msg.wParam & 0xFFFF == 2) \
                    or (tipo == _WM_SYSCOMMAND and msg.wParam & 0xFFF0 == 0xF060):
                return "esconder", 0, 0, "", 0.0             # o X, Alt+F4 e "Fechar janela" da barra de tarefas
        user32.DispatchMessageW(ctypes.byref(msg))
        if not user32.IsWindow(self._janela):
            return "fechou", 0, 0, "", 0.0
        self._suja = True                       # arrastar a janela pode ter apagado o desenho
        return "tique", 0, 0, "", 0.0

    # ------------------------------------------------------------------ desenho
    def desenhar(self, desenho, pronto):
        """Desenha tudo numa folha à parte e copia de uma vez (sem piscar). Devolve (a cópia chegou à janela, todas as
        linhas couberam)."""
        ctypes, wintypes, user32, gdi32 = _bibliotecas()
        largura, altura, lw, lh = self.medidas()
        dc = wintypes.HANDLE(user32.GetDC(self._janela))
        folha = wintypes.HANDLE(gdi32.CreateCompatibleDC(dc))
        imagem = wintypes.HANDLE(gdi32.CreateCompatibleBitmap(dc, largura, altura))
        antiga = wintypes.HANDLE(gdi32.SelectObject(folha, imagem))
        fonte_antiga = wintypes.HANDLE(gdi32.SelectObject(folha, self._fonte))
        try:
            def pintar(caixa, cor):
                pincel = wintypes.HANDLE(gdi32.CreateSolidBrush(cor))
                feito = user32.FillRect(folha, ctypes.byref(caixa), pincel)
                gdi32.DeleteObject(pincel)
                return feito
            certo = bool(pintar(wintypes.RECT(0, 0, largura, altura), _FUNDO))
            gdi32.SetBkMode(folha, 1)
            gdi32.SetTextColor(folha, _TEXTO)
            for i, linha in enumerate(desenho.linhas):
                tamanho = len(linha.encode("utf-16-le")) // 2
                medida = wintypes.SIZE()
                if tamanho and not (gdi32.TextOutW(folha, lw * 2, lw * 2 + i * lh, linha, tamanho)
                                    and gdi32.GetTextExtentPoint32W(folha, linha, tamanho, ctypes.byref(medida))
                                    and lw * 2 + medida.cx <= largura):
                    certo = False               # linha que sairia da janela esconderia texto: não dá para autorizar
            if desenho.aviso:
                gdi32.SetTextColor(folha, _CORES["freio"])
                topo = min(r[1] for _b, r in desenho.botoes) - lh - lh // 4
                gdi32.TextOutW(folha, lw * 2, topo, desenho.aviso, len(desenho.aviso))
            gdi32.SelectObject(folha, self._fonte_botao)
            gdi32.SetTextColor(folha, _BRANCO)
            for botao, retangulo in desenho.botoes:
                caixa = wintypes.RECT(*retangulo)
                ligado = pronto or not botao.so_mao
                certo = bool(pintar(caixa, _CORES[botao.tipo] if ligado else _APAGADO)) and certo
                gdi32.SetTextColor(folha, _BRANCO if ligado else _TEXTO)
                # Botão sem a legenda à vista não autoriza (`certo` falso trava os que autorizam).
                certo = bool(user32.DrawTextW(folha, botao.rotulo, -1, ctypes.byref(caixa), 0x825)) and certo
            return bool(gdi32.BitBlt(dc, 0, 0, largura, altura, folha, 0, 0, 0x00CC0020)), certo
        finally:
            gdi32.SelectObject(folha, fonte_antiga)
            gdi32.SelectObject(folha, antiga)
            gdi32.DeleteObject(imagem)
            gdi32.DeleteDC(folha)
            user32.ReleaseDC(self._janela, dc)
