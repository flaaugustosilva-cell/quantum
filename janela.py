"""T30, fase 1 — janela de desktop (tkinter) que só espelha o terminal.

Abra com `python janela.py` dentro do terminal e deixe o terminal aberto: é
lá que se responde a toda pergunta (a confirmação do portão e os s/n). A
janela só mostra o que o QUANTUM escreve e entrega o texto digitado ao mesmo
`Nucleo.processar` do terminal. Nenhuma regra nova, nenhum poder novo.

- Sem porta, sem rede, sem HTML: o campo de texto do Tk mostra texto puro.
- `CanalJanela.perguntar` nunca lê a janela: avisa "Confirme no terminal" e
  lê a resposta pelo `CanalTerminal`. Nenhum botão aprova nada.
- O núcleo roda num fio de trabalho; só o fio da janela mexe no Tk. A saída
  chega por uma fila, lida com `after()`.
- Uma conversa por vez: "Enviar" fica desligado enquanto o QUANTUM trabalha.
- "Parar" manda o comando `parar` (o freio do portão), como digitá-lo: entra
  na fila e vale quando o QUANTUM terminar o que está fazendo. Para recusar uma
  pergunta que já está esperando no terminal, responda "n" lá.
- Texto com quebra de linha ou caractere invisível/de controle (colado, por
  exemplo) não é enviado: o `input()` do terminal nunca entrega isso.
"""

import queue
import threading
from types import SimpleNamespace

import main

AVISO_DA_JANELA = (
    "Confirmações (sim, s/n, CONFIRMO...) são respondidas no TERMINAL, não aqui."
)
_ENCERRAR = object()


class CanalJanela:
    """Escreve numa fila para a janela; pergunta sempre pelo terminal."""

    def __init__(self, saida, canal_terminal=None):
        self._saida = saida
        self._terminal = canal_terminal or main.CanalTerminal()

    def escrever(self, *args, sep=" ", end="\n", **_):
        self._saida.put(("texto", sep.join(str(parte) for parte in args) + end))

    def perguntar(self, prompt=""):
        self._saida.put(("texto", f"⚠ Confirme no terminal: {prompt}\n"))
        return self._terminal.perguntar(prompt)

    def descartar_pendentes(self):
        return self._terminal.descartar_pendentes()


class Controlador:
    """A lógica da janela, sem Tk: filas, fio de trabalho e estado ocupado."""

    def __init__(self, canal_terminal=None, criar_nucleo=None):
        self.saida = queue.Queue()
        self._terminal = canal_terminal or main.CanalTerminal()
        self.canal = CanalJanela(self.saida, self._terminal)
        self._criar_nucleo = criar_nucleo or main.Nucleo
        self._entrada = queue.Queue()
        self._trava = threading.Lock()
        self._pendentes = 1  # a abertura conta como trabalho em andamento
        self._fio = None

    def iniciar(self):
        self._fio = threading.Thread(target=self._trabalhar, daemon=True)
        self._fio.start()

    def aguardar_fim(self, tempo=None):
        if self._fio is not None:
            self._fio.join(tempo)

    @property
    def ocupado(self):
        with self._trava:
            return self._pendentes > 0

    @staticmethod
    def texto_valido(texto):
        """Uma linha só, sem caractere de controle nem invisível."""
        return bool(texto.strip()) and texto.isprintable()

    def enviar(self, texto):
        """Entrega um texto ao núcleo. Recusa (False) se ainda há trabalho
        ou se o texto não é uma linha comum."""
        if not self.texto_valido(texto):
            return False
        with self._trava:
            if self._pendentes > 0:
                return False
            self._pendentes += 1
        self._entrada.put(texto)
        return True

    def parar(self):
        """O botão Parar: o comando `parar`, mesmo com o núcleo ocupado."""
        with self._trava:
            self._pendentes += 1
        self._entrada.put("parar")

    def encerrar(self):
        self._entrada.put(_ENCERRAR)

    def _terminou_um(self, continua=True):
        with self._trava:
            self._pendentes -= 1
            livre = self._pendentes == 0
        self.saida.put(("fim", continua, livre))

    def _trabalhar(self):
        try:
            nucleo = self._criar_nucleo(self.canal)
        except Exception as erro:  # noqa: BLE001
            aviso = f"⚠ Não foi possível iniciar: {type(erro).__name__}\n"
            self.saida.put(("texto", aviso))
            self._terminal.escrever(aviso, end="")  # a janela fecha logo depois
            self._terminou_um(False)
            return
        self._terminou_um(True)
        while True:
            texto = self._entrada.get()
            if texto is _ENCERRAR:
                return
            continua = False  # se algo fora do comum matar o fio, a janela fecha
            try:
                continua = nucleo.processar(texto)
            except Exception as erro:  # noqa: BLE001
                continua = True
                self.saida.put(("texto", f"⚠ Erro interno: {type(erro).__name__}\n"))
            finally:
                self._terminou_um(continua)
            if not continua:
                return


def abrir_janela(controlador=None, atraso_ms=100, ao_iniciar=None):
    """Cria a janela e roda até ela ser fechada (ou o usuário digitar `sair`).

    `ao_iniciar(peças)` é um gancho só dos testes: recebe os widgets e as
    funções dos botões."""
    import tkinter as tk

    controlador = controlador or Controlador()
    raiz = tk.Tk()
    raiz.title("QUANTUM")
    raiz.geometry("820x560")

    aviso = tk.Label(raiz, text=AVISO_DA_JANELA, anchor="w")
    aviso.pack(fill="x", padx=8, pady=(8, 0))

    quadro = tk.Frame(raiz)
    quadro.pack(fill="both", expand=True, padx=8, pady=8)
    rolagem = tk.Scrollbar(quadro)
    rolagem.pack(side="right", fill="y")
    tela = tk.Text(quadro, wrap="word", state="disabled", yscrollcommand=rolagem.set)
    tela.pack(side="left", fill="both", expand=True)
    rolagem.config(command=tela.yview)

    barra = tk.Frame(raiz)
    barra.pack(fill="x", padx=8, pady=(0, 8))
    campo = tk.Entry(barra)
    campo.pack(side="left", fill="x", expand=True)
    botao_enviar = tk.Button(barra, text="Enviar", state="disabled")
    botao_enviar.pack(side="left", padx=(8, 0))
    botao_parar = tk.Button(barra, text="Parar")
    botao_parar.pack(side="left", padx=(8, 0))

    estado = {"fechar": False, "pediu_fechar": False}

    def mostrar(texto):
        tela.config(state="normal")
        try:
            tela.insert("end", texto)  # texto puro: o Tk não interpreta HTML
        except tk.TclError:
            tela.insert("end", texto.encode("ascii", "replace").decode("ascii"))
        tela.see("end")
        tela.config(state="disabled")

    def ajustar_botao():
        botao_enviar.config(state="disabled" if controlador.ocupado else "normal")

    def enviar(_evento=None):
        texto = campo.get()
        if not texto.strip() or controlador.ocupado:
            return
        if not controlador.texto_valido(texto):
            mostrar("⚠ Texto com quebra de linha ou caractere invisível não foi enviado.\n")
            return
        campo.delete(0, "end")
        mostrar(f"Você: {texto}\n")
        controlador.enviar(texto)
        ajustar_botao()

    def parar():
        if controlador.ocupado:
            mostrar(
                "⚠ Parar entra na fila e vale quando o QUANTUM terminar o que está "
                "fazendo. Se há pergunta esperando no terminal, responda n lá.\n"
            )
        else:
            mostrar("Você: parar\n")
        controlador.parar()
        ajustar_botao()

    def fechar():
        controlador.encerrar()
        raiz.destroy()

    def pedir_fechar():
        # Fechar no meio de uma gravação pode deixar um arquivo pela metade:
        # o primeiro pedido, com o QUANTUM ocupado, só avisa; o segundo fecha.
        if controlador.ocupado and not estado["pediu_fechar"]:
            estado["pediu_fechar"] = True
            mostrar("⚠ O QUANTUM está trabalhando. Feche de novo para sair mesmo assim.\n")
            return
        fechar()

    def drenar():
        try:
            while True:
                item = controlador.saida.get_nowait()
                if item[0] == "texto":
                    mostrar(item[1])
                elif not item[1]:
                    estado["fechar"] = True
        except queue.Empty:
            pass
        ajustar_botao()
        if estado["fechar"]:
            raiz.after(600, fechar)
            return
        raiz.after(atraso_ms, drenar)

    botao_enviar.config(command=enviar)
    botao_parar.config(command=parar)
    campo.bind("<Return>", enviar)
    raiz.protocol("WM_DELETE_WINDOW", pedir_fechar)
    controlador.iniciar()
    campo.focus_set()
    drenar()
    if ao_iniciar is not None:
        raiz.after(0, ao_iniciar, SimpleNamespace(
            raiz=raiz, tela=tela, campo=campo, enviar=botao_enviar,
            parar=botao_parar, pedir_fechar=pedir_fechar, mostrar=mostrar,
        ))
    raiz.mainloop()


if __name__ == "__main__":
    abrir_janela()
