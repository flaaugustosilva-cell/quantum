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
- Menu e botões de resposta (`botoes_janela.py`): cada item vira o mesmo comando que o Flavio
  digitaria, e os botões (Sim, Não, Salvar nota…) só respondem às perguntas da conversa, com o
  mesmo atraso contra clique sem querer. Nenhum responde ao portão.
- Cada pergunta tem um identificador aleatório; a resposta vale uma vez, só
  para ela. Sem resposta em 10 minutos, "Parar" ou fechar a janela: recusa.
- Rodada 004: a janela aparece antes de carregar o núcleo (`main.py` é importado no fio de trabalho). As
  sugestões acima do campo são itens do menu: escolher uma é igual a clicar no menu, com os mesmos avisos.
  A seta para cima repete um pedido desta conversa; a lista fica só na memória e some com a tela limpa.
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

import datetime
import queue
import secrets
import sys
import threading
import time
from types import SimpleNamespace

import abrir_estudar
import aparencia
import barra_janela
import botoes_janela
import chamada_voz
import fala
import pedido_comum
import sempre_disponivel
import tela_travada
import voz
from proposta_comando import identificar_proposta
from versao import VERSAO

AVISO_DA_JANELA = (
    "Confirmações (sim, s/n, CONFIRMO...) são respondidas no TERMINAL, não aqui."
)
AVISO_NA_JANELA = (
    "Quando eu precisar da sua autorização, quem pergunta é o guardião. Nenhum botão desta janela autoriza."
)
TEXTO_GUARDIAO = {
    "aberto": "● Guardião aberto",
    "fechado": ("○ Guardião fechado. Para abrir, clique no ícone QUANTUM e digite a senha dele. "
                "Se ele já está aberto, clique aqui."),
    "freio": "■ Parado por você: recuso tudo o que pede autorização. "
             "Para voltar: no menu Iniciar, abra QUANTUM Guardião e clique em Fechar o guardião; depois feche o QUANTUM (menu Ajustes) e clique no ícone.",
    None: "",  # o núcleo ainda não abriu, ou a porta não é a do guardião
}
AVISO_AUTORIZACAO = (
    "Leia o pedido até o fim. Para autorizar, escreva a resposta. Na dúvida, clique em Recusar."
)
TEXTO_PEDIDO = {
    "celular": "Esperando a sua digital no celular.",
    "pc": "Esperando a sua resposta no cartão do guardião.",
}
PRAZO_RESPOSTA_S = 600  # sem resposta em 10 minutos = recusa
CHAMAR_DESLIGADO, CHAMAR_LIGADO = "Chamar pela voz", "Parar de esperar a chamada"
ESPERA_DO_PEDIDO_S = 10  # depois de "Quantum", quanto tempo espero o pedido
CHAMADA_TOTAL_S = 40  # e o prazo de tudo, que nem música nem ruído esticam
NAO_ESCONDER_DE_NOVO_S = 600  # a chamada pela voz já escondeu a conversa antiga
CONFERINDO, CHAMADO = "conferindo", "chamado"  # o som pareceu a chamada; a frase confirmou que era
FALA_BASE_MS, FALA_POR_LETRA_MS = 30_000, 150  # bem mais que o tempo de falar: passou disso, o som travou
ECO_MS = 250  # depois de falar, o som ainda ecoa: o microfone espera
ATRASO_ARMAR_MS = 1000  # tempo em que as teclas são descartadas quando uma pergunta chega
# Começos das linhas com que o portão abre um pedido (conferidos contra o autorizacao.py
# por um teste): a memória do texto de autorização recomeça aqui.
_CABECALHOS_DO_PORTAO = (
    "🔐 Pedido de autorização",
    "🌐 Leitura externa →",
    "↩️ Pedido para desfazer",
)
MAX_PEDIDOS_LEMBRADOS = 30  # seta para cima: só na memória, nunca respostas a perguntas
# O que o núcleo escreve ao abrir e a janela não repete: contas de arquivos, a lista de comandos (está nos menus) e o
# guardião fechado (o rótulo do topo mostra, e acompanha quando ele abre). Todo o resto aparece, inclusive os avisos.
_ABERTURA_ESCONDIDA = ("====", "QUANTUM v", "✓ ", "Digite 'sair'", "Comandos: ", "⚠️ O guardião não está aberto")
SAUDACAO = ("Oi! Escreva o que você precisa, do seu jeito, ou escolha num dos menus. Por exemplo: "
            "“abra o Chrome”, “como está o meu computador?” ou “o que tem na tela?”.\n")
_ENCERRAR = object()
_RECUSA = object()
PRAZO_ENVIO_FALADO_S = 60  # depois disso, o "enviar" falado não leva mais a frase: é preciso conferir e clicar
TETO_DA_CONVERSA_S = 180   # uma chamada abre conversa por este tempo, no máximo; depois, "Quantum" de novo


class _Falado(str):
    """Pedido que veio do microfone, inteiro ou em parte: o núcleo não o guarda como frase digitada."""


class _DeLonge(_Falado):
    """Falado depois do chamado "Quantum": o núcleo declara o que pode ser lido em voz alta (A12.1)."""


def _canal_do_terminal():
    """O canal do terminal só é preciso na fase 1 ou numa falha: o núcleo não pesa na abertura da janela."""
    import main
    return main.CanalTerminal()


def _abrir_nucleo(canal):
    import main
    return main.Nucleo(canal)


class _Pendente:
    """Uma pergunta esperando resposta: identificador aleatório e fila própria."""

    def __init__(self, tipo):
        self.id = secrets.token_hex(16)
        self.tipo = tipo  # "pergunta" (campo de conversa) ou "aprovacao" (portão)
        self.fila = queue.Queue()


class CanalJanela:
    """Escreve numa fila para a janela. Pergunta pelo terminal (fase 1) ou pela
    janela (fase 2, `na_janela=True`)."""

    # Na janela o diagnóstico só é útil quando solicitado pelo usuário.
    adiar_diagnostico = True

    def __init__(self, saida, canal_terminal=None, na_janela=False, prazo=PRAZO_RESPOSTA_S):
        self._saida = saida
        self._canal_terminal = canal_terminal
        self._na_janela = na_janela
        self._prazo = prazo
        self._trava = threading.Lock()
        self._pendente = None
        self._recusar_tudo = False
        self._linhas_aprovacao = []
        self.abrindo = False  # só enquanto o núcleo abre

    @property
    def _terminal(self):
        if self._canal_terminal is None:
            self._canal_terminal = _canal_do_terminal()
        return self._canal_terminal

    def escrever(self, *args, sep=" ", end="\n", **_):
        texto = sep.join(str(parte) for parte in args) + end
        if self.abrindo and (not texto.strip() or texto.lstrip().startswith(_ABERTURA_ESCONDIDA)):
            return
        self._saida.put(("texto", texto))

    def escrever_publico(self, *args, sep=" ", end="\n", **_):
        """Igual ao `escrever`, mas pode ser lido em voz alta num chamado de longe (A12.1)."""
        self._saida.put(("publico", sep.join(str(parte) for parte in args) + end))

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
            self._saida.put(("texto", f"⚠ Preciso da sua autorização, na janela que abriu: {resumo}\n"))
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
        self.perguntas_na_janela = perguntas_na_janela
        self.canal = CanalJanela(self.saida, canal_terminal, perguntas_na_janela, prazo)
        self._criar_nucleo = criar_nucleo or _abrir_nucleo
        self._entrada = queue.Queue()
        self._trava = threading.Lock()
        self._parar_na_abertura = False
        self._pendentes = 1  # a abertura conta como trabalho em andamento
        self._fio = None
        self._conferindo = threading.Lock()  # uma conferência do guardião por vez

    @property
    def _terminal(self):
        return self.canal._terminal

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

    def pedido_esperando(self):
        """("celular" ou "pc", id do pedido, dá para pedir o cartão do guardião?) ou None. Só lê a memória."""
        portao = getattr(self.nucleo, "portao", None)
        try:
            onde, pedido = portao.pedido_esperando() or (None, None)
            return (onde, pedido, bool(portao.pode_mostrar_no_pc())) if onde in TEXTO_PEDIDO else None
        except Exception:  # noqa: BLE001  (sem núcleo, ou porta que não é a do guardião)
            return None

    def mostrar_no_pc(self):
        """O botão "Autorizar neste PC": só pede ao guardião que mostre o cartão dele. Nada aqui autoriza."""
        try:
            return bool(self.nucleo.portao.mostrar_no_pc())
        except Exception:  # noqa: BLE001
            return False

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

    def enviar(self, texto, falado=False, de_longe=False):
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
        self._entrada.put(_DeLonge(texto) if de_longe else _Falado(texto) if falado else texto)
        return True

    def enviar_pedido_novo(self, texto, de_longe=False):
        """Só para a voz: igual ao `enviar`, mas nunca responde a nada, nem a pergunta de conversa."""
        return self.canal.pendente() is None and self.enviar(texto, falado=True, de_longe=de_longe)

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
        self.canal.recusar_pendente(tudo=True)
        with self._trava:
            self._pendentes += 1
            nucleo = self.nucleo
            if nucleo is None:
                self._parar_na_abertura = True
        if nucleo is not None:
            self._frear(nucleo)
        self._entrada.put("parar")

    @staticmethod
    def _frear(nucleo):
        portao = getattr(nucleo, "portao", None)
        if portao is not None:
            try:
                portao.acionar_freio()
            except Exception:
                pass  # O comando parar também segue pela fila.

    def encerrar(self):
        self.canal.recusar_pendente(tudo=True)
        self._entrada.put(_ENCERRAR)

    def _terminou_um(self, continua=True):
        with self._trava:
            self._pendentes -= 1
            livre = self._pendentes == 0
        self.saida.put(("fim", continua, livre))

    def _trabalhar(self):
        self.canal.abrindo = self.perguntas_na_janela
        try:
            nucleo = self._criar_nucleo(self.canal)
        except Exception as erro:  # noqa: BLE001
            aviso = f"⚠ Não foi possível iniciar: {type(erro).__name__}\n"
            self.falha_ao_iniciar = True
            self.saida.put(("texto", aviso))
            try:
                if self._relogio is None:  # no modo --sempre não há terminal
                    self._terminal.escrever(aviso, end="")  # a janela fecha logo depois
            except Exception:  # noqa: BLE001  (o terminal vem do `main`, que pode ser o que falhou)
                pass
            finally:
                self._terminou_um(False)
            return
        finally:
            self.canal.abrindo = False
        with self._trava:
            self.nucleo = nucleo
            parar = self._parar_na_abertura
        if parar:
            self._frear(nucleo)
        if self.perguntas_na_janela:
            self.saida.put(("texto", SAUDACAO))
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
                if isinstance(texto, _DeLonge):
                    continua = nucleo.processar(str(texto), falado=True, de_longe=True)
                elif isinstance(texto, _Falado):
                    continua = nucleo.processar(str(texto), falado=True)
                else:
                    continua = nucleo.processar(texto)
            except Exception as erro:  # noqa: BLE001
                continua = True
                self.saida.put(("texto", f"⚠ Erro interno: {type(erro).__name__}\n"))
            finally:
                self._terminou_um(continua)
            if not continua:
                return


def abrir_janela(controlador=None, atraso_ms=100, ao_iniciar=None,
                 atraso_armar_ms=ATRASO_ARMAR_MS, sempre=False, visivel=False,
                 criar_ouvinte=voz.Ouvinte, criar_vigia=chamada_voz.Vigia, criar_falante=fala.Falante,
                 travada=None):
    """Cria a janela e roda até ela ser fechada (ou o usuário digitar `sair`).

    `sempre` (T32): abre minimizada, o X minimiza e só `sair` encerra. Com `visivel`, abre na tela:
    é o clique no ícone, em que o Flavio quer ver a janela.
    `ao_iniciar(peças)` é um gancho só dos testes: recebe os widgets e as
    funções dos botões."""
    import tkinter as tk
    from tkinter import ttk

    travada = travada or tela_travada.TelaTravada().agora
    controlador = controlador or Controlador(perguntas_na_janela=True)
    raiz = tk.Tk()
    try:
        raiz.tk.call("rename", "send", "")  # nenhum outro programa Tk manda comandos aqui
    except tk.TclError:
        pass
    raiz.title("QUANTUM")
    tema = aparencia.Tema(raiz)
    px = tema.px
    largura = min(px(940), raiz.winfo_screenwidth() - px(40))
    altura = min(px(660), raiz.winfo_screenheight() - px(100))
    raiz.geometry(f"{largura}x{altura}")
    raiz.minsize(min(px(760), largura), min(px(480), altura))
    tema.registrar(raiz, "fundo")
    margem = px(16)

    topo_janela = ttk.Frame(raiz)
    topo_janela.pack(fill="x", padx=margem, pady=(px(12), 0))
    ttk.Label(topo_janela, text="QUANTUM", style="Titulo.TLabel").pack(side="left")
    ttk.Label(topo_janela, text=VERSAO, style="Suave.TLabel").pack(side="left", padx=(px(8), 0), pady=(px(5), 0))
    botao_estudar = ttk.Button(topo_janela, text="Estudar")
    botao_estudar.pack(side="right", padx=(px(8), 0))
    # Chamar pela voz: começa desligado em toda sessão. A placa fica por cima de tudo enquanto o microfone espera a chamada.
    botao_chamar = ttk.Button(topo_janela, text=CHAMAR_DESLIGADO)
    if controlador.perguntas_na_janela:
        botao_chamar.pack(side="right")
    placa, rotulo_placa, botao_placa = tema.placa()
    botao_tema = ttk.Button(topo_janela, style="Leve.TButton")
    botao_tema.pack(side="right")
    botao_maior = ttk.Button(topo_janela, text="A+", width=3, style="Leve.TButton",
                             command=lambda: tema.mudar_letra(1))
    botao_maior.pack(side="right")
    botao_menor = ttk.Button(topo_janela, text="A−", width=3, style="Leve.TButton",
                             command=lambda: tema.mudar_letra(-1))
    botao_menor.pack(side="right")

    rotulo_guardiao = aparencia.quebrar(ttk.Label(raiz, text="", style="Suave.TLabel", cursor="hand2"))
    rotulo_guardiao.pack(fill="x", padx=margem, pady=(px(2), 0))
    # Pedido que espera o Flavio no guardião; só aparece quando há um.
    faixa_pedido = ttk.Frame(raiz, style="Faixa.TFrame")
    botao_pc = ttk.Button(faixa_pedido, text="Autorizar neste PC", style="Sugestao.TButton")
    rotulo_pedido = aparencia.quebrar(ttk.Label(faixa_pedido, style="Faixa.TLabel"))
    rotulo_pedido.pack(side="left", fill="x", expand=True, padx=px(12), pady=px(8))
    aviso = aparencia.quebrar(ttk.Label(
        raiz, style="Suave.TLabel",
        text=AVISO_NA_JANELA if controlador.perguntas_na_janela else AVISO_DA_JANELA,
    ))
    aviso.pack(fill="x", padx=margem)

    faixa = ttk.Frame(raiz)  # o menu: cada item vira o comando que seria digitado
    faixa.pack(fill="x", padx=px(8), pady=(px(8), 0))
    menus = []

    quadro = ttk.Frame(raiz)
    rolagem = ttk.Scrollbar(quadro)
    rolagem.pack(side="right", fill="y")
    tela = tk.Text(quadro, wrap="word", state="disabled", yscrollcommand=rolagem.set, width=20, height=4)
    tela.pack(side="left", fill="both", expand=True)
    tema.registrar(tela, "conversa")
    rolagem.config(command=tela.yview)

    rotulo = aparencia.quebrar(ttk.Label(raiz, text="", style="Pergunta.TLabel"))
    como_entendi = aparencia.quebrar(ttk.Label(raiz, text="", style="Suave.TLabel"))  # só aparece com texto
    respostas = ttk.Frame(raiz)  # botões da pergunta ou do menu; só aparece quando há algum
    sugestoes = ttk.Frame(raiz)  # itens do menu que combinam com o que está escrito

    barra = ttk.Frame(raiz)
    # De baixo para cima, e a conversa por último: se faltar espaço, encolhe ela, nunca o campo nem o Parar.
    barra.pack(side="bottom", fill="x", padx=margem, pady=(0, margem))
    sugestoes.pack(side="bottom", fill="x", padx=margem, pady=(0, px(8)))
    rotulo.pack(side="bottom", fill="x", padx=margem)
    quadro.pack(fill="both", expand=True, padx=margem, pady=px(8))
    escrito_no_campo = tk.StringVar(raiz)
    campo = ttk.Entry(barra, textvariable=escrito_no_campo, font=tema.controle, width=10)
    campo.pack(side="left", fill="x", expand=True)
    botao_enviar = ttk.Button(barra, text="Enviar", state="disabled", style="Principal.TButton")
    botao_enviar.pack(side="left", padx=(px(8), 0))
    botao_parar = ttk.Button(barra, text="Parar tudo", style="Perigo.TButton")
    botao_parar.pack(side="left", padx=(px(8), 0))
    # P10: "Ver a tela" = o comando `tela`; a janela se esconde para não sair na captura.
    botao_tela = ttk.Button(barra, text="Ver a tela")
    botao_tela.pack(side="left", padx=(px(8), 0))
    botao_falar = ttk.Button(barra, text="Falar")
    rotulo_voz = aparencia.quebrar(ttk.Label(raiz, style="Pergunta.TLabel"))
    if controlador.perguntas_na_janela:  # na fase 1 as respostas são no terminal, longe desta janela
        botao_falar.pack(side="left", padx=(px(8), 0))

    estado = {
        "fechar": False, "pediu_fechar": False,
        "pergunta": None, "prompt": "", "liberar_em": 0.0,
        "aprovacao": None, "temporizadores": set(), "ultima_tecla": 0.0,
        "sempre": bool(sempre), "falhou": False,
        "ouvinte": None, "ouvinte_antigo": None, "da_voz": "",
        "vigia": None, "vigia_antigo": None, "chamado": None, "estado_vigia": "", "escondi_em": None,
        # `por_voz`: o último pedido foi falado. `resposta`: o que o núcleo escreveu desde ele. `fala`: número do que está sendo dito.
        "falante": None, "fala": None, "fala_ligada": True, "por_voz": False, "resposta": [], "resto": "", "envio_falado": False, "repeti": None,
        # A12.1: num chamado de longe só se fala `publico`, o que o núcleo declarou de origem pública.
        "publico": [], "de_longe": False, "resto_publico": False, "anunciar": False,
        "ditado": False, "falados": set(), "envio_ate": 0.0, "chamada_ate": 0.0,
        "montando": None, "salvar_nota": False, "pedido": None,
        "pedidos": [], "volta": 0, "ultimo_pedido": "", "sugeridos": (),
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
            if estado["vigia"] is not None:
                estado["vigia"].desligar()
                estado["vigia"], estado["vigia_antigo"] = None, estado["vigia"]
            if estado["falante"] is not None:
                estado["falante"].desligar()

    def inserir(widget, texto, estrito=False, marca=()):
        """Põe texto puro no widget (o Tk não interpreta HTML). Com `estrito`, o texto
        entra inteiro e igual ou não entra (devolve False): é o caso do pedido do portão."""
        ok = True
        widget.config(state="normal")
        try:
            widget.insert("end", texto, marca)
        except tk.TclError:
            ok = False
            if not estrito:
                widget.insert("end", texto.encode("ascii", "replace").decode("ascii"))
        widget.see("end")
        widget.config(state="disabled")
        return ok

    def mostrar(texto, marca=()):
        inserir(tela, texto, marca=marca)

    def avisar(texto):
        mostrar(texto, "aviso")

    def limpar_tela(texto=""):
        # T32 (D9): só a TELA. Memória, fatos e auditoria não mudam. A lista da seta para cima vai junto:
        # quem chama a janela não pode rever por ela o que foi escondido.
        estado["pedidos"].clear()
        estado["falados"].clear()
        estado["volta"], estado["ultimo_pedido"] = 0, ""
        silenciar()
        estado["resposta"], estado["publico"], estado["resto"] = [], [], ""  # nem pela voz o que foi escondido volta
        campo.delete(0, "end")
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

    def esconder_conversa():
        if campo.get() == estado["da_voz"]:
            campo.delete(0, "end")  # frase ouvida e nunca enviada
        modo = controlador.modo_atual()
        volta = "" if modo == "local" else " Volta ao local na próxima mensagem."
        limpar_tela(
            "Escondi a conversa anterior, porque fiquei 60 min sem uso. "
            f"Modo atual: {modo}.{volta}\n"
        )

    def ao_voltar(evento):
        # T32 (D9): depois de 60 min parado, quem chama a janela não vê a conversa antiga.
        # Não limpa no meio de um trabalho nem de uma pergunta (o texto que a precede sumiria).
        if (evento.widget is raiz and estado["sempre"] and controlador.parado_ha_muito()
                and not controlador.ocupado and estado["pergunta"] is None
                and estado["aprovacao"] is None):
            escondi_em = estado["escondi_em"]
            if escondi_em is not None and time.monotonic() - escondi_em < NAO_ESCONDER_DE_NOVO_S:
                return  # a chamada pela voz acabou de esconder: apagaria o pedido de agora
            esconder_conversa()

    def ajustar_guardiao():
        situacao = controlador.situacao_guardiao()
        texto = TEXTO_GUARDIAO[situacao]
        if rotulo_guardiao["text"] != texto:
            rotulo_guardiao.config(text=texto, style={
                "aberto": "ok.Suave.TLabel", "fechado": "aviso.Suave.TLabel",
                "freio": "perigo.Suave.TLabel"}.get(situacao, "Suave.TLabel"))
        pedido = controlador.pedido_esperando()
        if pedido == estado["pedido"]:
            return
        estado["pedido"] = pedido
        if estado["por_voz"] and controlador.ocupado:
            estado["resposta"], estado["publico"] = [], []  # o texto técnico do pedido fica na tela
            if pedido is not None:
                dizer(TEXTO_PEDIDO[pedido[0]])
        if pedido is None:
            faixa_pedido.pack_forget()
            return
        onde, _id, tem_cartao = pedido
        rotulo_pedido.config(text=TEXTO_PEDIDO[onde])
        botao_pc.pack_forget()
        if tem_cartao:
            botao_pc.config(state="normal")
            botao_pc.pack(side="right", padx=px(8), pady=px(6), before=rotulo_pedido)
        faixa_pedido.pack(fill="x", padx=margem, pady=(px(8), 0), after=rotulo_guardiao)

    def mostrar_no_pc():
        botao_pc.config(state="disabled")
        depois(2000, lambda: botao_pc.config(state="normal"))  # se o cartão não apareceu, dá para pedir de novo
        if controlador.mostrar_no_pc():
            rotulo_pedido.config(text="O guardião vai mostrar o cartão dele. Leia e responda nele.")
        else:
            rotulo_pedido.config(text="Não consegui chamar o guardião. Tente de novo, ou abra QUANTUM Guardião no menu Iniciar.")

    botao_pc.config(command=mostrar_no_pc)

    def estudar():
        # Só o clique do Flavio chega aqui: nenhum comando, texto ou modelo chama este botão.
        botao_estudar.config(state="disabled")  # um clique duplo não abre dois
        depois(3000, lambda: botao_estudar.config(state="normal"))
        if not abrir_estudar.abrir():
            avisar("⚠ Não achei o Chrome, onde ficam os seus estudos, e por isso não abri em outro navegador. Tente QUANTUM Estudar, no menu Iniciar.\n")

    botao_estudar.config(command=estudar)

    def ao_olhar(evento):
        # A janela voltou à tela ou recebeu o foco: confere se o guardião foi aberto nesse meio-tempo.
        if evento.widget is raiz:
            controlador.conferir_guardiao()

    def ajustar_botao():
        respondendo = estado["pergunta"] is not None
        item = estado["montando"]
        botao_enviar.config(
            text="Responder" if respondendo else item.botao if item and item.pergunta else "Enviar",
            state="normal" if (respondendo or not controlador.ocupado) else "disabled",
        )
        livre = "disabled" if respondendo or controlador.ocupado else "normal"
        for menu in menus:
            if str(menu["state"]) != livre:
                menu.config(state=livre)
        ajustar_sugestoes()

    # --- sugestões e pedidos repetidos ----------------------------------------

    botoes_sugestao = []

    def ajustar_sugestoes():
        """Só mostra itens do menu. Com pergunta, autorização, item escolhido ou trabalho em curso, some."""
        if (controlador.ocupado or estado["pergunta"] is not None or estado["aprovacao"] is not None
                or estado["montando"] is not None):
            itens = ()
        else:
            escrito = escrito_no_campo.get()
            itens = (botoes_janela.sugerir(escrito) if escrito.strip()
                     else botoes_janela.proximos(estado["ultimo_pedido"]))
        if itens == estado["sugeridos"]:
            return
        estado["sugeridos"] = itens
        for n, botao in enumerate(botoes_sugestao):
            if n < len(itens):
                botao.config(text=itens[n].nome)
                botao.pack(side="left", padx=(0, px(6)))
            else:
                botao.pack_forget()

    def escolher_sugestao(n):
        if n < len(estado["sugeridos"]):
            item = estado["sugeridos"][n]
            campo.delete(0, "end")  # o que estava escrito era a busca
            campo.focus_set()  # senão um Enter repetido cairia no botão, que logo mostra outra sugestão
            escolher_item(item)

    def descer_para_sugestoes(_evento=None):
        if estado["volta"]:
            return andar_nos_pedidos(-1)
        if estado["sugeridos"]:
            botoes_sugestao[0].focus_set()
        return "break"

    def andar_nas_sugestoes(n):
        if 0 <= n < len(estado["sugeridos"]):
            botoes_sugestao[n].focus_set()
        return "break"

    def andar_nos_pedidos(passo):
        """Seta para cima e para baixo: pedidos já feitos nesta conversa. Só escreve no campo; não envia."""
        if estado["pergunta"] is not None or estado["montando"] is not None:
            return "break"
        volta = min(len(estado["pedidos"]), max(0, estado["volta"] + passo))
        if volta != estado["volta"]:
            campo.delete(0, "end")
            if volta:
                campo.insert(0, estado["pedidos"][-volta])
                estado["ditado"] = estado["pedidos"][-volta] in estado["falados"]  # corrigir depois não a faz digitada
            estado["volta"] = volta
        return "break"

    def procurar_comando(_evento=None):
        campo.focus_set()
        campo.selection_range(0, "end")
        return "break"

    def pintar_barra(uma):
        try:  # é enfeite: não pode interromper a autorização nem a abertura
            uma.update_idletasks()  # antes disso o Windows ainda não criou a moldura
            barra_janela.pintar(uma, tema.cores["fundo"], tema.cores["texto"], tema.nome == "escuro")
        except tk.TclError:
            pass

    def trocar_tema():
        tema.alternar()
        pintar_barra(raiz)
        for uma in raiz.winfo_children():
            if isinstance(uma, tk.Toplevel) and not uma.overrideredirect():
                pintar_barra(uma)
        botao_tema.config(text="Tema claro" if tema.nome == "escuro" else "Tema escuro")

    for n in range(botoes_janela.MAX_SUGESTOES):
        botao = ttk.Button(sugestoes, style="Sugestao.TButton", command=lambda n=n: escolher_sugestao(n))
        botao.bind("<Return>", lambda _evento, n=n: escolher_sugestao(n))
        botao.bind("<Right>", lambda _evento, n=n: andar_nas_sugestoes(n + 1))
        botao.bind("<Left>", lambda _evento, n=n: andar_nas_sugestoes(n - 1))
        botao.bind("<Up>", procurar_comando)
        botao.bind("<Down>", procurar_comando)
        botao.bind("<Escape>", procurar_comando)
        botoes_sugestao.append(botao)

    def armar():
        # Quem estava digitando não responde sem querer a uma pergunta que acabou de chegar.
        campo.delete(0, "end")
        estado["liberar_em"] = time.monotonic() + atraso_armar_ms / 1000

    # --- menu e botões de resposta --------------------------------------------

    def limpar_respostas():
        for filho in respostas.winfo_children():
            filho.destroy()
        respostas.pack_forget()

    def mostrar_respostas(botoes, atraso):
        """Um botão por resposta. Com `atraso`, nascem desligados: um clique que já vinha não responde."""
        limpar_respostas()
        if not botoes:
            return
        criados = []
        for nome, comando in botoes:
            botao = ttk.Button(respostas, text=nome, command=comando,
                              state="disabled" if atraso else "normal")
            botao.pack(side="left", padx=(0, px(8)))
            criados.append(botao)
        respostas.pack(side="bottom", fill="x", padx=margem, pady=(px(4), px(8)), after=barra)

        def ligar():
            for botao in criados:
                try:
                    botao.config(state="normal")
                except tk.TclError:  # a pergunta já acabou e os botões saíram
                    pass

        if atraso:
            depois(atraso, ligar)

    def desistir_do_menu(_evento=None):
        if estado["montando"] is not None:
            estado["montando"] = None
            rotulo.config(text="")
            limpar_respostas()
            ajustar_botao()
            mostrar_como_entendi()

    def lembrar_pedido(texto, falado):
        """Para a seta para cima; o que veio do microfone continua marcado como falado."""
        if not estado["pedidos"] or estado["pedidos"][-1] != texto:
            estado["pedidos"].append(texto)
            del estado["pedidos"][:-MAX_PEDIDOS_LEMBRADOS]
        estado["volta"], estado["ultimo_pedido"] = 0, texto
        if falado:
            estado["falados"].add(texto)

    def pedir_ao_quantum(texto, falado=False):
        novo_pedido(por_voz=False)
        mostrar(f"Você: {texto}\n", "voce")
        lembrar_pedido(texto, falado)
        controlador.conferir_guardiao()
        controlador.enviar(texto, falado=falado)
        ajustar_botao()

    def confirmar_item(item):
        if estado["montando"] is item and not controlador.ocupado:
            desistir_do_menu()
            pedir_ao_quantum(item.comando)

    def escolher_item(item):
        if controlador.ocupado or estado["pergunta"] is not None:
            return
        desistir_do_menu()
        if not item.pergunta and not item.confirmar:
            pedir_ao_quantum(item.comando)
            return
        estado["montando"] = item
        como_entendi.pack_forget()  # o que está escrito passa a ser a resposta do menu
        rotulo.config(text=item.pergunta or item.confirmar)
        botoes = [("Cancelar", desistir_do_menu)]
        if item.confirmar:
            botoes.insert(0, (item.botao, lambda: confirmar_item(item)))
        mostrar_respostas(botoes, atraso_armar_ms if item.confirmar else 0)
        ajustar_botao()
        campo.focus_set()

    def responder_com_botao(identificador, resposta, nome):
        """Só perguntas da conversa: o tipo "pergunta" faz o canal recusar qualquer pedido do portão."""
        if estado["pergunta"] != identificador:
            return
        if resposta is botoes_janela.CANCELAR:
            controlador.recusar_pendente()
            return
        escrito = campo.get()
        if estado["prompt"] == botoes_janela.PROMPT_NOTA and escrito.strip():
            # O que ainda está no campo é a última linha da nota: vai antes do fim.
            if not escrito.isprintable():
                avisar("⚠ Não enviei: o texto tem mais de uma linha ou um sinal escondido. Escreva numa linha só.\n")
                return
            if controlador.responder(identificador, escrito, "pergunta"):
                estado["salvar_nota"] = True
                mostrar(f"> {escrito}\n")
        elif resposta == "" and escrito.strip():
            enviar()  # "Só resumir" com uma pergunta escrita: vale o que está escrito
        elif controlador.responder(identificador, resposta, "pergunta"):
            mostrar(f"Você: {nome}\n", "voce")

    # --- modo resposta (perguntas que não são do portão) --------------------

    def comecar_pergunta(identificador, prompt):
        salvar, estado["salvar_nota"] = estado["salvar_nota"], False
        if salvar and prompt == botoes_janela.PROMPT_NOTA:
            # O Flavio já clicou em Salvar nota com a última linha no campo: esta é a linha do fim.
            if controlador.responder(identificador, "fim", "pergunta"):
                mostrar("Você: Salvar nota\n", "voce")
            return
        desistir_do_menu()
        trazer_a_frente()
        armar()
        estado["pergunta"] = identificador
        estado["prompt"] = prompt
        simples, botoes = botoes_janela.respostas(prompt)
        rotulo.config(text=simples or "Responda aqui: " + " ".join(prompt.split()))
        mostrar_respostas([
            (nome, lambda resposta=resposta, nome=nome: responder_com_botao(identificador, resposta, nome))
            for nome, resposta in botoes
        ], atraso_armar_ms)
        ajustar_botao()
        campo.focus_set()
        if estado["por_voz"]:
            contexto = "".join(estado["publico" if estado["de_longe"] else "resposta"])
            estado["resposta"], estado["publico"] = [], []
            dizer(fala.cortar(fala.para_falar(contexto))[0] + " " + botoes_janela.pergunta_falada(prompt))

    def terminar_pergunta(identificador):
        if estado["pergunta"] == identificador:
            estado["pergunta"] = None
            estado["prompt"] = ""
            rotulo.config(text="")
            limpar_respostas()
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
            ap["aviso"].config(text="⚠ Não enviei: o texto tem um sinal escondido. Escreva a resposta à mão.")
            return
        if controlador.responder(ap["id"], texto, "aprovacao"):
            mostrar(f"Sua resposta ao pedido de autorização: {texto or '(vazia: recusado)'}\n")
        else:
            avisar("⚠ Esse pedido já tinha acabado. Sua resposta não foi usada.\n")
        fechar_aprovacao()
        ajustar_botao()

    def recusar_aprovacao(_evento=None):
        ap = estado["aprovacao"]
        if ap is None:
            return
        if controlador.responder(ap["id"], "", "aprovacao"):
            mostrar("Você recusou este pedido: ele não foi feito.\n")
        fechar_aprovacao()
        ajustar_botao()

    def abrir_aprovacao(identificador, linhas, prompt):
        trazer_a_frente()
        fechar_aprovacao()
        desistir_do_menu()
        estado["salvar_nota"] = False
        armar()
        topo = tk.Toplevel(raiz)  # sem grab: o Parar da janela principal continua ao alcance
        topo.title("Autorização do QUANTUM")
        topo.geometry(f"{min(px(760), raiz.winfo_screenwidth() - px(40))}x{min(px(520), raiz.winfo_screenheight() - px(100))}")
        topo.minsize(min(px(480), raiz.winfo_screenwidth() - px(40)), min(px(330), raiz.winfo_screenheight() - px(100)))
        topo.transient(raiz)
        tema.registrar(topo, "fundo")
        pintar_barra(topo)
        aviso_ap = aparencia.quebrar(ttk.Label(topo, text=AVISO_AUTORIZACAO, style="Forte.TLabel"))
        aviso_ap.pack(fill="x", padx=margem, pady=(px(12), 0))
        quadro_ap = ttk.Frame(topo)
        rolagem_ap = ttk.Scrollbar(quadro_ap)
        rolagem_ap.pack(side="right", fill="y")
        texto_ap = tk.Text(quadro_ap, wrap="word", state="disabled",
                           yscrollcommand=rolagem_ap.set)
        texto_ap.pack(side="left", fill="both", expand=True)
        tema.registrar(texto_ap, "conversa")
        rolagem_ap.config(command=texto_ap.yview)
        texto_ok = inserir(texto_ap, "\n".join(linhas) + "\n", estrito=True)
        if not texto_ok:
            inserir(texto_ap, "⚠ Não foi possível mostrar o pedido inteiro. RECUSE (botão Recusar).\n")
        texto_ap.yview_moveto(0.0)
        pergunta_ap = aparencia.quebrar(ttk.Label(topo, text=" ".join(prompt.split()), style="Pergunta.TLabel"))
        linha = ttk.Frame(topo)
        # De baixo para cima: se faltar altura, o pedido rola, e Recusar nunca some.
        linha.pack(side="bottom", fill="x", padx=margem, pady=(px(8), margem))
        pergunta_ap.pack(side="bottom", fill="x", padx=margem)
        quadro_ap.pack(fill="both", expand=True, padx=margem, pady=px(8))
        entrada = ttk.Entry(linha, state="disabled", font=tema.controle, width=10)
        entrada.pack(side="left", fill="x", expand=True)
        botao_resp = ttk.Button(linha, text="Responder", state="disabled", style="Principal.TButton",
                                command=responder_aprovacao)
        botao_resp.pack(side="left", padx=(px(8), 0))
        botao_rec = ttk.Button(linha, text="Recusar", style="Perigo.TButton", command=recusar_aprovacao)
        botao_rec.pack(side="left", padx=(px(8), 0))
        ap = {
            "id": identificador, "topo": topo, "entrada": entrada, "texto": texto_ap,
            "botao": botao_resp, "recusar": botao_rec, "aviso": aviso_ap, "liga": False, "focada": False,
            "texto_ok": texto_ok,
            "liberar_em": time.monotonic() + atraso_armar_ms / 1000,
        }
        estado["aprovacao"] = ap
        entrada.bind("<Return>", responder_aprovacao)
        topo.bind("<Escape>", recusar_aprovacao)
        topo.protocol("WM_DELETE_WINDOW", recusar_aprovacao)
        topo.update_idletasks()
        topo.lift()
        if estado["por_voz"]:
            estado["resposta"], estado["publico"] = [], []
            dizer("Preciso da sua autorização, na janela que abriu.")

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

    def sem_trabalho():
        return (estado["fala"] is None and not controlador.ocupado and not controlador.falha_ao_iniciar and controlador.pergunta_pendente is None
                and estado["pergunta"] is None and estado["aprovacao"] is None and not estado["fechar"])

    def pode_ouvir():
        """A fala de agora é para o QUANTUM? Nunca com trabalho ou autorização em andamento, enquanto ele mesmo fala ou com a tela travada."""
        return not travada() and (sem_trabalho() or espera_resposta_falada()) and (raiz.state() != "iconic" or estado["chamado"] == CONFERINDO)

    def espera_resposta_falada():
        return (estado["pergunta"] is not None and estado["por_voz"] and estado["fala"] is None and estado["aprovacao"] is None
                and not estado["fechar"] and time.monotonic() >= estado["liberar_em"] and botoes_janela.aceita_fala(estado["prompt"]))

    # --- resposta em voz alta --------------------------------------------------

    def novo_pedido(por_voz):
        silenciar()
        estado["por_voz"], estado["resposta"], estado["resto"], estado["envio_falado"] = por_voz, [], "", False
        # Guardado no pedido: a escuta pode desligar (10 s) antes de a resposta chegar.
        estado["publico"], estado["de_longe"], estado["resto_publico"] = [], estado["chamado"] == CHAMADO, False

    def dizer(texto):
        """Fala um texto já arrumado. O microfone fica fechado até o fim, para o QUANTUM não ouvir a si mesmo."""
        if not estado["fala_ligada"] or not controlador.perguntas_na_janela or not texto.strip():
            return
        if travada():
            return  # com Win+L, quem está perto não ouve a conversa
        for escuta in (estado["ouvinte"], estado["vigia"]):
            if escuta is not None:
                escuta.permitir(False)  # o microfone começa a fechar antes do primeiro som
        if estado["falante"] is None:
            estado["falante"] = criar_falante(lambda *aviso: controlador.saida.put(("fala", *aviso)))
        numero = estado["fala"] = estado["falante"].dizer(texto)
        depois(FALA_BASE_MS + FALA_POR_LETRA_MS * len(texto), lambda: fala_presa(numero))
        cuidar_da_voz()
        botao_falar.config(text="Parar a fala")
        if estado["chamado"]:
            mostrar_placa("Respondendo…")

    def dizer_resposta(texto, publico=False):
        estado["resto_publico"] = publico
        agora, estado["resto"] = fala.cortar(texto)
        dizer(f"{agora} {fala.MAIS}" if estado["resto"] else agora)

    def silenciar():
        if estado["fala"] is not None:
            numero = estado["fala"]
            estado["falante"].calar()
            depois(ECO_MS, lambda: fim_da_fala(numero))

    def fala_presa(numero):
        if estado["fala"] == numero:  # o aparelho de som não respondeu (fone que sumiu): sem isto, o microfone não voltaria
            silenciar()
            estado["fala_ligada"] = False
            mostrar("🔈 A saída de som não respondeu. Vou responder só na tela; para tentar de novo, diga “responda em voz alta”.\n")

    def fim_da_fala(numero):
        if estado["fala"] == numero:
            estado["fala"] = None
            botao_falar.config(text="Falar" if estado["ouvinte"] is None else "Parar de ouvir")

    def ao_falar(falante, tipo, numero, texto):
        if falante is not estado["falante"] or numero != estado["fala"]:
            return  # aviso atrasado de uma fala já trocada
        if tipo == "erro":  # falharia em toda resposta: avisa uma vez
            estado["fala_ligada"] = False
            mostrar(f"🔈 {texto} Enquanto isso, respondo só na tela.\n")
        depois(ECO_MS, lambda: fim_da_fala(numero))

    def pedido_a_janela(acao):
        """Frases que são para a janela. Devolve False se, agora, a frase não significa isso."""
        longe = estado["chamado"] is not None
        if acao == voz.CONTINUAR:
            if not estado["resto"]:
                return False
            if longe and not estado["resto_publico"]:
                dizer("Essa resposta eu mostro só na tela.")
            else:
                dizer_resposta(estado["resto"], estado["resto_publico"])
        elif acao == voz.REPETIR:
            # De longe, só o que foi pedido de longe e falando: uma conta digitada ou pedida no botão é dele.
            pode = not longe or (estado["de_longe"] and estado["por_voz"])
            texto = fala.resposta_para_falar(estado["publico" if longe else "resposta"]) if pode else ""
            if texto:
                dizer_resposta(texto, publico=longe)
            elif longe and estado["resposta"]:
                dizer("Essa resposta eu mostro só na tela.")
            else:
                dizer("Ainda não há resposta para ler.")
        elif acao in (voz.SO_NA_TELA, voz.EM_VOZ_ALTA):
            estado["fala_ligada"] = acao == voz.EM_VOZ_ALTA
            mostrar("🔈 " + ("Vou responder em voz alta ao que você pedir falando.\n" if estado["fala_ligada"] else
                            "Vou responder só na tela. Para mudar, diga “responda em voz alta”.\n"))
            dizer("Certo, volto a responder em voz alta.")
        elif acao == voz.ENCERRAR:
            estado["envio_falado"] = False
            calar("" if estado["chamado"] else voz.MSG_DESLIGADO)
        else:
            frase = estado["da_voz"]
            if not frase or campo.get() != frase:
                return False
            if acao == voz.APAGAR:
                campo.delete(0, "end")
                estado["da_voz"], estado["envio_falado"], estado["ditado"] = "", False, False
                mostrar("🎤 Apaguei a frase. Nada foi enviado.\n")
                dizer("Apaguei. Nada foi enviado.")
            elif estado["envio_falado"] and time.monotonic() > estado["envio_ate"]:
                estado["envio_falado"] = False
                mostrar("🎤 Essa frase ficou parada: confira e clique em Enviar.\n")
                dizer("Essa frase ficou parada: confira e clique em Enviar.")
            elif estado["envio_falado"]:
                campo.delete(0, "end")
                estado["da_voz"], estado["ditado"] = "", False
                enviar_falado(frase)
            else:
                dizer("Esse pedido precisa do clique em Enviar, na tela.")
        return True

    def enviar_falado(texto):
        novo_pedido(por_voz=True)
        mostrar(f"Você (voz): {texto}\n", "voce")
        controlador.conferir_guardiao()
        controlador.enviar_pedido_novo(texto, de_longe=estado["de_longe"])
        ajustar_botao()

    def responder_falando(texto):
        prompt = estado["prompt"]
        if voz.destino(texto, True) == voz.PARAR_DE_OUVIR:
            parar_de_ouvir()
            return
        acao = voz.para_a_janela(texto)
        if acao in (voz.SO_NA_TELA, voz.EM_VOZ_ALTA, voz.ENCERRAR):
            pedido_a_janela(acao)
            return
        resposta = botoes_janela.resposta_falada(prompt, texto, controlador.modo_local())
        if resposta is None:
            mostrar(f"🎤 Ouvi “{texto}”, mas não usei como resposta.\n")
            if estado["repeti"] != estado["pergunta"]:  # uma vez só: uma TV ligada não pode manter a pergunta se repetindo
                estado["repeti"] = estado["pergunta"]
                dizer(botoes_janela.pergunta_falada(prompt))
        elif resposta is botoes_janela.CANCELAR:
            controlador.recusar_pendente()
        elif controlador.responder(estado["pergunta"], resposta, "pergunta"):
            mostrar(f"Você (voz): {texto}\n", "voce")

    # --- o botão Falar e a escuta ------------------------------------------------

    def falar():
        if estado["fala"] is not None:
            silenciar()
            return
        ouvinte = estado["ouvinte"]
        if ouvinte is not None:
            estado["envio_falado"] = False
            calar("Parei de ouvir. A espera por “Quantum” continua ligada." if estado["vigia"] else voz.MSG_DESLIGADO)
            return
        antigo = estado["ouvinte_antigo"]
        if antigo is not None and antigo.vivo():  # dois modelos ao mesmo tempo pesariam na memória
            mostrar("🎤 Ainda estou desligando a escuta anterior. Clique em Falar de novo daqui a pouco.\n")
            return
        comecar_a_ouvir()

    def comecar_a_ouvir(**opcoes):
        ouvinte = criar_ouvinte(lambda *aviso: controlador.saida.put(("voz", *aviso)), **opcoes)
        estado["ouvinte"] = ouvinte
        if estado["fala"] is None:
            botao_falar.config(text="Parar de ouvir")
        rotulo_voz.pack(side="bottom", fill="x", padx=margem, pady=(0, px(6)), before=quadro)
        ouvinte.permitir(pode_ouvir())
        ouvinte.ligar()

    def calar(motivo=""):
        ouvinte = estado["ouvinte"]
        if ouvinte is None:
            return
        if estado["chamado"]:
            mostrar_placa(estado["estado_vigia"] if estado["vigia"] is not None else "")
        estado["ouvinte"], estado["ouvinte_antigo"], estado["chamado"] = None, ouvinte, None
        ouvinte.desligar()
        if estado["fala"] is None:
            botao_falar.config(text="Falar")
        rotulo_voz.pack_forget()
        if motivo:
            mostrar(f"🎤 {motivo}\n")

    def ao_ouvir(ouvinte, tipo, texto):
        if ouvinte is not estado["ouvinte"]:
            return  # aviso atrasado de uma escuta já desligada
        if tipo == "estado":
            rotulo_voz.config(text=f"🎤 {texto}")
            if estado["chamado"]:
                mostrar_placa(texto)
        elif tipo == "fim":
            if not estado["chamado"]:
                calar(texto)
            elif texto in (voz.MSG_SILENCIO, voz.MSG_PAUSA, voz.MSG_SEM_TOQUE):
                calar()  # ninguém falou depois da chamada: volta a esperar, sem encher a conversa de avisos
            else:  # falhou de verdade: falharia a cada chamada
                escuta_caiu(texto)
                aparecer()
        elif tipo == "frase" and pode_ouvir():
            if estado["pergunta"] is not None:
                responder_falando(voz.preparar(texto))
            elif estado["chamado"]:
                ao_ouvir_chamada(texto)
            else:
                tratar_frase(voz.preparar(texto))

    # --- chamar pela voz, com a janela fechada ----------------------------------

    def ligar_chamada():

        if estado["vigia"] is not None:
            desligar_chamada()
            return
        antigo = estado["vigia_antigo"]
        if antigo is not None and antigo.vivo():
            mostrar("🎤 Ainda estou desligando a escuta anterior. Clique de novo daqui a pouco.\n")
            return
        vigia = criar_vigia(lambda *aviso: controlador.saida.put(("vigia", *aviso)))
        estado["vigia"], estado["anunciar"] = vigia, True
        botao_chamar.config(text=CHAMAR_LIGADO)
        mostrar("🎤 Preparando a escuta da chamada…\n")
        vigia.permitir(pode_esperar())
        vigia.ligar()

    def desligar_chamada(motivo=""):

        vigia = estado["vigia"]
        if vigia is None:
            return
        estado["vigia"], estado["vigia_antigo"], estado["estado_vigia"] = None, vigia, ""
        estado["envio_falado"] = False
        vigia.desligar()
        if estado["chamado"]:
            calar()
        botao_chamar.config(text=CHAMAR_DESLIGADO)
        placa.withdraw()
        mostrar(f"🎤 {motivo or 'Parei de esperar a sua chamada. O microfone está desligado.'}\n")

    def escuta_caiu(motivo):
        desligar_chamada(motivo)

    def pode_esperar():
        """Só espera a chamada quando nada mais usa o microfone nem precisa do Flavio."""
        antigo = estado["ouvinte_antigo"]
        return not travada() and sem_trabalho() and estado["ouvinte"] is None and not (antigo is not None and antigo.vivo())

    def mostrar_placa(texto):
        if not texto:
            placa.withdraw()
            return
        rotulo_placa.config(text=f"🎤 {texto}")
        aparencia.por_no_canto(placa)

    def ao_vigiar(vigia, tipo, valor):
        if tipo == "chamou":
            try:
                if vigia is estado["vigia"] and pode_esperar():
                    receber_chamada(valor)
                else:
                    valor.fechar()  # chamada que chegou tarde: o microfone não pode ficar aberto
            finally:
                vigia.tratada()
            return
        if vigia is not estado["vigia"]:
            return
        if tipo == "estado":
            estado["estado_vigia"] = valor
            if valor == chamada_voz.ESPERANDO and estado["anunciar"]:  # só com as peças carregadas e o microfone aberto
                estado["anunciar"] = False
                mostrar(f"🎤 Pronto: pode {'fechar' if estado['sempre'] else 'minimizar'} esta janela e me chamar dizendo "
                        f"“{chamada_voz.PALAVRA}”. A placa no canto da tela mostra quando estou ouvindo, e nela mesma você desliga.\n")
            if not estado["chamado"]:  # durante o pedido, a placa é da escuta do pedido
                mostrar_placa(valor)
        elif tipo == "fim":
            escuta_caiu(valor)

    def receber_chamada(microfone):
        estado["chamado"] = CONFERINDO
        try:
            mostrar_placa("Só um instante…")
            comecar_a_ouvir(microfone=microfone, silencio_s=ESPERA_DO_PEDIDO_S, total_s=CHAMADA_TOTAL_S)
        except Exception:
            microfone.fechar()
            estado["ouvinte"], estado["chamado"] = None, None
            botao_falar.config(text="Falar")
            rotulo_voz.pack_forget()
            placa.withdraw()
            raise

    def ao_ouvir_chamada(texto):
        if estado["chamado"] == CONFERINDO:
            pedido = chamada_voz.tirar_chamada(texto)
            if pedido is None:  # não era a chamada: nada é mostrado nem guardado
                calar()
                return
            estado["chamado"] = CHAMADO
            estado["chamada_ate"] = time.monotonic() + TETO_DA_CONVERSA_S
            if estado["sempre"] and controlador.parado_ha_muito():
                esconder_conversa()  # antes de aparecer: quem chamou pode não ser quem conversou
                estado["escondi_em"] = time.monotonic()
            aparecer()
            if not pedido:
                mostrar("🎤 Pode falar.\n")
                dizer("Pode falar.")
                return
            texto = pedido
        else:  # a conversa segue sem repetir a chamada; se ele a repetir, ela não faz parte do pedido
            chamou = chamada_voz.tirar_chamada(texto)
            if chamou is not None:
                estado["chamada_ate"] = time.monotonic() + TETO_DA_CONVERSA_S
            elif time.monotonic() > estado["chamada_ate"]:
                calar()
                mostrar(f"🎤 A conversa passou de {TETO_DA_CONVERSA_S // 60} minutos. Para continuar, diga “{chamada_voz.PALAVRA}” de novo.\n")
                dizer(f"Para continuar, diga {chamada_voz.PALAVRA} de novo.")
                return
            texto = chamou or texto
        # A escuta fica: pausa enquanto trabalho e falo, e volta por ESPERA_DO_PEDIDO_S depois da resposta.
        tratar_frase(voz.preparar(texto))

    def aparecer():
        raiz.deiconify()
        raiz.attributes("-topmost", True)  # o Windows não deixa um programa passar à frente só com `lift`
        depois(500, lambda: raiz.attributes("-topmost", False))

    def parar_de_ouvir():
        estado["envio_falado"] = False  # parou de propósito: a frase que ficou no campo só segue com clique
        motivo = voz.MSG_DESLIGADO + " Para acionar o freio, use o botão Parar tudo."
        if estado["vigia"] is not None:
            calar()
            desligar_chamada(motivo)
        else:
            calar(motivo)

    def tratar_frase(texto):
        if not controlador.texto_valido(texto):
            return
        import main  # já carregado: só há frase com o núcleo pronto
        muda_nome = main.extrair_nome_atribuido(texto)[0]
        exige_clique = muda_nome or main.pedido_comum.acao_de_tela(texto)
        para_onde = voz.destino(texto, controlador.modo_local(), exige_clique)
        if para_onde == voz.PARAR_DE_OUVIR:
            parar_de_ouvir()
            return
        acao = voz.para_a_janela(texto)
        if acao is not None and pedido_a_janela(acao):
            return
        desistir_do_menu()  # a frase é um pedido novo, não o texto que um item do menu esperava
        escrito = campo.get()
        if para_onde == voz.DIRETO and not escrito:
            enviar_falado(texto)
            return
        if time.monotonic() - estado["ultima_tecla"] < atraso_armar_ms / 1000:
            mostrar(f"🎤 Você estava digitando, então não juntei o que ouvi: {texto}\n")
            return
        # Espera o clique. Uma frase nova troca a falada antes; o que foi digitado à mão nunca é apagado.
        so_falado = not escrito or escrito == estado["da_voz"]
        if not so_falado:
            texto = f"{escrito.rstrip()} {texto}"
        campo.delete(0, "end")
        campo.insert(0, texto)
        estado["da_voz"] = texto if so_falado else ""
        estado["ultimo_ditado"] = texto
        estado["ditado"] = True
        estado["envio_ate"] = time.monotonic() + PRAZO_ENVIO_FALADO_S
        # Um Enter ou clique já a caminho era para o texto de antes: não leva a frase ouvida junto.
        estado["liberar_em"] = time.monotonic() + atraso_armar_ms / 1000
        estado["envio_falado"] = so_falado and voz.aceita_enviar_falado(texto, exige_clique)
        if estado["envio_falado"]:
            mostrar("🎤 A frase está no campo de texto. Confira e diga “enviar”, ou clique em Enviar.\n")
            dizer(f"Entendi: {fala.para_falar(texto)} Diga enviar, ou fale de novo.")
        else:
            mostrar("🎤 A frase está no campo de texto. Confira e clique em Enviar.\n")
            dizer("Esse pedido precisa do clique em Enviar, na tela.")

    def cuidar_da_voz():
        # Perguntar mantém a resposta em dia mesmo com o microfone já desligado: a resposta falada ainda pode vir.
        if (estado["fala"] is not None or estado["envio_falado"] or estado["por_voz"]) and travada():
            if estado["fala"] is not None:
                silenciar()  # Win+L no meio de uma resposta: quem está perto não ouve o resto
            estado["envio_falado"] = False  # nem manda, depois de destravar, a frase que esperava o "enviar"
        if estado["ouvinte"] is not None:
            estado["ouvinte"].permitir(pode_ouvir())
        if estado["vigia"] is not None:
            estado["vigia"].permitir(pode_esperar())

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
                avisar("⚠ Não enviei: o texto tem mais de uma linha ou um sinal escondido. Escreva numa linha só.\n")
                return
            campo.delete(0, "end")
            prompt = estado["prompt"]
            if controlador.responder(identificador, texto, "pergunta"):
                mostrar(f"{prompt}{texto}\n")
            ajustar_botao()
            return
        if not texto.strip() or controlador.ocupado:
            return
        if texto == estado.get("ultimo_ditado") and time.monotonic() < estado["liberar_em"]:
            return  # a frase ouvida acabou de entrar no campo: o texto fica lá
        if not controlador.texto_valido(texto):
            avisar("⚠ Não enviei: o texto tem mais de uma linha ou um sinal escondido. Escreva numa linha só.\n")
            return
        item = estado["montando"]
        if item is not None and item.pergunta:
            linha, corrigir = botoes_janela.montar(item, texto)
            if corrigir:  # nada é enviado: o texto fica no campo para acertar
                rotulo.config(text=f"⚠ {corrigir}")
                return
            texto = linha
        # Ditado (mesmo corrigido à mão ou trazido de volta pela seta) não é frase digitada.
        falado = estado["ditado"] or campo.get() in estado["falados"]
        so_olhar = " ".join(texto.split()).casefold() == "tela"
        if so_olhar and str(botao_tela["state"]) == "disabled":
            return  # ainda olhando a tela do pedido anterior: o texto fica no campo
        campo.delete(0, "end")
        desistir_do_menu()  # Enter nunca confirma um aviso do menu: o texto segue como conversa
        if so_olhar:
            lembrar_pedido(texto, falado)
            ver_tela(texto, por_voz=falado)  # a janela precisa sair da frente da captura
            return
        comando = comando_de_tela(texto)
        if comando:
            preparar_comando(texto, comando, falado)
            return
        pedir_ao_quantum(texto, falado=falado)

    def comando_de_tela(texto):
        """O comando que olha ou mexe na tela, se a frase comum o pede; "" para o resto."""
        comando = comando_do_pedido(texto)
        return comando if comando == "tela" or comando.startswith("agir tarefa ") else ""

    def preparar_comando(texto, comando, falado):
        """PROJETO.md: a tela só por comando. A frase vira o comando no campo, e quem manda é o Flavio."""
        mostrar(f"Você: {texto}\n", "voce")
        lembrar_pedido(texto, falado)
        o_que = "olhar a tela" if comando == "tela" else "mexer na tela"
        mostrar(f"QUANTUM: Para {o_que}, confira o comando no campo e aperte Enter.\n")
        campo.insert(0, comando)
        if falado:  # o comando montado de uma frase falada também não é digitado
            estado["falados"].add(comando)
            estado["ditado"] = True
        # Um Enter repetido não confirma sozinho o comando que acabou de aparecer.
        estado["ultimo_ditado"] = comando
        estado["liberar_em"] = time.monotonic() + atraso_armar_ms / 1000

    def parar():
        pendente, ocupado = controlador.pergunta_pendente, controlador.ocupado
        controlador.parar()  # o freio antes de tudo: som ou microfone que demorem não o atrasam
        silenciar()
        estado["por_voz"], estado["envio_falado"] = False, False
        calar(voz.MSG_DESLIGADO)
        desligar_chamada()
        desistir_do_menu()
        if pendente is not None:
            avisar("⚠ Parei. Recusei o pedido que esperava e vou recusar os próximos. O aviso do alto da janela "
                   "diz como voltar.\n")
        elif ocupado:
            avisar(
                "⚠ Parei os pedidos de autorização: se havia um esperando, foi recusado, e os próximos também serão. "
                "O aviso do alto da janela diz como voltar. O que já estava em andamento ainda pode terminar.\n"
            )
        else:
            mostrar("Você: parar\n", "voce")

        ajustar_botao()

    def ver_tela(frase="tela", por_voz=False):
        if (controlador.ocupado or controlador.pergunta_pendente is not None
                or str(botao_tela["state"]) == "disabled"):
            return
        desistir_do_menu()
        botao_tela.config(state="disabled")  # um pedido por vez
        novo_pedido(por_voz=por_voz)
        mostrar(f"Você: {frase}\n", "voce")
        raiz.iconify()

        def voltar():
            # Volta quando o núcleo pergunta (s/n) ou termina; nunca antes da captura.
            if controlador.ocupado and controlador.pergunta_pendente is None:
                depois(200, voltar)
                return
            raiz.deiconify()
            botao_tela.config(state="normal")

        def pedir_tela():
            if controlador.ocupado or controlador.pergunta_pendente is not None:
                voltar()  # outro pedido começou nesse meio-tempo: "tela" não pode virar resposta dele
                return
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
            avisar("⚠ Ainda estou trabalhando. Para sair mesmo assim, feche de novo.\n")
            return
        fechar()

    def tratar(item):
        tipo = item[0]
        try:
            if tipo in ("texto", "publico"):
                mostrar(item[1])
                estado["resposta"].append(item[1])
                if tipo == "publico":
                    estado["publico"].append(item[1])
            elif tipo == "fala":
                ao_falar(*item[1:])
            elif tipo == "voz":
                ao_ouvir(*item[1:])
            elif tipo == "vigia":
                ao_vigiar(*item[1:])
            elif tipo == "fim":
                estado["salvar_nota"] = False
                if item[1] and item[2] and estado["por_voz"]:
                    if not estado["de_longe"]:
                        dizer_resposta(fala.resposta_para_falar(estado["resposta"]) or "Pronto.")
                    elif fala.resposta_para_falar(estado["publico"]):
                        dizer_resposta(fala.resposta_para_falar(estado["publico"]), publico=True)
                    else:
                        mostrar("🔒 Só na tela: você chamou de longe, e esta resposta não foi lida em voz alta.\n", "aviso")
                        dizer("Está na tela. Chamado de longe, isso eu não leio em voz alta.")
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
                avisar(f"⚠ Não consegui mostrar uma parte ({type(erro).__name__}).\n")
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

    for titulo, itens in botoes_janela.MENU:
        botao_menu = ttk.Menubutton(faixa, text=titulo)
        menu = tema.registrar(tk.Menu(botao_menu, tearoff=0), "menu")
        for item in itens:
            menu.add_command(label=item.nome, command=lambda item=item: escolher_item(item))
        botao_menu.config(menu=menu)
        botao_menu.pack(side="left")
        menus.append(botao_menu)
    botao_tema.config(text="Tema claro" if tema.nome == "escuro" else "Tema escuro", command=trocar_tema)
    raiz.after_idle(pintar_barra, raiz)  # depois de minimizar, no modo --sempre: a janela não pisca
    def mostrar_como_entendi():
        texto = escrito_no_campo.get()
        frase = ""
        if texto.strip() and estado["pergunta"] is None and estado["montando"] is None:
            frase = pedido_comum.dica(texto, datetime.datetime.now(), identificar_proposta(texto))
        como_entendi.config(text=frase)
        if frase:
            como_entendi.pack(side="bottom", fill="x", padx=margem, before=sugestoes)
        else:
            como_entendi.pack_forget()

    def campo_mudou(*_):
        if not escrito_no_campo.get():
            estado["ditado"] = False  # campo vazio: o que vier depois é digitado
        ajustar_sugestoes()
        mostrar_como_entendi()

    escrito_no_campo.trace_add("write", campo_mudou)
    campo.bind("<Escape>", desistir_do_menu)
    campo.bind("<Up>", lambda _evento: andar_nos_pedidos(1))
    campo.bind("<Down>", descer_para_sugestoes)
    raiz.bind("<Control-k>", procurar_comando)
    raiz.bind("<Control-plus>", lambda _evento: tema.mudar_letra(1))
    raiz.bind("<Control-equal>", lambda _evento: tema.mudar_letra(1))
    raiz.bind("<Control-minus>", lambda _evento: tema.mudar_letra(-1))
    botao_enviar.config(command=enviar)
    botao_parar.config(command=parar)
    botao_tela.config(command=ver_tela)
    botao_falar.config(command=falar)
    botao_chamar.config(command=ligar_chamada)
    botao_placa.config(command=desligar_chamada)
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
        if visivel:
            raiz.deiconify()  # o atalho roda minimizado, e o Windows passaria isso para a primeira janela
            raiz.lift()
        else:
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
            menus=menus, respostas=respostas, escolher_item=escolher_item,
            rotulo=rotulo, rotulo_guardiao=rotulo_guardiao, rotulo_pedido=rotulo_pedido, botao_pc=botao_pc, faixa_pedido=faixa_pedido, estudar=botao_estudar, ao_olhar=ao_olhar,
            aprovacao=lambda: estado["aprovacao"],
            pergunta=lambda: estado["pergunta"],
            responder_aprovacao=responder_aprovacao, recusar_aprovacao=recusar_aprovacao,
            estado=estado, limpar_tela=limpar_tela, ao_voltar=ao_voltar,
            falar=botao_falar, rotulo_voz=rotulo_voz, chamar=botao_chamar, placa=placa, rotulo_placa=rotulo_placa,
            botao_placa=botao_placa,
            tema=tema, botao_tema=botao_tema, sugestoes=botoes_sugestao, andar_nos_pedidos=andar_nos_pedidos,
            como_entendi=como_entendi,
        ))
    raiz.mainloop()
    if estado["falante"] is not None:
        estado["falante"].aguardar_fim(2)
    if estado["ouvinte_antigo"] is not None:
        estado["ouvinte_antigo"].aguardar_fim(2)
    if estado["vigia_antigo"] is not None:
        estado["vigia_antigo"].aguardar_fim(2)
    while True:  # chamada que chegou com a janela já fechando: solta o microfone que veio junto
        try:
            item = controlador.saida.get_nowait()
        except queue.Empty:
            break
        if item[:1] == ("vigia",) and item[2] == "chamou":
            item[3].fechar()


USO = "Uso: python janela.py [--terminal | --sempre [--visivel]]"


def _janela_de_aviso(texto):
    """Janela simples de aviso (T32): sem núcleo, sem rede; só texto e o botão Fechar."""
    import tkinter as tk
    from tkinter import ttk

    raiz = tk.Tk()
    try:
        raiz.tk.call("rename", "send", "")
    except tk.TclError:
        pass
    raiz.title("QUANTUM: aviso")  # outro título: o ícone procura a janela principal por "QUANTUM"
    tema = aparencia.Tema(raiz)
    tema.registrar(raiz, "fundo")
    ttk.Label(raiz, text=texto, wraplength=tema.px(420), justify="left").pack(padx=tema.px(24), pady=(tema.px(24), tema.px(16)))
    ttk.Button(raiz, text="Fechar", command=raiz.destroy).pack(pady=(0, tema.px(24)))
    try:  # o atalho do Windows pode abrir a primeira janela minimizada: o aviso precisa ser visto
        raiz.deiconify()
        raiz.lift()
    except tk.TclError:
        pass
    raiz.mainloop()


def comando_do_pedido(texto):
    """O que o núcleo faz com uma frase: a proposta, o comando comum ou "dizer"/"orientar"; "" se vai como está."""
    proposta = identificar_proposta(texto)
    if proposta is not None:
        return proposta.comando_completo
    pedido = pedido_comum.entender(texto, datetime.datetime.now())
    if pedido is None:
        return ""
    return pedido[1] if pedido[0] == "comando" else pedido[0]


def iniciar(argumentos):
    """Entrada de `python janela.py [--terminal | --sempre [--visivel]]`. Devolve 0 se abriu, 1 se recusou.

    Ordem do `--sempre` (T32): ramo main (D11) -> uma instância só (D6) -> saída
    na janela (D5) -> janela minimizada. O núcleo (`Nucleo`) só é criado depois de o ramo ser
    conferido. A conferência protege contra esquecer um ramo aberto, não contra um ramo que
    altere este próprio arquivo (limite aceito, `docs/t32_sempre_disponivel.md` §10)."""
    if argumentos not in ([], ["--terminal"], ["--sempre"], ["--sempre", "--visivel"]):
        raise SystemExit(USO)
    sempre = argumentos[:1] == ["--sempre"]
    terminal = argumentos == ["--terminal"]
    if sempre:
        liberado, mensagem = sempre_disponivel.conferir_ramo()
        if not liberado:
            _janela_de_aviso(mensagem)
            return 1
    _, motivo = sempre_disponivel.pegar_trava()
    if motivo == sempre_disponivel.TRAVA_OCUPADA:
        if terminal:
            _canal_do_terminal().escrever(sempre_disponivel.MSG_JA_ABERTO_TERMINAL)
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
            abrir_janela(controlador, sempre=True, visivel="--visivel" in argumentos)
        else:
            controlador = Controlador(perguntas_na_janela=not terminal)
            if motivo is not None:
                controlador.saida.put(("texto", sempre_disponivel.MSG_SEM_TRAVA_AVISO + "\n"))
            abrir_janela(controlador)
    finally:
        sempre_disponivel.liberar_trava()
    return 0


if __name__ == "__main__":
    aparencia.nitidez()  # antes da primeira janela: o Windows deixa de ampliar (e borrar) o desenho
    iniciar(sys.argv[1:])
