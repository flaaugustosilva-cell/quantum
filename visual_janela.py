"""Cores, letras e botões da janela do QUANTUM (visual da 2.0, pedido do Flavio de 26/12/2026).

As cores são as do App da Universidade no modo escuro (variáveis `--q-` de `universidade/index.html`), para o
PC e o celular parecerem o mesmo produto. Só aparência: nada aqui decide, envia, grava ou usa a rede. O `tk`
chega por parâmetro, porque a `janela.py` só carrega o tkinter ao abrir.
"""

FUNDO = "#10142A"
SUPERFICIE = "#1A2038"
TEXTO = "#F3F5FC"
APOIO = "#B9C1D9"
LINHA = "#3A4463"
SUTIL = "#2B2A5C"
DESTAQUE = "#C5BFFF"
MARCA = "#5A4FD0"
MARCA_FORTE = "#473BB7"
ALERTA = "#FFB4AB"
BRANCO = "#FFFFFF"

FAMILIA = "Segoe UI"  # a letra do Windows; onde ela falta, o Tk escolhe outra
LETRA = (FAMILIA, 11)
LETRA_CAMPO = (FAMILIA, 12)
LETRA_FORTE = (FAMILIA, 11, "bold")
LETRA_PEQUENA = (FAMILIA, 9)
LETRA_TITULO = (FAMILIA, 18, "bold")

# fundo, texto, fundo com o mouse em cima, texto desligado
_CORES = {
    "cheio": (MARCA, BRANCO, MARCA_FORTE, APOIO),
    "leve": (SUPERFICIE, TEXTO, SUTIL, APOIO),
    "alerta": (SUPERFICIE, ALERTA, SUTIL, APOIO),
}


def rotulo(tk, pai, texto="", cor=APOIO, letra=LETRA, **opcoes):
    """Texto que quebra a linha quando falta largura, para nenhuma instrução sumir na borda da janela."""
    novo = tk.Label(pai, text=texto, bg=pai["bg"], fg=cor, font=letra, anchor="w", justify="left", **opcoes)
    if "wraplength" not in opcoes:
        novo.bind("<Configure>", lambda evento: _quebrar(novo, evento.width))
    return novo


def _quebrar(widget, largura):
    if largura > 1 and int(str(widget["wraplength"])) != largura:
        widget.config(wraplength=largura)


def quadro(tk, pai, cor=FUNDO):
    return tk.Frame(pai, bg=cor)


def pintar_botao(botao, tipo="leve"):
    """Botão liso. Quem liga e desliga um botão cheio chama `acertar_cheio` depois."""
    fundo, texto, por_cima, desligado = _CORES[tipo]
    botao.config(bg=fundo, fg=texto, activebackground=por_cima, activeforeground=texto,
                 disabledforeground=desligado, relief="flat", bd=0, padx=16, pady=8,
                 font=LETRA_FORTE if tipo == "cheio" else LETRA,
                 highlightthickness=2, highlightbackground=LINHA if tipo != "cheio" else fundo,
                 highlightcolor=DESTAQUE)
    return botao


def acertar_cheio(botao):
    """Desligado, o botão cheio perde o roxo: só parece pronto o que dá para clicar."""
    fundo = MARCA if str(botao["state"]) == "normal" else SUPERFICIE
    if botao["bg"] != fundo:
        botao.config(bg=fundo, highlightbackground=fundo if fundo == MARCA else LINHA)


def botao(tk, pai, texto, tipo="leve", **opcoes):
    return pintar_botao(tk.Button(pai, text=texto, **opcoes), tipo)


def menu(tk, pai, texto):
    """(botão do menu, menu). O contorno e as cores combinam com os botões leves."""
    cabeca = pintar_botao(tk.Menubutton(pai, text=texto), "leve")
    cabeca.config(padx=12, pady=7, takefocus=1)
    lista = tk.Menu(cabeca, tearoff=0, bg=SUPERFICIE, fg=TEXTO, activebackground=MARCA, activeforeground=BRANCO,
                    font=LETRA, relief="flat", bd=1)
    cabeca.config(menu=lista)
    return cabeca, lista


def campo(tk, pai, **opcoes):
    return tk.Entry(pai, bg=SUPERFICIE, fg=TEXTO, insertbackground=TEXTO, disabledbackground=FUNDO,
                    disabledforeground=APOIO, selectbackground=MARCA, selectforeground=BRANCO,
                    font=LETRA_CAMPO, relief="flat", bd=8, highlightthickness=2,
                    highlightbackground=LINHA, highlightcolor=DESTAQUE, **opcoes)


def texto_rolavel(tk, pai):
    """(texto, barra de rolagem), já ligados um no outro."""
    barra = tk.Scrollbar(pai, bg=LINHA, troughcolor=FUNDO, activebackground=APOIO, relief="flat", bd=0,
                         highlightthickness=0)
    barra.pack(side="right", fill="y")
    texto = tk.Text(pai, wrap="word", state="disabled", yscrollcommand=barra.set, bg=SUPERFICIE, fg=TEXTO,
                    insertbackground=TEXTO, selectbackground=MARCA, selectforeground=BRANCO, font=LETRA,
                    relief="flat", bd=0, padx=16, pady=12, spacing1=2, spacing3=2, highlightthickness=0)
    texto.pack(side="left", fill="both", expand=True)
    barra.config(command=texto.yview)
    return texto, barra


def placa(tk, pai):
    """(janela, rótulo, botão). Aviso pequeno, sempre por cima, no canto da tela: o microfone está aberto."""
    janela = tk.Toplevel(pai, bg=SUPERFICIE, highlightthickness=2, highlightbackground=DESTAQUE)
    janela.withdraw()
    janela.overrideredirect(True)
    janela.attributes("-topmost", True)
    texto = tk.Label(janela, bg=SUPERFICIE, fg=TEXTO, font=LETRA, anchor="w")
    texto.pack(side="left", padx=(12, 8), pady=8)
    desligar = botao(tk, janela, "Desligar", "alerta")
    desligar.config(pady=3, padx=10)
    desligar.pack(side="left", padx=(0, 8), pady=6)
    return janela, texto, desligar


def por_no_canto(janela):
    """Embaixo, à direita, acima da barra de tarefas. Não tira o foco de onde a pessoa está."""
    janela.update_idletasks()
    x = janela.winfo_screenwidth() - janela.winfo_reqwidth() - 16
    y = janela.winfo_screenheight() - janela.winfo_reqheight() - 72
    janela.geometry(f"+{x}+{y}")
    if janela.state() == "withdrawn":
        janela.deiconify()
