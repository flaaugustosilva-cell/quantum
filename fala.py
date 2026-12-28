"""O QUANTUM responde em voz alta neste PC.

- A voz é feita aqui (sherpa-onnx com o modelo Supertonic 2, sem internet). Nada é gravado e nada sai do computador.
- `para_falar` arruma o texto da tela para o ouvido: tira símbolos e linhas técnicas e escreve os números por extenso.
- Só fala o que já está na tela. Resposta comprida é cortada, e `continue` fala o pedaço seguinte.
- Falar não pede nem autoriza nada. O modelo é opcional (`ferramentas/instalar-voz.ps1`).
"""

import array
import os
import re
import threading

import voz

# Nome do arquivo -> SHA-256. O instalador usa a mesma lista (um teste confere).
ARQUIVOS = {
    "fala_duracao.onnx": "6d556b3691165c364be91dc0bd894656b5949f5acd2750d8ec2f954010845011",
    "fala_texto.onnx": "dd5f535ed629f7df86071043e15f541ce1b2ab7f1bdbce4c7892b307bca79fa3",
    "fala_vetor.onnx": "9cce89801068dc998719fbc91777f99f3f4d16ee36592281f8703f32e305daa2",
    "fala_som.onnx": "db99c36fb871fbfb128b903662995f2e22213e875f2434f319f8d10ee0f10e90",
    "fala.json": "ee531d9af9b80438a2ed703e22155ee6c83b12595ab22fd3bb6de94c7502fe96",
    "fala_letras.bin": "06557ec23778a2c67130a99e28f5f550b9598fc1f04049cbb35d864549913154",
    "fala_vozes.bin": "12e0919ffc641ff20858026a4c655fbd9e5c414800bb1b756c9d4011e2536325",
}
VOZ = 0  # de 0 a 9
PASSOS = 8  # mais passos: voz mais limpa e um pouco mais lenta
VELOCIDADE = 1.05
MAX_FALA = 600  # letras por vez, uns 40 segundos
PEDACO_S = 0.1  # de quanto em quanto tempo o som confere se mandaram parar
MSG_FALTA = ("Para eu responder em voz alta, falta instalar a voz. O passo está em docs/voz_pc.md.")
MAIS = "O resto está na tela. Diga “continue” para eu ler mais."

# ------------------------------------------------------------
# Do texto da tela para o que se fala
# ------------------------------------------------------------

_UNIDADES = ("zero um dois três quatro cinco seis sete oito nove dez onze doze treze quatorze quinze dezesseis dezessete "
             "dezoito dezenove").split()
_DEZENAS = "vinte trinta quarenta cinquenta sessenta setenta oitenta noventa".split()
_CENTENAS = ("cento duzentos trezentos quatrocentos quinhentos seiscentos setecentos oitocentos novecentos").split()
_MESES = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()
_ORDINAIS = " primeiro segundo terceiro quarto quinto sexto sétimo oitavo nono".split(" ")
_ORDINAIS_10 = (" décimo vigésimo trigésimo quadragésimo quinquagésimo sexagésimo septuagésimo octogésimo "
                "nonagésimo").rstrip().split(" ")
_FEMININO = {"um": "uma", "dois": "duas"}
_MEDIDAS = {
    "gb": "gigabytes", "mb": "megabytes", "kb": "quilobytes", "tb": "terabytes", "km": "quilômetros", "kg": "quilos",
    "cm": "centímetros", "mm": "milímetros", "ml": "mililitros", "ms": "milissegundos", "km/h": "quilômetros por hora",
    "m": "metros", "s": "segundos", "min": "minutos", "ghz": "gigahertz", "mhz": "mega-hertz", "°c": "graus", "ºc": "graus",
    "%": "por cento",
}
_NO_SINGULAR = {
    "megabytes": "megabyte", "gigabytes": "gigabyte", "quilobytes": "quilobyte", "terabytes": "terabyte", "metros": "metro",
    "quilômetros": "quilômetro", "quilos": "quilo", "centímetros": "centímetro", "milímetros": "milímetro",
    "mililitros": "mililitro", "milissegundos": "milissegundo", "segundos": "segundo", "minutos": "minuto", "graus": "grau",
    "quilômetros por hora": "quilômetro por hora",
}


def por_extenso(numero):
    """Um inteiro de 0 a 999.999.999 em palavras; acima disso, algarismo por algarismo."""
    n = int(numero)
    if n > 999_999_999:
        return " ".join(_UNIDADES[int(d)] for d in str(n))
    if n < 20:
        return _UNIDADES[n]
    if n < 100:
        dezena, resto = divmod(n, 10)
        return _DEZENAS[dezena - 2] + (f" e {_UNIDADES[resto]}" if resto else "")
    if n == 100:
        return "cem"
    if n < 1000:
        centena, resto = divmod(n, 100)
        return _CENTENAS[centena - 1] + (f" e {por_extenso(resto)}" if resto else "")
    tamanho, um, varios = (1000, "mil", "mil") if n < 1_000_000 else (1_000_000, "um milhão", "milhões")
    grupo, resto = divmod(n, tamanho)
    texto = um if grupo == 1 else f"{por_extenso(grupo)} {varios}"
    if not resto:
        return texto
    ultimo = resto // 1000 if resto % 1000 == 0 else resto  # "dois milhões e quinhentos mil", "mil e cem"
    liga = " e " if ultimo < 100 or (ultimo < 1000 and ultimo % 100 == 0) else " "
    return texto + liga + por_extenso(resto)


def _decimal(inteiro, casas):
    casas = casas.rstrip("0")
    base = por_extenso(inteiro.replace(".", ""))
    if not casas:
        return base
    zeros = len(casas) - len(casas.lstrip("0"))
    fim = " ".join(["zero"] * zeros + [por_extenso(casas)]) if len(casas) <= 3 else " ".join(_UNIDADES[int(d)] for d in casas)
    return f"{base} vírgula {fim}"


def _hora(m):
    horas, minutos = int(m[1]), int(m[2])
    if horas > 23 or minutos > 59:
        return m[0]
    def feminino(n):
        partes = por_extenso(n).split(" ")
        partes[-1] = _FEMININO.get(partes[-1], partes[-1])
        return " ".join(partes)
    texto = f"{feminino(horas)} hora{'s' if horas != 1 else ''}"
    return texto + (f" e {por_extenso(minutos)} minuto{'s' if minutos != 1 else ''}" if minutos else "")


def _data(m):
    dia, mes = int(m[1]), int(m[2])
    if not 1 <= dia <= 31 or not 1 <= mes <= 12:
        return m[0]
    return ("primeiro" if dia == 1 else por_extenso(dia)) + f" de {_MESES[mes - 1]}" + (f" de {por_extenso(m[3])}" if m[3] else "")


def _dinheiro(m):
    reais, centavos = int(m[1].replace(".", "")), int((m[2] or "0").ljust(2, "0"))
    partes = []
    if reais or not centavos:
        milhao = "de " if reais >= 1_000_000 and reais % 1_000_000 == 0 else ""
        partes.append(f"{por_extenso(reais)} {milhao}{'real' if reais == 1 else 'reais'}")
    if centavos:
        partes.append(f"{por_extenso(centavos)} centavo{'s' if centavos != 1 else ''}")
    return " e ".join(partes)


def _ordinal(m):
    dezena, resto = divmod(int(m[1]), 10)
    nome = " ".join(p for p in (_ORDINAIS_10[dezena], _ORDINAIS[resto]) if p)
    if not nome:
        return m[0]
    return nome if m[2] == "º" else re.sub(r"o\b", "a", nome)


def _numero(m):
    medida = _MEDIDAS.get((m["medida"] or "").lower())
    if medida == "metros" and m["medida"] != "m" or medida == "segundos" and m["medida"] != "s":
        medida = None
    texto = _decimal(m["inteiro"], m["casas"] or "")
    if m["sinal"]:
        texto = "menos " + texto
    if medida is None:
        return texto + (f" {m['medida']}" if m["medida"] else "")
    if m["inteiro"] == "1" and not m["casas"]:
        medida = _NO_SINGULAR.get(medida, medida)
    return f"{texto} {medida}"


_NUMERO = re.compile(
    r"(?<![\w.,])(?P<sinal>[-−](?=\d))?(?P<inteiro>\d{1,3}(?:\.\d{3})+|\d+)(?:,(?P<casas>\d+))?"
    r"(?:\s?(?P<medida>km/h|[kmgt]b|[kcm]m|kg|ml|ms|min|[gm]hz|[°º]c|%|[ms](?![\w/²³])))?(?![\w]|[.,]\d)", re.IGNORECASE)
_VERSAO = re.compile(r"(?<![\w.,])\d{1,4}(?:\.\d{1,2}(?!\d))+(?![\w,])")  # 1.5, 3.13.2 (o milhar tem três casas)
_CONTAS = (("²", "ao quadrado"), ("³", "ao cubo"), ("+", "mais"), ("=", "igual a"), ("×", "vezes"), ("÷", "dividido por"),
           (">", "maior que"), ("<", "menor que"))
# Linhas que servem aos olhos, não ao ouvido.
_LINHA_TECNICA = re.compile(r"^\s*(?:⏱|↪|Você:|Você \(voz\):|⚠ Resposta não verificada|✓ Resposta verificada|[-=─━_*\s]{3,}$)")
_LINK = re.compile(r"(?:https?://|www\.)\S+", re.IGNORECASE)
_SIMBOLO = re.compile(r"[^\w\s.,;:!?%°ºª$/()'\"“”‘’–—-]")


def para_falar(texto):
    """O texto da tela, arrumado para ser ouvido. "" se não sobrar nada."""
    linhas, em_codigo = [], False
    for linha in str(texto or "").splitlines():
        if linha.lstrip().startswith("```"):
            if not em_codigo:
                linhas.append("O código está na tela.")
            em_codigo = not em_codigo
            continue
        if em_codigo or _LINHA_TECNICA.match(linha):
            continue
        linha = re.sub(r"^\s*(?:QUANTUM:|#{1,6}\s|[-*•]\s)\s*", "", linha)
        linha = _LINK.sub("o link que está na tela", linha)
        linha = re.sub(r"[*_`]+", "", linha)
        linha = re.sub(r"\b(\d{4})-(\d{2})-(\d{2})(?!\d)", r"\3/\2/\1", linha)
        linha = re.sub(r"(?<!\d)(\d{1,2}:\d{2}):\d{2}(?![\d:])", r"\1", linha)
        linha = re.sub(r"(?<!\d)(\d{1,2})[h:](\d{2})(?:min)?(?![\d:])", _hora, linha)
        linha = re.sub(r"(?<!\d)(\d{1,2})/(\d{1,2})(?:/(\d{4}))?(?![\d/])", _data, linha)
        linha = re.sub(r"R\$\s?(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d{1,2}))?(?!\d)", _dinheiro, linha)
        linha = re.sub(r"(?<!\w)(\d{1,2})([ºª])(?!\w)", _ordinal, linha)
        linha = _VERSAO.sub(lambda m: " ponto ".join(por_extenso(n) for n in m[0].split(".")), linha)
        linha = _NUMERO.sub(_numero, linha)
        for sinal, nome in _CONTAS:
            linha = linha.replace(sinal, f" {nome} ")
        linha = " ".join(_SIMBOLO.sub(" ", linha).replace(" / ", " ou ").split())
        if re.search(r"\w", linha):
            linhas.append(linha if linha[-1] in ".!?:;," else linha + ".")
    return " ".join(linhas)


# Como termina um pedido na tela: o que veio antes (a lista, o que foi à IA) é para ler, não para ouvir.
_FIM_DA_TAREFA = ("✋", "⚠️ Parei", "Nenhum passo completo")


def resposta_para_falar(itens):
    """O que dizer de tudo o que o QUANTUM escreveu desde o pedido."""
    cheios = [item for item in itens if item.strip()]
    if cheios and cheios[-1].lstrip().startswith(_FIM_DA_TAREFA):
        cheios = [cheios[-1].split("\nEnviados:")[0]]
    return para_falar("".join(cheios))


def cortar(texto, limite=MAX_FALA):
    """(o que falar agora, o resto), cortando no fim de uma frase quando dá."""
    if len(texto) <= limite:
        return texto, ""
    fim = max(texto.rfind(p, 0, limite) for p in (". ", "! ", "? "))
    if fim < limite // 3:
        fim = max(texto.rfind(" ", 0, limite), limite // 3)
    return texto[:fim + 1].strip(), texto[fim + 1:].strip()


def frases(texto):
    """Pedaços curtos: o primeiro som sai logo, e parar não espera a resposta inteira ficar pronta."""
    pedacos = []
    for frase in re.split(r"(?<=[.!?;:])\s+", texto):
        while len(frase) > 220:
            fim = max(frase.rfind(", ", 0, 220), frase.rfind(" ", 0, 220) if frase.rfind(", ", 0, 220) < 60 else -1)
            fim = fim if fim > 0 else 219
            pedacos.append(frase[:fim + 1].strip())
            frase = frase[fim + 1:].strip()
        if frase:
            pedacos.append(frase)
    return pedacos


# ------------------------------------------------------------
# A voz e a caixa de som de verdade
# ------------------------------------------------------------

class Voz:
    """Transforma uma frase em som (16 bits, mono)."""

    def __init__(self, pasta=None):
        pasta = pasta or voz.pasta_dos_modelos()
        try:
            voz.conferir_arquivos(pasta, ARQUIVOS)
            import sherpa_onnx
        except voz.ErroVoz as erro:
            raise voz.ErroVoz(MSG_FALTA if str(erro) == voz.MSG_FALTA else str(erro)) from None
        except (ImportError, OSError):
            raise voz.ErroVoz(MSG_FALTA) from None
        self._sherpa = sherpa_onnx
        caminhos = [os.path.join(pasta, nome) for nome in ARQUIVOS]
        try:
            self._modelo = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
                supertonic=sherpa_onnx.OfflineTtsSupertonicModelConfig(*caminhos), num_threads=2)))
        except (RuntimeError, ValueError) as erro:
            raise voz.ErroVoz(f"A voz de resposta não abriu ({type(erro).__name__}).") from None

    def falar(self, frase):
        """(som, amostras por segundo)."""
        pedido = self._sherpa.GenerationConfig()
        pedido.sid, pedido.num_steps, pedido.speed = VOZ, PASSOS, VELOCIDADE
        pedido.extra = {"lang": "pt"}
        som = self._modelo.generate(frase, pedido)
        return array.array("h", (int(max(-1.0, min(1.0, a)) * 32767) for a in som.samples)).tobytes(), som.sample_rate


class CaixaDeSom:
    """A saída de som padrão do Windows."""

    def __init__(self, taxa):
        try:
            import sounddevice
        except (ImportError, OSError):
            raise voz.ErroVoz(MSG_FALTA) from None
        self._erro = sounddevice.PortAudioError
        try:
            with voz.APARELHO_DE_SOM:
                self._saida = sounddevice.RawOutputStream(samplerate=taxa, channels=1, dtype="int16")
                self._saida.start()
        except (sounddevice.PortAudioError, ValueError):
            if getattr(self, "_saida", None) is not None:
                self._saida.close()
            raise voz.ErroVoz("Não achei uma saída de som para responder em voz alta.") from None

    def tocar(self, som):
        try:
            self._saida.write(som)
        except self._erro:
            raise voz.ErroVoz("A saída de som parou.") from None

    def fechar(self, ja=False):
        """`ja`: corta o que falta tocar. Sem isso, espera o fim do som."""
        try:
            self._saida.abort() if ja else self._saida.stop()
        except self._erro:
            pass
        with voz.APARELHO_DE_SOM:
            self._saida.close()


class Falante:
    """Um fio que fala um texto por vez. `avisar(falante, tipo, numero, texto)` é chamado desse fio, com "acabou" (falou tudo ou
    foi calado) ou "erro". `numero` é o da fala, para a janela descartar aviso atrasado."""

    def __init__(self, avisar, criar_voz=Voz, criar_caixa=CaixaDeSom):
        self._avisar = avisar
        self._criar_voz = criar_voz
        self._criar_caixa = criar_caixa
        self._novo = threading.Condition()
        self._texto = None
        self._numero = 0
        self._fim = False
        self._fio = None
        self._voz = None

    def dizer(self, texto):
        """Fala `texto` (já arrumado) no lugar do que estiver falando. Devolve o número desta fala."""
        with self._novo:
            self._numero += 1
            self._texto = texto
            self._novo.notify()
            numero = self._numero
        if self._fio is None:
            self._fio = threading.Thread(target=self._rodar, name="resposta-em-voz-alta", daemon=True)
            self._fio.start()
        return numero

    def calar(self):
        """Para no pedaço de som atual (até uns 0,2 segundo)."""
        with self._novo:
            self._numero += 1
            self._texto = None

    def desligar(self):
        with self._novo:
            self._numero += 1
            self._texto, self._fim = None, True
            self._novo.notify()

    def aguardar_fim(self, prazo=None):
        if self._fio is not None:
            self._fio.join(prazo)

    def _vale(self, numero):
        return self._numero == numero and not self._fim

    def _rodar(self):
        while True:
            with self._novo:
                while self._texto is None and not self._fim:
                    self._novo.wait()
                if self._fim:
                    return
                texto, numero, self._texto = self._texto, self._numero, None
            try:
                self._falar(texto, numero)
            except voz.ErroVoz as erro:
                self._avisar(self, "erro", numero, str(erro))
            except Exception as erro:  # noqa: BLE001
                self._avisar(self, "erro", numero, f"A resposta em voz alta parou por um erro ({type(erro).__name__}).")
            else:
                self._avisar(self, "acabou", numero, "")

    def _falar(self, texto, numero):
        if self._voz is None:
            self._voz = self._criar_voz()
        caixa = None
        try:
            for frase in frases(texto):
                if not self._vale(numero):
                    return
                som, taxa = self._voz.falar(frase)
                if not som:
                    continue
                if caixa is None and self._vale(numero):
                    caixa = self._criar_caixa(taxa)
                pedaco = int(taxa * PEDACO_S) * 2
                for inicio in range(0, len(som), pedaco):
                    if not self._vale(numero):
                        return
                    caixa.tocar(som[inicio:inicio + pedaco])
        finally:
            if caixa is not None:
                caixa.fechar(ja=not self._vale(numero))
