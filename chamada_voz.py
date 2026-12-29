"""Chamar o QUANTUM pela voz com a janela fechada: espera ouvir "Quantum" e avisa a janela.

Regras:

- Só um clique em "Chamar pela voz" liga, e ela começa desligada a cada abertura (rodada 009). A placa "Ouvindo" fica à vista enquanto o microfone está aberto.
- Enquanto espera, só um detector pequeno trabalha. Ele não entende o que é dito: responde apenas se o som parece
  "Quantum". O som fica na memória por poucos segundos, não é gravado e não sai deste computador.
- O detector erra. Por isso a frase inteira passa depois pelo reconhecedor da `voz.py`, e só vira pedido se começar
  mesmo pela chamada (`tirar_chamada`).
- A palavra não prova quem falou e não autoriza nada: ela abre a escuta de uma conversa curta, com as mesmas regras do botão Falar.
- Este arquivo não usa a rede e não grava nada. Os 2 modelos de som são opcionais (`ferramentas/instalar-voz.ps1`).
"""

import base64
import collections
import hashlib
import json
import os
import re
import threading
import time

import voz
from comandos import sem_acentos

PALAVRA = "Quantum"
PASSO = 1280  # 80 ms de som por conta
QUADROS = 76  # quadros de som que viram um resumo
RESUMOS = 16  # resumos que o detector olha de cada vez (uns 2 segundos)
GUARDAR_BLOCOS = 25  # 2,5 s: o começo da frase, para o reconhecedor conferir a chamada
TENTAR_DE_NOVO_S = 15  # microfone tirado da tomada, computador que voltou da suspensão
CLASSIFICADOR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chamada_voz.json")

# Nome do arquivo -> SHA-256. O instalador usa a mesma lista (um teste confere).
ARQUIVOS = {
    "chamada_som.onnx": "ba2b0e0f8b7b875369a2c89cb13360ff53bac436f2895cced9f479fa65eb176f",
    "chamada_resumo.onnx": "70d164290c1d095d1d4ee149bc5e00543250a7316b59f31d056cff7bd3075c1f",
}

ESPERANDO = f"Ouvindo só a chamada. Diga “{PALAVRA}”."
SEM_MICROFONE = "Sem microfone agora. Tento de novo sozinho."
MUDO = "O microfone está mudo ou bloqueado pelo Windows."

# O reconhecedor escreve "Quantum" de muitos jeitos: "quanto", "quanto um", "quantung", "quandom". Por isso basta algo parecido
# bem no começo da frase. O que é outra palavra ("quantos", "quando", "quântica", "enquanto") não vale, nem uma
# pergunta com "quanto". Um "ei" ou "oi" antes pode vir.
_CHAMADA = re.compile(
    r"^\W*(?:(?:e|ei|ey|hei|hey|oi|ola|ee|que)\W+)?"
    r"(?!quant(?:os|as|ias?|idades?|ic\w*)\b|quando\b(?!\W+um\b))"
    r"(?P<nome>\w{0,2}?(?:qu?|gu|cu|kw)an(?:t|d)\w{0,5}|antum)\b"
    r"(?:\W+(?:um\w?|on|tum)\b)?[\s,.!?;:]*")
_PERGUNTA_COM_QUANTO = re.compile(
    r"(?:e|sao|foi|era|da|deu|custa\w*|custou|vale\w*|tempo|falta\w*|mais|menos|maior|menor|gasta\w*|pesa\w*|mede\w*|"
    r"dura\w*|ganha\w*|paga\w*|pago|devo|tenho|tem|preciso|a|ao|as|aos|antes|gente|dinheiro|espaco|voce|voces|eu)\b")


def tirar_chamada(texto):
    """O pedido que veio depois de "Quantum" ("" se foi só a chamada), ou None se a frase não começa por ela."""
    texto = " ".join(str(texto or "").split())
    simples = sem_acentos(texto)
    achado = _CHAMADA.match(simples)
    if achado is None or len(simples) != len(texto) or achado["nome"].startswith("enq"):
        return None
    if achado["nome"] in ("quanto", "quanta") and _PERGUNTA_COM_QUANTO.match(simples[achado.end("nome"):].lstrip(" ,")):
        return None
    resto = texto[achado.end():]
    return resto[:1].upper() + resto[1:]


class Detector:
    """Diz se o som que acabou de chegar parece "Quantum"."""

    def __init__(self, pasta=None):
        pasta = pasta or voz.pasta_dos_modelos()
        voz.conferir_arquivos(pasta, ARQUIVOS)
        # Sem o reconhecedor de fala a chamada seria ouvida e o pedido não: não anunciar "Pronto" à toa.
        if not all(os.path.isfile(os.path.join(pasta, nome)) for nome in voz.ARQUIVOS):
            raise voz.ErroVoz(voz.MSG_FALTA)
        try:
            import numpy
            import onnxruntime
        except (ImportError, OSError):
            raise voz.ErroVoz(voz.MSG_FALTA) from None
        self._np = numpy
        opcoes = onnxruntime.SessionOptions()
        opcoes.intra_op_num_threads = opcoes.inter_op_num_threads = 1
        try:
            self._som, self._resumo = (
                onnxruntime.InferenceSession(os.path.join(pasta, nome), opcoes, providers=["CPUExecutionProvider"])
                for nome in ARQUIVOS)
            self._ler_classificador()
        except Exception as erro:  # noqa: BLE001  (o onnxruntime tem tipos de erro próprios)
            raise voz.ErroVoz(f"O detector da chamada não abriu ({type(erro).__name__}).") from None
        self.esquecer()

    def _ler_classificador(self):
        with open(CLASSIFICADOR, "rb") as arquivo:
            dados = json.load(arquivo)

        def numeros(item):
            crus = self._np.frombuffer(base64.b64decode(item["base64"]), dtype="<f2")
            return crus.astype(self._np.float32).reshape(item["forma"])
        self._media, self._escala = numeros(dados["media"]), numeros(dados["escala"])
        self._camadas = [(numeros(c["pesos"]), numeros(c["soma"])) for c in dados["camadas"]]
        self.limiar = float(dados["limiar"])

    def esquecer(self):
        np = self._np
        self._sobra = np.zeros(0, np.float32)
        self._antes = np.zeros(480, np.float32)  # o cálculo do som precisa de um pouco do passo anterior
        self._quadros = np.ones((QUADROS, 32), np.float32)
        self._resumos = collections.deque(maxlen=RESUMOS)
        self._nota_anterior = 0.0

    def nota(self, resumos):
        """De 0 a 1: quanto os últimos resumos parecem a chamada."""
        np = self._np
        x = (np.asarray(resumos, np.float32).reshape(-1) - self._media) / self._escala
        for numero, (pesos, soma) in enumerate(self._camadas):
            x = x @ pesos + soma
            if numero < len(self._camadas) - 1:
                x = np.maximum(x, 0)
        return float(1 / (1 + np.exp(-np.clip(x[0], -30, 30))))

    def receber(self, bloco):
        """Recebe som (16 bits, mono, 16 kHz). True se a chamada acabou de ser ouvida."""
        np = self._np
        self._sobra = np.concatenate([self._sobra, np.frombuffer(bloco, "<i2").astype(np.float32)])
        ouviu = False
        while len(self._sobra) >= PASSO:
            passo, self._sobra = self._sobra[:PASSO], self._sobra[PASSO:]
            som = np.concatenate([self._antes, passo])
            self._antes = som[-480:]
            novos = self._som.run(None, {"input": som[None]})[0].reshape(-1, 32) / 10 + 2
            self._quadros = np.concatenate([self._quadros, novos])[-QUADROS:]
            resumo = self._resumo.run(None, {"input_1": self._quadros[None, :, :, None].astype(np.float32)})[0]
            self._resumos.append(resumo.reshape(-1))
            if len(self._resumos) < RESUMOS:
                continue
            nota = self.nota(self._resumos)
            if min(nota, self._nota_anterior) >= self.limiar:  # duas notas altas seguidas: um pico só costuma ser engano
                ouviu = True
                self._resumos.clear()  # a mesma chamada não vale duas vezes
                nota = 0.0
            self._nota_anterior = nota
        return ouviu


class MicrofoneEmCurso:
    """O microfone que já estava aberto, com o som dos últimos segundos na frente: nada da frase se perde."""

    def __init__(self, blocos, microfone):
        self._blocos, self._microfone = collections.deque(blocos), microfone
        self._trava, self._fechado = threading.Lock(), False

    def ler(self, prazo):
        if self._fechado:
            return None
        return self._blocos.popleft() if self._blocos else self._microfone.ler(prazo)

    def fechar(self):
        """Pode ser chamado mais de uma vez, de fios diferentes: só a primeira vale."""
        with self._trava:
            if self._fechado:
                return
            self._fechado = True
        self._microfone.fechar()


class Vigia:
    """Espera a chamada num fio à parte. `avisar(vigia, tipo, valor)` usa os tipos "estado" (texto), "chamou" (o microfone
    já aberto, que passa a ser de quem recebe) e "fim" (motivo)."""

    def __init__(self, avisar, criar_detector=Detector, criar_microfone=voz.Microfone, relogio=time.monotonic):
        self._avisar = avisar
        self._criar_detector = criar_detector
        self._criar_microfone = criar_microfone
        self._relogio = relogio
        self._pode = threading.Event()
        self._parar = threading.Event()
        self._entregue = threading.Event()  # uma chamada espera a janela tratar
        self._estado = None
        self._fio = threading.Thread(target=self._rodar, name="chamada-de-voz", daemon=True)

    def ligar(self):
        self._fio.start()

    def desligar(self):
        """Solta o microfone. Nenhuma chamada é entregue depois disto."""
        self._parar.set()

    def aguardar_fim(self, prazo=None):
        self._fio.join(prazo)

    def vivo(self):
        return self._fio.is_alive()

    def permitir(self, pode):
        """A janela diz, o tempo todo, se é hora de esperar a chamada."""
        if pode:
            self._pode.set()
        else:
            self._pode.clear()

    def tratada(self):
        """A janela já cuidou da última chamada: pode esperar outra."""
        self._entregue.clear()

    def _mostrar(self, estado):
        if estado != self._estado:
            self._estado = estado
            self._avisar(self, "estado", estado)

    def _rodar(self):
        motivo = ""
        try:
            detector = self._criar_detector()
            while not self._parar.is_set():
                if not self._pode.is_set() or self._entregue.is_set():
                    self._mostrar("")  # microfone fechado: a placa some
                    self._parar.wait(0.1)
                    continue
                try:
                    self._esperar(detector)
                except voz.ErroVoz as erro:
                    if str(erro) != voz.MSG_SEM_MICROFONE:
                        raise
                    self._mostrar(SEM_MICROFONE)
                    ate = self._relogio() + TENTAR_DE_NOVO_S
                    while self._pode.is_set() and self._relogio() < ate and not self._parar.wait(0.1):
                        pass
        except voz.ErroVoz as erro:
            motivo = str(erro)
        except Exception as erro:  # noqa: BLE001
            motivo = f"A chamada por voz parou por um erro ({type(erro).__name__})."
        self._avisar(self, "fim", motivo)

    def _esperar(self, detector):
        """Um microfone aberto, até a chamada, a pausa ou o desligar."""
        detector.esquecer()
        ultimos = collections.deque(maxlen=GUARDAR_BLOCOS)
        microfone = self._criar_microfone()
        try:
            aberto_em = ultimo_som = self._relogio()
            so_zeros = True
            self._mostrar(ESPERANDO)
            while self._pode.is_set() and not self._parar.is_set():
                bloco = microfone.ler(0.2)
                agora = self._relogio()
                if bloco is None:
                    if agora - ultimo_som > voz.SEM_SINAL_S:
                        raise voz.ErroVoz(voz.MSG_SEM_MICROFONE)
                    continue
                ultimo_som = agora
                so_zeros = so_zeros and not any(bloco)
                self._mostrar(MUDO if so_zeros and agora - aberto_em > voz.MUDO_S else ESPERANDO)
                ultimos.append(bloco)
                if detector.receber(bloco) and self._pode.is_set() and not self._parar.is_set():
                    self._pode.clear()  # uma chamada por vez: a janela libera de novo quando o pedido acabar
                    self._entregue.set()
                    entregue, microfone = microfone, None
                    self._avisar(self, "chamou", MicrofoneEmCurso(ultimos, entregue))
                    return
        finally:
            if microfone is not None:
                microfone.fechar()
