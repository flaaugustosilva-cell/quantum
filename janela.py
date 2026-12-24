"""T30 — janela de desktop (tkinter) do QUANTUM.

Abra com `python janela.py`. A janela mostra o que o QUANTUM escreve e entrega
o texto digitado ao mesmo `Nucleo.processar` do terminal. Nenhuma regra nova,
nenhum poder novo: o portão (`autorizacao.py`, idêntico) decide tudo.

- Sem porta, sem rede, sem HTML: o campo de texto do Tk mostra texto puro.
- Fase 2 (padrão): as perguntas do PORTÃO (s/n, sim, a frase `CONFIRMO...`)
  abrem uma janela de autorização, aberta só pelo portão (`perguntar_aprovacao`,
  chamado só pelo `ler_confirmacao_portao` do `main.py`). Aprovar é DIGITAR a
  resposta, como no terminal: não existe botão que aprova. As outras perguntas
  (texto de nota, pergunta do `analisar`...) são respondidas no campo de
  conversa, em "modo resposta". O campo de conversa nunca responde ao portão.
- Cada pergunta tem um identificador aleatório; a resposta vale uma vez, só
  para ela. Sem resposta em 10 minutos, "Parar" ou fechar a janela: recusa.
- `python janela.py --terminal` mantém a fase 1: toda pergunta é respondida
  no terminal e a janela só avisa "Confirme no terminal".
- O núcleo roda num fio de trabalho; só o fio da janela mexe no Tk. A saída
  chega por uma fila, lida com `after()`.
- Uma conversa por vez: "Enviar" fica desligado enquanto o QUANTUM trabalha.
- "Parar" manda o comando `parar` (o freio do portão) e recusa na hora a
  pergunta que estiver esperando e todas as seguintes.
- Texto com quebra de linha ou caractere invisível/de controle (colado, por
  exemplo) não é enviado: o `input()` do terminal nunca entrega isso.
- T32, `python janela.py --sempre` (feito para `pythonw.exe`, sem console): a mesma
  janela da fase 2, aberta MINIMIZADA. Fechar (X) minimiza; só `sair` encerra.
  Nada roda sozinho: o núcleo só reage ao que o Flavio digita. Só inicia no ramo
  `main` do Git e só uma cópia por pasta (`sempre_disponivel.py`). Depois de 60
  min parado, a tela é limpa ao voltar e o modo volta ao local (só reduz poder).
- Comando de voz (`voz.py`): o botão "Falar" abre o microfone e cada frase vira um pedido novo, como se
  fosse digitada. A voz nunca responde a uma pergunta nem ao portão, e fora do modo local a frase espera no
  campo de texto pelo clique em "Enviar". O botão só existe na fase 2.
"""

import queue
import secrets
import sys
import threading
import time
from types import SimpleNamespace

import main
import sempre_disponivel
import voz

AVISO_DA_JANELA = (
    "Confirmações (sim, s/n, CONFIRMO...) são respondidas no TERMINAL, não aqui."
)
AVISO_NA_JANELA = (
    "Autorizações são digitadas na janela do guardião. "
    "Nada que aparece aqui aprova uma ação."
)
TEXTO_GUARDIAO = {
    "aberto": "Guardião: aberto",
    "fechado": ("Guardião: fechado ou sem conexão. Para abrir: ferramentas\\guardiao-isolado.cmd. "
                "Se já está aberto, clique aqui."),
    "freio": "Freio acionado: nada que pede aprovação é executado até reiniciar o QUANTUM.",
    None: "",  # o núcleo ainda não abriu, ou a porta não é a do guardião
}
AVISO_AUTORIZACAO = (
    "Só esta janela responde ao portão. Digite a resposta: não existe botão que aprove."
)
PRAZO_RESPOSTA_S = 600  # sem resposta em 10 minutos = recusa
ATRASO_ARMAR_MS = 1000  # tempo em que as teclas são descartadas quando uma pergunta chega
# Começos das linhas com que o portão abre um pedido (conferidos contra o autorizacao.py
# por um teste): a memória do texto de autorização recomeça aqui.
_CABECALHOS_DO_PORTAO = (
    "🔐 Pedido de autorização",
    "🌐 Leitura externa →",
    "↩️ Pedido para desfazer",
)
_ENCERRAR = object()
_RECUSA = object()


class _Pendente:
    """Uma pergunta esperando resposta: identificador aleatório e fila própria."""

    def __init__(self, tipo):
        self.id = secrets.token_hex(16)
        self.tipo = tipo  # "pergunta" (campo de conversa) ou "aprovacao" (portão)
        self.fila = queue.Queue()


class CanalJanela:
    """Escreve numa fila para a janela. Pergunta pelo terminal (fase 1) ou pela
    janela (fase 2, `na_janela=True`)."""

    def __init__(self, saida, canal_terminal=None, na_janela=False, prazo=PRAZO_RESPOSTA_S):
        self._saida = saida
        self._terminal = canal_terminal or main.CanalTerminal()
        self._na_janela = na_janela
        self._prazo = prazo
        self._trava = threading.Lock()
        self._pendente = None
        self._recusar_tudo = False
        self._linhas_aprovacao = []

    def escrever(self, *args, sep=" ", end="\n", **_):
        self._saida.put(("texto", sep.join(str(parte) for parte in args) + end))

    @property
    def origem_resposta(self):
        """De onde vem o s/n do portão (vai para a auditoria): da janela só na fase 2."""
        return "janela" if self._na_janela else "terminal"

    def escrever_aprovacao(self, *args, sep=" ", end="\n", **_):
        """Só o portão chama isto. Na fase 1, vai direto ao terminal (como o print de
        antes); na fase 2, vai ao histórico da conversa E ao texto da janela de
        autorização, que recomeça a cada cabeçalho de pedido."""
        if not self._na_janela:
            self._terminal.escrever(*args, sep=sep, end=end)
            return
        texto = sep.join(str(parte) for parte in args) + end
        self._saida.put(("texto", texto))
        with self._trava:
            if texto.lstrip("\n").startswith(_CABECALHOS_DO_PORTAO):
                self._linhas_aprovacao = []
            if texto.strip("\n"):
                self._linhas_aprovacao.extend(texto.strip("\n").split("\n"))

    def perguntar(self, prompt=""):
        if not self._na_janela:
            self._saida.put(("texto", f"⚠ Confirme no terminal: {prompt}\n"))
            return self._terminal.perguntar(prompt)
        return self._esperar("pergunta", prompt)

    def perguntar_aprovacao(self, prompt=""):
        """Só o `ler_confirmacao_portao` do `main.py` chama isto (um teste confere)."""
        if not self._na_janela:
            return self.perguntar(prompt)
        return self._esperar("aprovacao", prompt)

    def descartar_pendentes(self):
        if not self._na_janela:
            return self._terminal.descartar_pendentes()
        self._saida.put(("limpar",))
        return 0

    # --- perguntas pela janela (fase 2) -------------------------------------

    def pendente(self):
        """(identificador, tipo) da pergunta que espera, ou None."""
        with self._trava:
            if self._pendente is None:
                return None
            return self._pendente.id, self._pendente.tipo

    def responder(self, identificador, texto, tipo=None):
        """Entrega UMA resposta à pergunta de identificador `identificador`.
        Falsa (descartada) se o identificador não for o da pergunta que espera,
        se o tipo pedido ("pergunta" ou "aprovacao") não for o dela, se já foi
        respondida ou se o texto não for uma linha comum."""
        if not isinstance(identificador, str) or not isinstance(texto, str):
            return False
        if not texto.isprintable():
            return False
        with self._trava:
            pendente = self._pendente
            if pendente is None or pendente.id != identificador:
                return False
            if tipo is not None and pendente.tipo != tipo:
                return False
            self._pendente = None
            pendente.fila.put(texto)  # dentro da trava: o prazo nunca vê "respondida" sem a resposta
        return True

    def recusar_pendente(self, tudo=False):
        """Recusa a pergunta que espera (o núcleo recebe EOFError, que já vale
        'não'). Com `tudo`, recusa também todas as seguintes da sessão."""
        with self._trava:
            if tudo:
                self._recusar_tudo = True
            pendente = self._pendente
            self._pendente = None
            if pendente is not None:
                pendente.fila.put(_RECUSA)

    def _esperar(self, tipo, prompt):
        pendente = _Pendente(tipo)
        with self._trava:
            if self._recusar_tudo or self._pendente is not None:
                raise EOFError("pergunta recusada")
            self._pendente = pendente
            linhas = list(self._linhas_aprovacao) if tipo == "aprovacao" else []
        if tipo == "aprovacao":
            resumo = " ".join(str(prompt).split())
            self._saida.put(("texto", f"⚠ Autorização pedida na janela de autorização: {resumo}\n"))
        self._saida.put((tipo, pendente.id, linhas, str(prompt)))
        try:
            try:
                resposta = pendente.fila.get(timeout=self._prazo)
            except queue.Empty:
                with self._trava:
                    expirou = self._pendente is pendente
                    if expirou:
                        self._pendente = None
                if not expirou:  # a resposta chegou na última hora
                    resposta = pendente.fila.get_nowait()
                else:
                    self._saida.put(("texto", "⚠ O pedido expirou sem resposta: nada foi feito.\n"))
                    raise EOFError("pedido expirou") from None
        finally:
            with self._trava:
                if self._pendente is pendente:
                    self._pendente = None
                if tipo == "aprovacao":
                    self._linhas_aprovacao = []
            self._saida.put(("encerrar", pendente.id))
        if resposta is _RECUSA:
            raise EOFError("pedido recusado")
        return resposta


class Controlador:
    """A lógica da janela, sem Tk: filas, fio de trabalho e estado ocupado."""

    def __init__(self, canal_terminal=None, criar_nucleo=None, perguntas_na_janela=False,
                 prazo=PRAZO_RESPOSTA_S, relogio=None):
        self.saida = queue.Queue()
        self.nucleo = None
        self.falha_ao_iniciar = False
        self._relogio = relogio  # só no modo --sempre (T32, D9 e D10)
        self._terminal = canal_terminal or main.CanalTerminal()
        self.perguntas_na_janela = perguntas_na_janela
        self.canal = CanalJanela(self.saida, self._terminal, perguntas_na_janela, prazo)
        self._criar_nucleo = criar_nucleo or main.Nucleo
        self._entrada = queue.Queue()
        self._trava = threading.Lock()
        self._pendentes = 1  # a abertura conta como trabalho em andamento
        self._fio = None
        self._conferindo = threading.Lock()  # uma conferência do guardião por vez

    def iniciar(self):
        self._fio = threading.Thread(target=self._trabalhar, daemon=True)
        self._fio.start()

    def aguardar_fim(self, tempo=None):
        if self._fio is not None:
            self._fio.join(tempo)

    def modo_atual(self):
        """Nome curto do modo (para a linha de "conversa escondida"); 'local' se ainda não há núcleo."""
        nucleo = self.nucleo
        descrever = getattr(nucleo, "descricao_modo", None)
        try:
            return descrever() if descrever is not None else "local"
        except Exception:  # noqa: BLE001
            return "local"

    def modo_local(self):
        """True só com certeza de que o texto fica neste computador (a voz pergunta antes de enviar direto)."""
        try:
            return self.nucleo.descricao_modo() == "local"
        except Exception:  # noqa: BLE001
            return False

    def situacao_guardiao(self):
        """"aberto", "fechado" (sem canal), "freio" ou None (não dá para saber). Só lê a memória."""
        portao = getattr(self.nucleo, "portao", None)
        ler = getattr(portao, "guardiao_aberto", None)
        try:
            if ler is None:
                return None
            if getattr(portao, "freio_acionado", False):
                return "freio"
            return "aberto" if ler() else "fechado"
        except Exception:  # noqa: BLE001
            return None

    def conferir_guardiao(self):
        """Se não há canal com o guardião, tenta abri-lo num fio à parte, para não travar a janela.
        Só é chamado quando a janela volta à tela ou recebe o foco, num clique no aviso ou ao enviar um
        texto, nunca por relógio. Com o freio dado, também serve para o guardião ficar sabendo dele."""
        if self.situacao_guardiao() in (None, "aberto") or not self._conferindo.acquire(blocking=False):
            return
        portao = self.nucleo.portao

        def conferir():
            try:
                portao.conferir_guardiao()
            except Exception:  # noqa: BLE001
                pass
            finally:
                self._conferindo.release()

        try:
            threading.Thread(target=conferir, name="conferir-guardiao", daemon=True).start()
        except RuntimeError:  # o Windows não deu um fio novo: fica como estava
            self._conferindo.release()

    def parado_ha_muito(self):
        """True se o modo --sempre está há 60 min sem mensagem (D9)."""
        return self._relogio is not None and self._relogio.parado()

    @property
    def ocupado(self):
        with self._trava:
            return self._pendentes > 0

    @property
    def pergunta_pendente(self):
        """(identificador, tipo) da pergunta que espera na janela, ou None."""
        return self.canal.pendente()

    @staticmethod
    def texto_valido(texto):
        """Uma linha só, sem caractere de controle nem invisível."""
        return bool(texto.strip()) and texto.isprintable()

    def enviar(self, texto):
        """Entrega um texto ao núcleo. Recusa (False) se ainda há trabalho
        ou se o texto não é uma linha comum. Se uma pergunta de conversa espera
        (fase 2), o texto é a RESPOSTA dela; se é uma autorização do portão, o
        campo de conversa não responde: recusa."""
        pendente = self.canal.pendente()
        if pendente is not None:
            identificador, tipo = pendente
            return tipo == "pergunta" and self.canal.responder(identificador, texto, "pergunta")
        if not self.texto_valido(texto):
            return False
        with self._trava:
            if self._pendentes > 0:
                return False
            self._pendentes += 1
        self._entrada.put(texto)
        return True

    def enviar_pedido_novo(self, texto):
        """Só para a voz: igual ao `enviar`, mas nunca responde a nada, nem a pergunta de conversa."""
        return self.canal.pendente() is None and self.enviar(texto)

    def responder(self, identificador, texto, tipo=None):
        """Resposta a uma pergunta pelo identificador dela (descartada se não for a que espera)."""
        return self.canal.responder(identificador, texto, tipo)

    def recusar_pendente(self):
        self.canal.recusar_pendente()

    def parar(self):
        """O botão Parar: recusa já a pergunta que espera e as seguintes, e manda o
        comando `parar`, mesmo com o núcleo ocupado.

        02.2f: a pergunta agora espera no terminal do guardião; o freio da porta é acionado já aqui (seguro
        entre fios), e o guardião retira a pergunta antes de qualquer resposta chegar."""
        portao = getattr(self.nucleo, "portao", None)
        if portao is not None:
            try:
                portao.acionar_freio()
            except Exception:
                pass
        self.canal.recusar_pendente(tudo=True)
        with self._trava:
            self._pendentes += 1
        self._entrada.put("parar")

    def encerrar(self):
        self.canal.recusar_pendente(tudo=True)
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
            self.falha_ao_iniciar = True
            self.saida.put(("texto", aviso))
            if self._relogio is None:  # no modo --sempre não há terminal
                self._terminal.escrever(aviso, end="")  # a janela fecha logo depois
            self._terminou_um(False)
            return
        self.nucleo = nucleo
        self._terminou_um(True)
        while True:
            texto = self._entrada.get()
            if texto is _ENCERRAR:
                return
            continua = False  # se algo fora do comum matar o fio, a janela fecha
            try:
                if self._relogio is not None:
                    # T32 (D10): depois de 60 min parado, o modo volta ao local ANTES
                    # do texto chegar ao núcleo. Só reduz poder, nunca liga nada.
                    if self._relogio.parado():
                        nucleo.voltar_ao_local()  # se falhar, a próxima mensagem tenta de novo
                    self._relogio.marcar()
                continua = nucleo.processar(texto)
            except Exception as erro:  # noqa: BLE001
                continua = True
                self.saida.put(("texto", f"⚠ Erro interno: {type(erro).__name__}\n"))
            finally:
                self._terminou_um(continua)
            if not continua:
                return


def abrir_janela(controlador=None, atraso_ms=100, ao_iniciar=None,
                 atraso_armar_ms=ATRASO_ARMAR_MS, sempre=False, criar_ouvinte=voz.Ouvinte):
    """Cria a janela e roda até ela ser fechada (ou o usuário digitar `sair`).

    `sempre` (T32): abre minimizada, o X minimiza e só `sair` encerra.
    `ao_iniciar(peças)` é um gancho só dos testes: recebe os widgets e as
    funções dos botões."""
    import tkinter as tk

    controlador = controlador or Controlador(perguntas_na_janela=True)
    raiz = tk.Tk()
    try:
        raiz.tk.call("rename", "send", "")  # nenhum outro programa Tk manda comandos aqui
    except tk.TclError:
        pass
    raiz.title("QUANTUM")
    raiz.geometry("820x560")

    aviso = tk.Label(
        raiz, anchor="w",
        text=AVISO_NA_JANELA if controlador.perguntas_na_janela else AVISO_DA_JANELA,
    )
    aviso.pack(fill="x", padx=8, pady=(8, 0))
    rotulo_guardiao = tk.Label(raiz, text="", anchor="w")
    rotulo_guardiao.pack(fill="x", padx=8)

    quadro = tk.Frame(raiz)
    quadro.pack(fill="both", expand=True, padx=8, pady=8)
    rolagem = tk.Scrollbar(quadro)
    rolagem.pack(side="right", fill="y")
    tela = tk.Text(quadro, wrap="word", state="disabled", yscrollcommand=rolagem.set)
    tela.pack(side="left", fill="both", expand=True)
    rolagem.config(command=tela.yview)

    rotulo = tk.Label(raiz, text="", anchor="w")
    rotulo.pack(fill="x", padx=8)

    barra = tk.Frame(raiz)
    barra.pack(fill="x", padx=8, pady=(0, 8))
    campo = tk.Entry(barra)
    campo.pack(side="left", fill="x", expand=True)
    botao_enviar = tk.Button(barra, text="Enviar", state="disabled")
    botao_enviar.pack(side="left", padx=(8, 0))
    botao_parar = tk.Button(barra, text="Parar")
    botao_parar.pack(side="left", padx=(8, 0))
    # P10: "Ver a tela" = o comando `tela`; a janela se esconde para não sair na captura.
    botao_tela = tk.Button(barra, text="Ver a tela")
    botao_tela.pack(side="left", padx=(8, 0))
    botao_falar = tk.Button(barra, text="Falar")
    rotulo_voz = tk.Label(raiz, text="", anchor="w")
    if controlador.perguntas_na_janela:  # na fase 1 as respostas são no terminal, longe desta janela
        botao_falar.pack(side="left", padx=(8, 0))

    estado = {
        "fechar": False, "pediu_fechar": False,
        "pergunta": None, "prompt": "", "liberar_em": 0.0,
        "aprovacao": None, "temporizadores": set(), "ultima_tecla": 0.0,
        "sempre": bool(sempre), "falhou": False, "ouvinte": None, "ouvinte_antigo": None, "da_voz": "",
    }

    def depois(ms, funcao):
        """`after` que lembra o temporizador, para cancelá-lo se a janela for destruída."""
        identificador = None

        def chamar():
            estado["temporizadores"].discard(identificador)
            funcao()

        identificador = raiz.after(ms, chamar)
        estado["temporizadores"].add(identificador)

    def ao_destruir(evento):
        if evento.widget is raiz:
            for identificador in list(estado["temporizadores"]):
                try:
                    raiz.after_cancel(identificador)
                except tk.TclError:
                    pass
            estado["temporizadores"].clear()
            if estado["ouvinte"] is not None:
                estado["ouvinte"].desligar()  # solta o microfone
                estado["ouvinte"], estado["ouvinte_antigo"] = None, estado["ouvinte"]

    def inserir(widget, texto, estrito=False):
        """Põe texto puro no widget (o Tk não interpreta HTML). Com `estrito`, o texto
        entra inteiro e igual ou não entra (devolve False): é o caso do pedido do portão."""
        ok = True
        widget.config(state="normal")
        try:
            widget.insert("end", texto)
        except tk.TclError:
            ok = False
            if not estrito:
                widget.insert("end", texto.encode("ascii", "replace").decode("ascii"))
        widget.see("end")
        widget.config(state="disabled")
        return ok

    def mostrar(texto):
        inserir(tela, texto)

    def limpar_tela(texto=""):
        # T32 (D9): só a TELA. Memória, fatos e auditoria não mudam.
        tela.config(state="normal")
        tela.delete("1.0", "end")
        tela.config(state="disabled")
        if texto:
            mostrar(texto)

    def trazer_a_frente():
        # T32 (D12): pergunta com a janela minimizada a traz de volta (antes de abrir
        # a janela de autorização, que depende dela).
        if not estado["sempre"]:
            return
        try:
            if raiz.state() == "iconic":
                raiz.deiconify()
            raiz.lift()
        except tk.TclError:
            pass

    def ao_voltar(evento):
        # T32 (D9): depois de 60 min parado, quem chama a janela não vê a conversa antiga.
        # Não limpa no meio de um trabalho nem de uma pergunta (o texto que a precede sumiria).
        if (evento.widget is raiz and estado["sempre"] and controlador.parado_ha_muito()
                and not controlador.ocupado and estado["pergunta"] is None
                and estado["aprovacao"] is None):
            if campo.get() == estado["da_voz"]:
                campo.delete(0, "end")  # frase ouvida e nunca enviada
            modo = controlador.modo_atual()
            volta = "" if modo == "local" else " Volta ao local na próxima mensagem."
            limpar_tela(
                "Conversa anterior escondida (60 min parada). "
                f"Modo atual: {modo}.{volta}\n"
            )

    def ajustar_guardiao():
        texto = TEXTO_GUARDIAO[controlador.situacao_guardiao()]
        if rotulo_guardiao["text"] != texto:
            rotulo_guardiao.config(text=texto)

    def ao_olhar(evento):
        # A janela voltou à tela ou recebeu o foco: confere se o guardião foi aberto nesse meio-tempo.
        if evento.widget is raiz:
            controlador.conferir_guardiao()

    def ajustar_botao():
        respondendo = estado["pergunta"] is not None
        botao_enviar.config(
            text="Responder" if respondendo else "Enviar",
            state="normal" if (respondendo or not controlador.ocupado) else "disabled",
        )

    def armar():
        # Quem estava digitando não responde sem querer a uma pergunta que acabou de chegar.
        campo.delete(0, "end")
        estado["liberar_em"] = time.monotonic() + atraso_armar_ms / 1000

    # --- modo resposta (perguntas que não são do portão) --------------------

    def comecar_pergunta(identificador, prompt):
        trazer_a_frente()
        armar()
        estado["pergunta"] = identificador
        estado["prompt"] = prompt
        rotulo.config(text="Responda aqui: " + " ".join(prompt.split()))
        ajustar_botao()
        campo.focus_set()

    def terminar_pergunta(identificador):
        if estado["pergunta"] == identificador:
            estado["pergunta"] = None
            estado["prompt"] = ""
            rotulo.config(text="")
            campo.delete(0, "end")
        ap = estado["aprovacao"]
        if ap is not None and ap["id"] == identificador:
            fechar_aprovacao()
        ajustar_botao()

    # --- janela de autorização (perguntas do portão) -------------------------

    def fechar_aprovacao():
        ap = estado["aprovacao"]
        if ap is None:
            return
        estado["aprovacao"] = None
        try:
            ap["topo"].destroy()
        except tk.TclError:
            pass

    def responder_aprovacao(_evento=None):
        ap = estado["aprovacao"]
        if ap is None or not ap["liga"]:
            return
        texto = ap["entrada"].get()
        if not texto.isprintable():
            ap["aviso"].config(text="⚠ Texto com caractere invisível não foi enviado.")
            return
        if controlador.responder(ap["id"], texto, "aprovacao"):
            mostrar(f"Resposta na janela de autorização: {texto or '(vazia: recusado)'}\n")
        else:
            mostrar("⚠ O pedido já tinha sido encerrado: nada foi enviado ao portão.\n")
        fechar_aprovacao()
        ajustar_botao()

    def recusar_aprovacao(_evento=None):
        ap = estado["aprovacao"]
        if ap is None:
            return
        if controlador.responder(ap["id"], "", "aprovacao"):
            mostrar("Recusado na janela de autorização.\n")
        fechar_aprovacao()
        ajustar_botao()

    def abrir_aprovacao(identificador, linhas, prompt):
        trazer_a_frente()
        fechar_aprovacao()
        armar()
        topo = tk.Toplevel(raiz)  # sem grab: o Parar da janela principal continua ao alcance
        topo.title("Autorização do QUANTUM")
        topo.geometry("720x480")
        topo.transient(raiz)
        aviso_ap = tk.Label(topo, text=AVISO_AUTORIZACAO, anchor="w")
        aviso_ap.pack(fill="x", padx=8, pady=(8, 0))
        quadro_ap = tk.Frame(topo)
        quadro_ap.pack(fill="both", expand=True, padx=8, pady=8)
        rolagem_ap = tk.Scrollbar(quadro_ap)
        rolagem_ap.pack(side="right", fill="y")
        texto_ap = tk.Text(quadro_ap, wrap="word", state="disabled",
                           yscrollcommand=rolagem_ap.set)
        texto_ap.pack(side="left", fill="both", expand=True)
        rolagem_ap.config(command=texto_ap.yview)
        texto_ok = inserir(texto_ap, "\n".join(linhas) + "\n", estrito=True)
        if not texto_ok:
            inserir(texto_ap, "⚠ Não foi possível mostrar o pedido inteiro. RECUSE (botão Recusar).\n")
        texto_ap.yview_moveto(0.0)
        tk.Label(topo, text=" ".join(prompt.split()), anchor="w",
                 wraplength=680, justify="left").pack(fill="x", padx=8)
        linha = tk.Frame(topo)
        linha.pack(fill="x", padx=8, pady=8)
        entrada = tk.Entry(linha, state="disabled")
        entrada.pack(side="left", fill="x", expand=True)
        botao_resp = tk.Button(linha, text="Responder", state="disabled",
                               command=responder_aprovacao)
        botao_resp.pack(side="left", padx=(8, 0))
        botao_rec = tk.Button(linha, text="Recusar", command=recusar_aprovacao)
        botao_rec.pack(side="left", padx=(8, 0))
        ap = {
            "id": identificador, "topo": topo, "entrada": entrada, "texto": texto_ap,
            "botao": botao_resp, "aviso": aviso_ap, "liga": False, "focada": False,
            "texto_ok": texto_ok,
            "liberar_em": time.monotonic() + atraso_armar_ms / 1000,
        }
        estado["aprovacao"] = ap
        entrada.bind("<Return>", responder_aprovacao)
        topo.bind("<Escape>", recusar_aprovacao)
        topo.protocol("WM_DELETE_WINDOW", recusar_aprovacao)
        topo.update_idletasks()
        topo.lift()

        def conferir():
            if estado["aprovacao"] is not ap:
                return
            if not ap["liga"]:
                fim_visivel = texto_ap.yview()[1] >= 0.999
                if ap["texto_ok"] and time.monotonic() >= ap["liberar_em"] and fim_visivel:
                    ap["liga"] = True
                    entrada.config(state="normal")
                    botao_resp.config(state="normal")
            if ap["liga"]:
                # O foco só vai para o campo de autorização quando o Flavio parou de digitar
                # na conversa há 1 s; senão o resto do que ele digita cairia na resposta.
                # Enquanto isso o campo está ligado, e ele pode clicar nele.
                if time.monotonic() - estado["ultima_tecla"] >= atraso_armar_ms / 1000:
                    ap["focada"] = True
                    entrada.focus_force()
                    return
            depois(30, conferir)

        depois(30, conferir)

    # --- comando de voz ------------------------------------------------------

    def pode_ouvir():
        """A fala de agora é um pedido novo? Nunca com trabalho, pergunta ou autorização em andamento."""
        return (not controlador.ocupado and controlador.pergunta_pendente is None
                and estado["pergunta"] is None and estado["aprovacao"] is None
                and not estado["fechar"] and raiz.state() != "iconic")

    def falar():
        ouvinte = estado["ouvinte"]
        if ouvinte is not None:
            calar(voz.MSG_DESLIGADO)
            return
        antigo = estado["ouvinte_antigo"]
        if antigo is not None and antigo.vivo():  # dois modelos ao mesmo tempo pesariam na memória
            mostrar("🎤 Ainda estou desligando a escuta anterior. Clique em Falar de novo daqui a pouco.\n")
            return
        ouvinte = criar_ouvinte(lambda *aviso: controlador.saida.put(("voz", *aviso)))
        estado["ouvinte"] = ouvinte
        botao_falar.config(text="Parar de ouvir")
        rotulo_voz.pack(fill="x", padx=8, before=barra)
        ouvinte.permitir(pode_ouvir())
        ouvinte.ligar()

    def calar(motivo=""):
        ouvinte = estado["ouvinte"]
        if ouvinte is None:
            return
        estado["ouvinte"], estado["ouvinte_antigo"] = None, ouvinte
        ouvinte.desligar()
        botao_falar.config(text="Falar")
        rotulo_voz.pack_forget()
        if motivo:
            mostrar(f"🎤 {motivo}\n")

    def ao_ouvir(ouvinte, tipo, texto):
        if ouvinte is not estado["ouvinte"]:
            return  # aviso atrasado de uma escuta já desligada
        if tipo == "estado":
            rotulo_voz.config(text=f"🎤 {texto}")
        elif tipo == "fim":
            calar(texto)
        elif tipo == "frase" and pode_ouvir():
            tratar_frase(voz.preparar(texto))

    def tratar_frase(texto):
        if not controlador.texto_valido(texto):
            return
        para_onde = voz.destino(texto, controlador.modo_local(), main.extrair_nome_atribuido(texto)[0])
        if para_onde == voz.PARAR_DE_OUVIR:
            calar(voz.MSG_DESLIGADO + " Para acionar o freio, use o botão Parar.")
            return
        escrito = campo.get()
        if para_onde == voz.DIRETO and not escrito:
            mostrar(f"Você (voz): {texto}\n")
            controlador.conferir_guardiao()
            controlador.enviar_pedido_novo(texto)
            ajustar_botao()
            return
        if time.monotonic() - estado["ultima_tecla"] < atraso_armar_ms / 1000:
            mostrar(f"🎤 Você estava digitando, então não juntei o que ouvi: {texto}\n")
            return
        # Espera o clique. Uma frase nova troca a falada antes; o que foi digitado à mão nunca é apagado.
        if escrito and escrito != estado["da_voz"]:
            texto = f"{escrito.rstrip()} {texto}"
        campo.delete(0, "end")
        campo.insert(0, texto)
        estado["da_voz"] = texto
        # Um Enter ou clique já a caminho era para o texto de antes: não leva a frase ouvida junto.
        estado["liberar_em"] = time.monotonic() + atraso_armar_ms / 1000
        mostrar("🎤 A frase está no campo de texto. Confira e clique em Enviar.\n")

    def cuidar_da_voz():
        if estado["ouvinte"] is not None:
            estado["ouvinte"].permitir(pode_ouvir())

    def ao_tocar(_evento):
        if estado["ouvinte"] is not None:
            estado["ouvinte"].tocou()

    # --- entrada, Parar, fechar -----------------------------------------------

    def enviar(_evento=None):
        texto = campo.get()
        identificador = estado["pergunta"]
        if identificador is not None:
            if time.monotonic() < estado["liberar_em"]:
                campo.delete(0, "end")
                return
            if not texto.isprintable():
                mostrar("⚠ Texto com quebra de linha ou caractere invisível não foi enviado.\n")
                return
            campo.delete(0, "end")
            prompt = estado["prompt"]
            if controlador.responder(identificador, texto, "pergunta"):
                mostrar(f"{prompt}{texto}\n")
            ajustar_botao()
            return
        if not texto.strip() or controlador.ocupado:
            return
        if texto == estado["da_voz"] and time.monotonic() < estado["liberar_em"]:
            return  # a frase ouvida acabou de entrar no campo: o texto fica lá
        if not controlador.texto_valido(texto):
            mostrar("⚠ Texto com quebra de linha ou caractere invisível não foi enviado.\n")
            return
        campo.delete(0, "end")
        mostrar(f"Você: {texto}\n")
        controlador.conferir_guardiao()
        controlador.enviar(texto)
        ajustar_botao()

    def parar():
        calar(voz.MSG_DESLIGADO)
        if controlador.pergunta_pendente is not None:
            mostrar("⚠ Parar: o pedido que esperava foi recusado, e tudo será recusado até reiniciar.\n")
        elif controlador.ocupado:
            mostrar(
                "⚠ Parar entra na fila e vale quando o QUANTUM terminar o que está "
                "fazendo. Se há pergunta esperando, ela é recusada.\n"
            )
        else:
            mostrar("Você: parar\n")
        controlador.parar()
        ajustar_botao()

    def ver_tela():
        if (controlador.ocupado or controlador.pergunta_pendente is not None
                or str(botao_tela["state"]) == "disabled"):
            return
        botao_tela.config(state="disabled")  # um pedido por vez
        mostrar("Você: tela\n")
        raiz.iconify()

        def voltar():
            # Volta quando o núcleo pergunta (s/n) ou termina; nunca antes da captura.
            if controlador.ocupado and controlador.pergunta_pendente is None:
                depois(200, voltar)
                return
            raiz.deiconify()
            botao_tela.config(state="normal")

        def pedir_tela():
            controlador.enviar("tela")
            ajustar_botao()
            depois(300, voltar)

        depois(800, pedir_tela)

    def fechar():
        controlador.encerrar()
        raiz.destroy()

    def pedir_fechar():
        # Pergunta esperando + fechar = recusa (o portão nega e audita).
        controlador.recusar_pendente()
        if estado["sempre"] and not estado["falhou"]:
            # T32 (D1): no modo sempre disponível o X só minimiza; `sair` encerra.
            try:
                raiz.iconify()
            except tk.TclError:
                pass
            return
        # Fechar no meio de uma gravação pode deixar um arquivo pela metade:
        # o primeiro pedido, com o QUANTUM ocupado, só avisa; o segundo fecha.
        if controlador.ocupado and not estado["pediu_fechar"]:
            estado["pediu_fechar"] = True
            mostrar("⚠ O QUANTUM está trabalhando. Feche de novo para sair mesmo assim.\n")
            return
        fechar()

    def tratar(item):
        tipo = item[0]
        try:
            if tipo == "texto":
                mostrar(item[1])
            elif tipo == "voz":
                ao_ouvir(*item[1:])
            elif tipo == "fim":
                if not item[1]:
                    if estado["sempre"] and controlador.falha_ao_iniciar:
                        # Sem terminal, o aviso de falha precisa ser visto: a janela fica.
                        estado["falhou"] = True
                        trazer_a_frente()
                    else:
                        estado["fechar"] = True
            elif tipo == "pergunta":
                comecar_pergunta(item[1], item[3])
            elif tipo == "aprovacao":
                abrir_aprovacao(item[1], item[2], item[3])
            elif tipo == "encerrar":
                terminar_pergunta(item[1])
            elif tipo == "limpar":
                campo.delete(0, "end")
        except Exception as erro:  # noqa: BLE001
            # A janela segue viva. Pergunta que não pôde ser mostrada é recusada.
            if tipo in ("pergunta", "aprovacao"):
                controlador.recusar_pendente()
            try:
                mostrar(f"⚠ Erro ao mostrar na janela: {type(erro).__name__}\n")
            except Exception:  # noqa: BLE001
                pass

    def drenar():
        try:
            while True:
                item = controlador.saida.get_nowait()
                tratar(item)
        except queue.Empty:
            pass
        ajustar_botao()
        cuidar_da_voz()
        ajustar_guardiao()
        if estado["fechar"]:
            depois(600, fechar)
            return
        depois(atraso_ms, drenar)

    botao_enviar.config(command=enviar)
    botao_parar.config(command=parar)
    botao_tela.config(command=ver_tela)
    botao_falar.config(command=falar)
    raiz.bind("<ButtonPress>", ao_tocar, add="+")
    raiz.bind("<KeyPress>", ao_tocar, add="+")
    campo.bind("<Return>", enviar)
    campo.bind("<Key>", lambda _evento: estado.__setitem__("ultima_tecla", time.monotonic()), add="+")
    raiz.protocol("WM_DELETE_WINDOW", pedir_fechar)
    raiz.bind("<Destroy>", ao_destruir)
    if sempre:
        # D5: sem console, um erro dentro de um comando do Tk aparece na janela (só o tipo).
        raiz.report_callback_exception = lambda tipo, _valor, _rastro: mostrar(
            sempre_disponivel.aviso_de_erro(tipo)
        )
        raiz.bind("<Map>", ao_voltar)
        raiz.bind("<FocusIn>", ao_voltar)  # janela aberta atrás de outras / depois do Win+L
        raiz.iconify()  # D1: minimizada; o botão na barra de tarefas é o jeito de chamar
    raiz.bind("<Map>", ao_olhar, add="+")
    raiz.bind("<FocusIn>", ao_olhar, add="+")
    rotulo_guardiao.bind("<Button-1>", lambda _evento: controlador.conferir_guardiao())
    controlador.iniciar()
    campo.focus_set()
    drenar()
    if ao_iniciar is not None:
        raiz.after(0, ao_iniciar, SimpleNamespace(
            raiz=raiz, tela=tela, campo=campo, enviar=botao_enviar,
            parar=botao_parar, pedir_fechar=pedir_fechar, mostrar=mostrar,
            rotulo=rotulo, rotulo_guardiao=rotulo_guardiao, ao_olhar=ao_olhar,
            aprovacao=lambda: estado["aprovacao"],
            pergunta=lambda: estado["pergunta"],
            responder_aprovacao=responder_aprovacao, recusar_aprovacao=recusar_aprovacao,
            estado=estado, limpar_tela=limpar_tela, ao_voltar=ao_voltar,
            falar=botao_falar, rotulo_voz=rotulo_voz,
        ))
    raiz.mainloop()
    if estado["ouvinte_antigo"] is not None:
        estado["ouvinte_antigo"].aguardar_fim(2)


USO = "Uso: python janela.py [--terminal | --sempre]"


def _janela_de_aviso(texto):
    """Janela simples de aviso (T32): sem núcleo, sem rede; só texto e o botão Fechar."""
    import tkinter as tk

    raiz = tk.Tk()
    try:
        raiz.tk.call("rename", "send", "")
    except tk.TclError:
        pass
    raiz.title("QUANTUM")
    tk.Label(raiz, text=texto, wraplength=420, justify="left").pack(padx=16, pady=16)
    tk.Button(raiz, text="Fechar", command=raiz.destroy).pack(pady=(0, 16))
    try:  # o atalho do Windows pode abrir a primeira janela minimizada: o aviso precisa ser visto
        raiz.deiconify()
        raiz.lift()
    except tk.TclError:
        pass
    raiz.mainloop()


def iniciar(argumentos):
    """Entrada de `python janela.py [--terminal | --sempre]`. Devolve 0 se abriu, 1 se recusou.

    Ordem do `--sempre` (T32): ramo main (D11) -> uma instância só (D6) -> saída
    na janela (D5) -> janela minimizada. O núcleo (`Nucleo`) só é criado depois de o ramo ser
    conferido. A conferência protege contra esquecer um ramo aberto, não contra um ramo que
    altere este próprio arquivo (limite aceito, `docs/t32_sempre_disponivel.md` §10)."""
    if argumentos not in ([], ["--terminal"], ["--sempre"]):
        raise SystemExit(USO)
    sempre = argumentos == ["--sempre"]
    terminal = argumentos == ["--terminal"]
    if sempre:
        liberado, mensagem = sempre_disponivel.conferir_ramo()
        if not liberado:
            _janela_de_aviso(mensagem)
            return 1
    _, motivo = sempre_disponivel.pegar_trava()
    if motivo == sempre_disponivel.TRAVA_OCUPADA:
        if terminal:
            main.CanalTerminal().escrever(sempre_disponivel.MSG_JA_ABERTO_TERMINAL)
        else:
            _janela_de_aviso(
                sempre_disponivel.MSG_JA_ABERTO_JANELA if sempre
                else sempre_disponivel.MSG_JA_ABERTO_TERMINAL
            )
        return 1
    if motivo is not None and sempre:
        _janela_de_aviso(sempre_disponivel.MSG_SEM_TRAVA_SEMPRE)
        return 1
    try:
        if sempre:
            controlador = Controlador(
                perguntas_na_janela=True, relogio=sempre_disponivel.RelogioInatividade(),
            )
            sempre_disponivel.instalar_saida_na_janela(sys, threading, controlador.saida)
            abrir_janela(controlador, sempre=True)
        else:
            controlador = Controlador(perguntas_na_janela=not terminal)
            if motivo is not None:
                controlador.saida.put(("texto", sempre_disponivel.MSG_SEM_TRAVA_AVISO + "\n"))
            abrir_janela(controlador)
    finally:
        sempre_disponivel.liberar_trava()
    return 0


if __name__ == "__main__":
    iniciar(sys.argv[1:])
