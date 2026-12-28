"""Aparência da janela do PC (rodada 004): cores, letras e tamanhos. Só desenho, nenhuma decisão.

- As cores são as mesmas do App (`universidade/fonte/visual.css`), para os dois parecerem um produto só.
- O tema começa igual ao do Windows (leitura de uma preferência; nada é gravado) e pode ser trocado na sessão.
- As medidas em pixels passam por `Tema.px`, que acompanha a escala da tela (100%, 125%, 150%, 200%).
"""

PALETAS = {
    "claro": {
        "fundo": "#f6f7fc", "sup": "#ffffff", "sutil": "#ecebfb", "texto": "#192039", "suave": "#4b5672",
        "linha": "#d6daeb", "cor": "#473bb7", "cor_viva": "#3f33ad", "sobre_cor": "#ffffff", "tinta": "#3f33ad",
        "ok": "#0b6b5d", "aviso": "#7a4a08", "perigo": "#a3262e", "apagado": "#656e84",
    },
    "escuro": {
        "fundo": "#10142a", "sup": "#1a2038", "sutil": "#2b2a5c", "texto": "#f3f5fc", "suave": "#b9c1d9",
        "linha": "#3a4463", "cor": "#5a4fd0", "cor_viva": "#6a5fdc", "sobre_cor": "#ffffff", "tinta": "#c5bfff",
        "ok": "#86e3d0", "aviso": "#ffdc94", "perigo": "#ffb3b8", "apagado": "#939cb6",
    },
}
LETRA_MIN, LETRA_PADRAO, LETRA_MAX = 9, 11, 18
_CHAVE_TEMA = r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"


def tema_do_windows():
    """"claro" ou "escuro", conforme o Windows. Só leitura; sem Windows ou sem a preferência, claro."""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, _CHAVE_TEMA) as chave:
            valor, _tipo = winreg.QueryValueEx(chave, "AppsUseLightTheme")
        return "escuro" if valor == 0 else "claro"
    except (ImportError, OSError):
        return "claro"


def nitidez():
    """Pede ao Windows para desenhar na resolução real da tela. Sem isso, a 125% ou mais a letra sai borrada."""
    try:
        import entrada_tela
        entrada_tela.usar_pixels_reais()
    except (ImportError, AttributeError, OSError):
        pass  # fora do Windows não há o que pedir


def quebrar(rotulo):
    """O texto quebra a linha quando falta largura: nenhuma instrução some na borda da janela."""
    def acertar(evento):
        if evento.width > 1 and int(str(rotulo["wraplength"]) or 0) != evento.width:
            rotulo.configure(wraplength=evento.width)
    rotulo.configure(anchor="w", justify="left")
    rotulo.bind("<Configure>", acertar)
    return rotulo


def por_no_canto(janela):
    """Embaixo, à direita, acima da barra de tarefas. Não tira o foco de onde a pessoa está."""
    janela.update_idletasks()
    x = janela.winfo_screenwidth() - janela.winfo_reqwidth() - 16
    y = janela.winfo_screenheight() - janela.winfo_reqheight() - 72
    janela.geometry(f"+{x}+{y}")
    if janela.state() == "withdrawn":
        janela.deiconify()


class Tema:
    """Aplica uma paleta aos estilos do ttk e aos widgets do Tk que foram registrados."""

    def __init__(self, raiz, nome=None):
        from tkinter import font, ttk
        self.raiz = raiz
        self.nome = nome if nome in PALETAS else tema_do_windows()
        self.letra = LETRA_PADRAO
        self._fator = max(1.0, raiz.winfo_fpixels("1i") / 96)
        self._registrados = []
        familias = set(font.families(raiz))
        familia = next((f for f in ("Segoe UI Variable Text", "Segoe UI") if f in familias),
                       font.nametofont("TkDefaultFont", root=raiz).actual("family"))
        self._corpo = font.Font(raiz, family=familia, size=LETRA_PADRAO)
        self._forte = font.Font(raiz, family=familia, size=LETRA_PADRAO, weight="bold")
        self.controle = font.Font(raiz, family=familia, size=10)
        self.pequena = font.Font(raiz, family=familia, size=9)
        self.titulo = font.Font(raiz, family=familia, size=15, weight="bold")
        self.estilo = ttk.Style(raiz)
        self.estilo.theme_use("clam")  # o único tema do Tk que aceita todas as cores, igual em qualquer sistema
        self.aplicar()

    def px(self, valor):
        return round(valor * self._fator)

    @property
    def cores(self):
        return PALETAS[self.nome]

    def registrar(self, widget, papel):
        """`papel`: "fundo", "conversa" (texto rolável) ou "menu"."""
        self._registrados.append((widget, papel))
        self._pintar(widget, papel)
        return widget

    def placa(self):
        """(janela, rótulo, botão). Aviso pequeno, sempre por cima, no canto da tela: o microfone está aberto."""
        import tkinter
        from tkinter import ttk
        janela = tkinter.Toplevel(self.raiz, borderwidth=1)
        janela.withdraw()
        janela.overrideredirect(True)
        janela.attributes("-topmost", True)
        self.registrar(janela, "fundo")
        dentro = ttk.Frame(janela, style="Faixa.TFrame")
        dentro.pack(fill="both", expand=True)
        texto = ttk.Label(dentro, style="Faixa.TLabel")
        texto.pack(side="left", padx=(self.px(12), self.px(8)), pady=self.px(8))
        desligar = ttk.Button(dentro, text="Desligar", style="Perigo.TButton")
        desligar.pack(side="left", padx=(0, self.px(8)), pady=self.px(6))
        return janela, texto, desligar

    def alternar(self):
        self.nome = "claro" if self.nome == "escuro" else "escuro"
        self.aplicar()

    def mudar_letra(self, passo):
        self.letra = min(LETRA_MAX, max(LETRA_MIN, self.letra + passo))
        self._corpo.configure(size=self.letra)
        self._forte.configure(size=self.letra)

    def aplicar(self):
        self._estilos()
        vivos = []
        for widget, papel in self._registrados:
            if widget.winfo_exists():
                self._pintar(widget, papel)
                vivos.append((widget, papel))
        self._registrados = vivos

    def _pintar(self, widget, papel):
        c = self.cores
        if papel == "fundo":
            widget.configure(background=c["fundo"])
        elif papel == "menu":
            widget.configure(background=c["sup"], foreground=c["texto"], activebackground=c["sutil"],
                             activeforeground=c["tinta"], disabledforeground=c["apagado"], font=self.controle,
                             relief="flat", borderwidth=1, activeborderwidth=self.px(3))
        else:
            widget.configure(background=c["sup"], foreground=c["texto"], insertbackground=c["texto"],
                             selectbackground=c["cor"], selectforeground=c["sobre_cor"], font=self._corpo,
                             relief="flat", borderwidth=0, highlightthickness=1, highlightbackground=c["linha"],
                             highlightcolor=c["cor"], padx=self.px(16), pady=self.px(12),
                             spacing1=self.px(2), spacing3=self.px(3))
            widget.tag_configure("voce", foreground=c["tinta"], font=self._forte, spacing1=self.px(12))
            widget.tag_configure("aviso", foreground=c["aviso"])

    def _estilos(self):
        c, e, px = self.cores, self.estilo, self.px
        e.configure(".", background=c["fundo"], foreground=c["texto"], font=self.controle, bordercolor=c["linha"],
                    lightcolor=c["linha"], darkcolor=c["linha"], troughcolor=c["fundo"], focuscolor=c["cor"])
        e.configure("Titulo.TLabel", font=self.titulo)
        e.configure("Suave.TLabel", foreground=c["suave"], font=self.pequena)
        e.configure("Pergunta.TLabel", foreground=c["tinta"], font=self.controle)
        e.configure("Forte.TLabel", font=self._forte)
        e.configure("Faixa.TFrame", background=c["sup"])
        e.configure("Faixa.TLabel", background=c["sup"], font=self._forte)
        for nome in ("ok", "aviso", "perigo"):
            e.configure(f"{nome}.Suave.TLabel", foreground=c[nome], font=self.pequena)

        def botao(estilo, fundo, texto, por_cima, borda, margem=(14, 7)):
            e.configure(estilo, background=fundo, foreground=texto, bordercolor=borda, lightcolor=fundo,
                        darkcolor=fundo, relief="flat", borderwidth=1, focusthickness=px(1),
                        padding=(px(margem[0]), px(margem[1])), font=self.controle, anchor="center")
            e.map(estilo, background=[("disabled", c["fundo"]), ("active", por_cima), ("pressed", por_cima)],
                  lightcolor=[("disabled", c["fundo"]), ("active", por_cima)],
                  darkcolor=[("disabled", c["fundo"]), ("active", por_cima)],
                  bordercolor=[("disabled", c["linha"]), ("focus", c["tinta"])],
                  foreground=[("disabled", c["apagado"])])

        botao("TButton", c["sup"], c["texto"], c["sutil"], c["linha"])
        botao("Principal.TButton", c["cor"], c["sobre_cor"], c["cor_viva"], c["cor"], (20, 7))
        botao("Perigo.TButton", c["sup"], c["perigo"], c["sutil"], c["perigo"])
        botao("Sugestao.TButton", c["sutil"], c["tinta"], c["linha"], c["sutil"], (12, 5))
        botao("Leve.TButton", c["fundo"], c["suave"], c["sutil"], c["fundo"], (8, 4))
        botao("TMenubutton", c["fundo"], c["texto"], c["sutil"], c["fundo"], (10, 6))
        e.configure("TMenubutton", width=0, arrowsize=0, arrowcolor=c["fundo"])
        e.layout("TMenubutton", [("Menubutton.border", {"sticky": "nswe", "children": [
            ("Menubutton.focus", {"sticky": "nswe", "children": [
                ("Menubutton.padding", {"sticky": "we", "children": [
                    ("Menubutton.label", {"side": "left", "sticky": ""})]})]})]})])
        e.configure("TEntry", fieldbackground=c["sup"], foreground=c["texto"], insertcolor=c["texto"],
                    bordercolor=c["linha"], lightcolor=c["sup"], darkcolor=c["sup"], padding=px(8),
                    selectbackground=c["cor"], selectforeground=c["sobre_cor"])
        e.map("TEntry", bordercolor=[("focus", c["cor"])], lightcolor=[("focus", c["sup"])],
              fieldbackground=[("disabled", c["fundo"])], foreground=[("disabled", c["apagado"])])
        e.configure("Vertical.TScrollbar", background=c["linha"], troughcolor=c["fundo"], bordercolor=c["fundo"],
                    lightcolor=c["linha"], darkcolor=c["linha"], arrowsize=px(12), arrowcolor=c["suave"],
                    gripcount=0, width=px(12))
        e.map("Vertical.TScrollbar", background=[("disabled", c["fundo"]), ("active", c["apagado"])],
              lightcolor=[("disabled", c["fundo"])], darkcolor=[("disabled", c["fundo"])],
              arrowcolor=[("disabled", c["fundo"])])
