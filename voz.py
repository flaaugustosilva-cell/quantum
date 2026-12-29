"""Comando de voz no PC: ouve uma frase, transforma em texto e entrega à janela.

O botão Falar da `janela.py` liga e desliga. Regras:

- A fala vira texto NESTE computador (sherpa-onnx). O som não é gravado e não sai daqui: fica só na
  memória, até a frase virar texto.
- O microfone só abre depois de um clique em Falar (ou da chamada pela voz, `chamada_voz.py`) e só enquanto a janela pode ouvir. Com o QUANTUM trabalhando,
  uma pergunta esperando ou a janela minimizada, ele fecha.
- A voz pede, nunca autoriza: nada falado chega ao portão. Das perguntas da conversa, a fala só responde às de conteúdo
  ("o que você quer saber sobre o texto?") e diz não; o sim que faz alguma coisa é do botão (`botoes_janela.resposta_falada`).
- No modo local a frase vai direto. Se ela puder sair do computador, para no campo de texto e espera "enviar", falado ou
  clicado. Se mudar uma configuração, só o clique.
- As bibliotecas e os modelos são opcionais (`ferramentas/instalar-voz.ps1`). Este arquivo não usa a rede
  e não grava nada.
"""

import array
import difflib
import hashlib
import os
import queue
import re
import threading
import time

from comandos import COMANDOS, sem_acentos

TAXA = 16000
SILENCIO_S = 2 * 60  # sem fala, ou em pausa, por 2 minutos: desliga
SEM_TOQUE_S = 15 * 60  # uma TV ligada não pode manter o microfone aberto para sempre
SEM_SINAL_S = 5  # o microfone parou de mandar som
MUDO_S = 6  # só zeros: o Windows bloqueou o microfone ou ele está mudo
MAX_FALA_S = 20

# Nome do arquivo -> SHA-256. O instalador usa a mesma lista (um teste confere).
ARQUIVOS = {
    "encoder.int8.onnx": "6765b0fbe07f9912b8cc6d330c6cf6a7f98473b08df4d6054c43295da9b48d69",
    "decoder.int8.onnx": "cbb4384f315043caec22a44e76739cd727a24ff61e0045f9cacf42e4f5e937f6",
    "joiner.int8.onnx": "443a0a9422bf0f679d74d5b22f1f6bd7f3ffef22b9fb621eadf27a6b6c45b812",
    "simbolos.txt": "c79cd022b6b04e090901e1acce380ad9476bb6a3694112199b835256bb079b9b",
    "silero_vad.onnx": "9e2449e1087496d8d4caba907f23e0bd3f78d91fa552479bb9c23ac09cbb1fd6",
}

MSG_FALTA = (
    "Falta instalar alguma parte do comando de voz neste computador. Para instalar, rode "
    "ferramentas\\instalar-voz.ps1: ele mostra o que baixar (até uns 240 MB, uma vez só, sem custo)."
)
MSG_ALTERADO = (
    "Um arquivo do comando de voz está diferente do original, então não liguei o microfone. "
    "Rode ferramentas\\instalar-voz.ps1 de novo."
)
MSG_SEM_MICROFONE = (
    "Não consegui abrir o microfone. Confira em Configurações > Sistema > Som se ele aparece como entrada. "
    "Se você acabou de ligar o microfone, feche e abra o QUANTUM."
)
MSG_MUDO = (
    "O microfone está ligado, mas só chega silêncio total. Confira se ele não está mudo e se o Windows permite o uso: "
    "Configurações > Privacidade e segurança > Microfone > Permitir que aplicativos da área de trabalho acessem."
)
MSG_SILENCIO = "Parei de ouvir, porque ficou 2 minutos em silêncio. Clique em Falar para continuar."
MSG_PAUSA = "Parei de ouvir, porque fiquei 2 minutos em pausa. Clique em Falar para continuar."
MSG_SEM_TOQUE = (
    "Parei de ouvir, porque já são 15 minutos sem um clique ou uma tecla nesta janela. Clique em Falar para continuar."
)
MSG_DESLIGADO = "Parei de ouvir. O microfone está desligado."

DIRETO = "direto"
CAMPO = "campo"
PARAR_DE_OUVIR = "parar de ouvir"
# O que se diz à janela, não ao núcleo.
ENVIAR, APAGAR, CONTINUAR, REPETIR = "enviar", "apagar", "continuar", "repetir"
SO_NA_TELA, EM_VOZ_ALTA, ENCERRAR = "so na tela", "em voz alta", "encerrar"
_FRASES_DA_JANELA = {
    ENVIAR: ("enviar", "pode enviar"),  # poucas de propósito: a frase sai do computador
    APAGAR: ("apagar", "apague", "apaga", "cancelar", "cancele", "cancela", "deixa pra la", "deixa para la"),
    CONTINUAR: ("continue", "continua", "continuar", "pode continuar", "continue lendo", "leia o resto", "ler o resto"),
    REPETIR: ("repita", "repete", "repetir", "leia de novo", "leia a resposta", "ler a resposta", "fale de novo", "leia"),
    SO_NA_TELA: ("responda so na tela", "responde so na tela", "nao fale", "nao precisa falar", "silencio", "fique em silencio"),
    EM_VOZ_ALTA: ("responda em voz alta", "responde em voz alta", "volte a falar", "pode voltar a falar"),
    ENCERRAR: ("obrigado", "obrigada", "so isso", "e so isso", "era so isso", "tchau", "ate logo", "muito obrigado", "muito obrigada"),
}
_DA_JANELA = {frase: acao for acao, frases in _FRASES_DA_JANELA.items() for frase in frases}

_FRASES_PARAR = frozenset({
    "parar", "para", "pare", "parar de ouvir", "pare de ouvir", "para de ouvir",
    "parar de escutar", "pare de escutar", "desligar microfone", "desligar o microfone", "desligue o microfone",
})
# Mudam para onde o texto vai ou uma configuração, apagam, gravam um registro ou fecham o programa: esperam o clique.
_ESPERAM_CLIQUE = re.compile(
    r"(?:usar|verificar|agir|tela|desfazer|corrigir rota|limpar fontes)\b.*|teia\W+(?!\W*pedidos$).*|(?:planejar|pensar)\W+(?:des)?ligad.*|sair"
)
# Pedido sobre o Flavio. Num chamado de longe, decide se o modelo leva a memória (aí a resposta fica só na tela).
# Quem decide o que é FALADO é a origem que o núcleo declara (`canal.escrever_publico`), nunca esta lista (A12.1).
_PUBLICOS = frozenset({"ajuda", "versao", "status", "sistema", "provedores", "audio", "gravidade", "pesquisar", "wikipedia",
                       "artigos", "cve", "ler", "dizer", "orientar"})
_PESSOAL = re.compile(r"\W*(?:fatos?|biblioteca|teia|buscar experiencia|registrar experiencia|casos semelhantes|auditoria|conferir|"
                      r"memoria|fontes|sintetizar|tela|agir|fila|seguranca|checar|melhorar)\b")
_SOBRE_ELE = re.compile(r"\b(?:eu|mim|comigo|meus?|minhas?|noss[oa]s?|me\s+chamo|fatos|memoria|lembr\w+|anotei|salvei|guardei|"
                        r"moro|nasci|tenho|sou|estou|guard(?:ou|ad[oa]s?)|anotou|salvou|memorizou|contei|falei|conversamos|falamos)\b")
# Defesa local mesmo sem o núcleo: verbos de interação com a tela pedem clique (no começo da frase; o resto é com
# `pedido_comum.acao_de_tela`, para "como se escreve exceção?" não virar pedido de tela).
_VERBO_TELA = re.compile(r"(?:(?:por favor|quantum|pode|poderia|consegue|voce|agora|entao|depois|ai|e|ei|oi)\b[\s,]*)*"
                         r"(?:abr[aei]r?|cliqu[ae]r?|clicar|apert[ae]r?|digit[aeio]r?|escrev[aeio]r?)\b")
_COMO_SOA = {"estatus": "status"}
# Os que valem sem complemento: "audio [explicar]" entra como "audio".
_COMANDOS_FIXOS = tuple(nome.split(" [")[0] for nome, _ in COMANDOS if "<" not in nome.split(" [")[0])


# O PortAudio não aceita abrir e fechar aparelhos de som em dois fios ao mesmo tempo (microfone e resposta falada).
APARELHO_DE_SOM = threading.RLock()


class ErroVoz(Exception):
    """Motivo, em português, para o comando de voz não ligar."""


def pasta_dos_modelos():
    base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    return os.path.join(base, "QUANTUM", "voz")


# ------------------------------------------------------------
# Do que foi ouvido para o que o QUANTUM recebe
# ------------------------------------------------------------

def preparar(texto):
    """Arruma o que o reconhecedor escreveu: uma linha só, e os comandos escritos como o QUANTUM espera."""
    texto = " ".join("".join(c if c.isprintable() else " " for c in str(texto or "")).split())
    simples = sem_acentos(texto).strip(" .,!;:")
    simples = _COMO_SOA.get(simples, simples)
    if texto.endswith("?") or not simples:
        return texto
    if simples in _COMANDOS_FIXOS:
        return simples
    if " " in simples:
        # "Verifica ligado" -> "verificar ligado". Só frases de duas palavras ou mais e quase iguais.
        perto = difflib.get_close_matches(simples, _COMANDOS_FIXOS, n=1, cutoff=0.92)
        if perto:
            return perto[0]
    return texto.rstrip(" .")


def destino(texto, modo_local, muda_nome=False):
    """Para onde vai uma frase já preparada: DIRETO ao núcleo, CAMPO (espera o clique) ou PARAR_DE_OUVIR."""
    simples = sem_acentos(texto).strip(" .,!;:?")
    if simples in _FRASES_PARAR:
        return PARAR_DE_OUVIR
    if modo_local is not True:
        return CAMPO
    if _ESPERAM_CLIQUE.fullmatch(simples) or _VERBO_TELA.match(simples):
        return CAMPO
    if muda_nome:
        return CAMPO  # um nome ouvido errado ficaria guardado
    return DIRETO


def para_a_janela(texto):
    """O que a frase pede à própria janela (ENVIAR, REPETIR…), ou None. Só a frase inteira vale."""
    return _DA_JANELA.get(sem_acentos(" ".join(str(texto).split())).strip(" .,!;:?"))


def pessoal(texto, comando=""):
    """O pedido traz dados do Flavio (fatos, biblioteca, a tela, o que ele disse antes)? `comando`: o que ele vira, se virar."""
    if comando:
        return comando.split(" ", 1)[0] not in _PUBLICOS
    simples = sem_acentos(texto).casefold()
    return bool(_PESSOAL.match(simples) or _SOBRE_ELE.search(simples))


def aceita_enviar_falado(texto, muda_nome=False):
    """A frase que esperou no campo pode seguir com um "enviar" falado? Só conversa e consulta: o que muda configuração,
    guarda um nome ou fecha o programa continua no clique."""
    return destino(texto, True, muda_nome) == DIRETO


# ------------------------------------------------------------
# Microfone e reconhecedor de verdade
# ------------------------------------------------------------

def conferir_arquivos(pasta, arquivos=None):
    for nome, esperado in (ARQUIVOS if arquivos is None else arquivos).items():
        try:
            with open(os.path.join(pasta, nome), "rb") as arquivo:
                achado = hashlib.file_digest(arquivo, "sha256").hexdigest()
        except OSError:
            raise ErroVoz(MSG_FALTA) from None
        if achado != esperado:
            raise ErroVoz(MSG_ALTERADO)


class Reconhecedor:
    """Separa as frases do som e transforma cada uma em texto, tudo na memória."""

    def __init__(self, pasta=None):
        pasta = pasta or pasta_dos_modelos()
        conferir_arquivos(pasta)
        try:
            import sherpa_onnx
        except (ImportError, OSError):
            raise ErroVoz(MSG_FALTA) from None
        caminho = {nome: os.path.join(pasta, nome) for nome in ARQUIVOS}
        try:
            self._modelo = sherpa_onnx.OfflineRecognizer.from_transducer(
                caminho["encoder.int8.onnx"], caminho["decoder.int8.onnx"], caminho["joiner.int8.onnx"],
                caminho["simbolos.txt"], num_threads=2, model_type="nemo_transducer",
            )
            config = sherpa_onnx.VadModelConfig()
            config.silero_vad.model = caminho["silero_vad.onnx"]
            config.silero_vad.threshold = 0.5
            config.silero_vad.min_silence_duration = 1.0
            config.silero_vad.min_speech_duration = 0.25
            config.silero_vad.max_speech_duration = MAX_FALA_S
            config.sample_rate = TAXA
            self._vad = sherpa_onnx.VoiceActivityDetector(config, buffer_size_in_seconds=MAX_FALA_S + 10)
        except (RuntimeError, ValueError) as erro:
            raise ErroVoz(f"O reconhecedor de voz não abriu ({type(erro).__name__}).") from None

    def receber(self, bloco):
        """Recebe som (16 bits, mono, 16 kHz). Devolve (tem alguém falando, [frases terminadas])."""
        amostras = array.array("h", bloco)
        self._vad.accept_waveform([a / 32768 for a in amostras])
        frases = []
        while not self._vad.empty():
            som = self._vad.front.samples
            fluxo = self._modelo.create_stream()
            fluxo.accept_waveform(TAXA, som)
            self._modelo.decode_stream(fluxo)
            self._vad.pop()
            frases.append(fluxo.result.text.strip())
        return self._vad.is_speech_detected(), [f for f in frases if f]

    def esquecer(self):
        """Joga fora o som que ainda não virou frase."""
        self._vad.reset()
        while not self._vad.empty():
            self._vad.pop()


class Microfone:
    """O microfone padrão do Windows. Abre ao criar e solta em `fechar`."""

    def __init__(self):
        try:
            import sounddevice
        except (ImportError, OSError):
            raise ErroVoz(MSG_FALTA) from None
        self._fila = queue.Queue(maxsize=300)
        try:
            with APARELHO_DE_SOM:
                self._entrada = sounddevice.RawInputStream(
                    samplerate=TAXA, channels=1, dtype="int16", blocksize=TAXA // 10, callback=self._chegou,
                )
                self._entrada.start()
        except (sounddevice.PortAudioError, ValueError):
            if getattr(self, "_entrada", None) is not None:
                self._entrada.close()
            raise ErroVoz(MSG_SEM_MICROFONE) from None

    def _chegou(self, dados, _quadros, _hora, _estado):
        try:
            self._fila.put_nowait(bytes(dados))
        except queue.Full:
            pass  # o computador não está dando conta: perde um pedaço, não trava o som

    def ler(self, prazo):
        """Um pedaço de som, ou None se nada chegou no prazo."""
        try:
            return self._fila.get(timeout=prazo)
        except queue.Empty:
            return None

    def fechar(self):
        with APARELHO_DE_SOM:
            self._entrada.close()


# ------------------------------------------------------------
# A escuta, num fio à parte
# ------------------------------------------------------------

class Ouvinte:
    """Ouve frase por frase até ser desligado. `avisar(ouvinte, tipo, texto)` é chamado do fio da escuta, com os tipos
    "estado", "frase" e "fim"."""

    def __init__(self, avisar, criar_reconhecedor=Reconhecedor, criar_microfone=Microfone, relogio=time.monotonic,
                 microfone=None, silencio_s=SILENCIO_S, total_s=None):
        """`microfone`: um que já está aberto (a chamada pela voz); passa a ser desta escuta, que o fecha. `total_s`: prazo
        da escuta inteira, que nem fala nem ruído esticam."""
        self._avisar = avisar
        self._microfone = microfone
        self._silencio_s = silencio_s
        self._total_s = total_s
        self._criar_reconhecedor = criar_reconhecedor
        self._criar_microfone = criar_microfone
        self._relogio = relogio
        self._pode = threading.Event()
        self._parar = threading.Event()
        self._toque = relogio()
        self._estado = None
        self._fio = threading.Thread(target=self._rodar, name="comando-de-voz", daemon=True)

    def ligar(self):
        self._fio.start()

    def desligar(self):
        """Solta o microfone. Nenhuma frase é entregue depois disto."""
        self._parar.set()
        if self._microfone is not None:
            self._microfone.fechar()  # já, sem esperar o reconhecedor carregar

    def aguardar_fim(self, prazo=None):
        self._fio.join(prazo)

    def vivo(self):
        """O fio ainda está soltando o microfone e o modelo?"""
        return self._fio.is_alive()

    def permitir(self, pode):
        """A janela diz, o tempo todo, se a fala de agora é para o QUANTUM."""
        if pode:
            self._pode.set()
        else:
            self._pode.clear()

    def tocou(self):
        self._toque = self._relogio()

    def _mostrar(self, estado):
        if estado != self._estado:
            self._estado = estado
            self._avisar(self, "estado", estado)

    def _rodar(self):
        motivo = MSG_DESLIGADO
        try:
            motivo = self._ouvir() or MSG_DESLIGADO
        except ErroVoz as erro:
            motivo = str(erro)
        except Exception as erro:  # noqa: BLE001
            motivo = f"O comando de voz parou por um erro ({type(erro).__name__})."
        self._avisar(self, "fim", motivo)

    def _ouvir(self):
        """Devolve o motivo de ter parado, ou None se foi desligado."""
        self._mostrar("Preparando a voz…")
        microfone = self._microfone
        inicio_pausa = None
        try:
            reconhecedor = self._criar_reconhecedor()
            ultima_fala = aberto_em = ultimo_som = self._relogio()
            comecou_em, so_zeros = ultima_fala, True
            while not self._parar.is_set():
                agora = self._relogio()
                if self._total_s is not None and agora - comecou_em > self._total_s:
                    return MSG_SILENCIO
                if not self._pode.is_set():
                    if microfone is not None:
                        aberto, microfone = microfone, None
                        aberto.fechar()
                        reconhecedor.esquecer()
                    if inicio_pausa is None:
                        inicio_pausa = agora
                    if agora - inicio_pausa > SILENCIO_S:
                        return MSG_PAUSA
                    self._mostrar("Voz em pausa")
                    self._parar.wait(0.1)
                    continue
                if inicio_pausa is not None:
                    inicio_pausa = None
                    ultima_fala = comecou_em = agora  # a vez de falar recomeça a cada resposta
                if agora - self._toque > SEM_TOQUE_S:
                    return MSG_SEM_TOQUE
                if agora - ultima_fala > self._silencio_s:
                    return MSG_SILENCIO
                if microfone is None:
                    microfone = self._criar_microfone()
                    aberto_em = ultimo_som = self._relogio()
                    so_zeros = True
                bloco = microfone.ler(0.2)
                agora = self._relogio()
                if bloco is None:
                    if agora - ultimo_som > SEM_SINAL_S:
                        return MSG_SEM_MICROFONE
                    continue
                ultimo_som = agora
                so_zeros = so_zeros and not any(bloco)
                if so_zeros and agora - aberto_em > MUDO_S:
                    return MSG_MUDO
                falando, frases = reconhecedor.receber(bloco)
                if falando or frases:
                    ultima_fala = agora
                self._mostrar("Ouvindo você…" if falando else "Ouvindo. Pode falar.")
                for frase in frases:
                    # Falou enquanto o QUANTUM começava a trabalhar ou uma pergunta abria: não era para ele.
                    if self._pode.is_set() and not self._parar.is_set():
                        self._pode.clear()  # uma frase por vez: a janela libera de novo quando puder
                        self._avisar(self, "frase", frase)
            return None
        finally:
            if microfone is not None:
                microfone.fechar()
