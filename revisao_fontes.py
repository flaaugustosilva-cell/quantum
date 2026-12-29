"""Respostas presas à fonte e revisáveis (rodada 008).

Cada resposta lembra de qual fonte e versão saiu. A cada fonte nova ou corrigida todas as conclusões são refeitas, e só
as que mudaram são marcadas como superadas; o histórico fica. Tudo em memória: não grava em disco, não usa rede nem modelo.

Limite declarado: entende duração e velocidade média de frases no formato "O <objeto> percorreu <número> <unidade> em
<número> <unidade>." Os números saem sempre do texto da fonte. Um localizador (por exemplo, a TEIA num ensaio) pode
apenas sugerir qual fonte ler primeiro ou qual trecho conferir quando as regras não acham nada.
Na dúvida não conclui: pergunta com palavra ou número que não reconhece, ou fonte com ressalva ("suponha", "falso",
"errata"), ficam sem resposta. Não entende o contexto em volta além disso.
"""
import re
from itertools import islice
import unicodedata
from dataclasses import dataclass
from fractions import Fraction

# Estados de uma conclusão (seção 14 da rodada 008, só os que este ensaio produz).
INFERIDA, CORROBORADA, CONTESTADA, SUPERADA, DESCONHECIDA = (
    "inferida", "corroborada", "contestada", "superada", "desconhecida")

_METROS = {"m": Fraction(1), "metro": Fraction(1), "metros": Fraction(1), "km": Fraction(1000),
           "quilometro": Fraction(1000), "quilometros": Fraction(1000), "cm": Fraction(1, 100),
           "centimetro": Fraction(1, 100), "centimetros": Fraction(1, 100)}
_SEGUNDOS = {"s": Fraction(1), "segundo": Fraction(1), "segundos": Fraction(1), "min": Fraction(60),
             "minuto": Fraction(60), "minutos": Fraction(60), "h": Fraction(3600), "hora": Fraction(3600),
             "horas": Fraction(3600)}
# Só vírgula decimal: "1.000 metros" é mil em português e não pode virar 1. Com ponto, a frase não é lida.
_NUMERO = r"(\d{1,9}(?:,\d{1,6})?)"
# Palavras que tiram o "percorreu" do campo do afirmado, dentro do nome do objeto ou em qualquer ponto da fonte.
_NEGACOES = frozenset("nao nunca jamais nem quase talvez que disse teria deveria pode poderia apenas".split())
_RESSALVAS = frozenset(("se caso talvez falso falsa errata errado errada incorreto incorreta retificacao verdade mentira "
                        "suponha supondo imagine hipotese desmentido desmentida invalida invalidada descartada boato negado mentira").split())
# A frase começa no início, depois de pontuação ou de linha em branco, e termina em ponto (nunca em "?").
_MEDIDA = re.compile(
    r"(?:^|(?<=[.!;])|(?<=\n\n))[ \t]*(?:\r?\n[ \t]*)?(?:o|a|um|uma)\s+([a-z][a-z -]{0,40}?)\s+percorreu\s+" + _NUMERO
    + r"\s*([a-z]+)\s+em\s+" + _NUMERO + r"\s*([a-z]+)[ \t]*(?=[.!;]|$)")
_IGNORADAS = frozenset(("qual quais foi e era a o as os um uma de do da dos das em velocidade media que quanto valor "
                        "me diga calcule").split())


def _liso(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto.lower()) if not unicodedata.combining(c))


def _numero(texto):
    return Fraction(texto.replace(",", "."))


def mostrar_numero(valor):
    """6 -> "6"; 5,5 -> "5,5"; 1/3 -> "0,333"; 1/3000 -> "0,000333" (aproximados, nunca "0" para o que não é)."""
    if valor.denominator == 1:
        return str(valor.numerator)
    casas, x = 3, abs(valor)
    while x and x < Fraction(1, 10):
        casas, x = casas + 1, x * 10
    texto = f"{float(valor):.{casas}f}".rstrip("0").rstrip(".")
    return ("" if Fraction(texto) == valor else "aproximadamente ") + texto.replace(".", ",")


@dataclass(frozen=True)
class Fonte:
    id: str
    versao: int
    texto: str
    deriva_de: tuple = ()      # ids de fontes que ela copia: cópia não conta como segunda evidência


@dataclass(frozen=True)
class Medida:
    fonte: str
    versao: int
    objeto: str
    metros: Fraction
    segundos: Fraction
    trecho: str


@dataclass(frozen=True)
class Resposta:
    estado: str
    texto: str
    objeto: str = ""
    valor: object = None               # Fraction em m/s, ou None quando não há conclusão
    fontes: tuple = ()                 # ((id, versão), ...) que sustentam a conclusão
    limitacoes: tuple = ()
    motivo_da_mudanca: str = ""
    unidade: str = "m/s"


def tem_ressalva(fonte):
    return bool(_RESSALVAS & set(re.findall(r"[a-z]+", _liso(fonte.texto))))


def extrair(fonte):
    """Medidas reconhecidas na fonte. Unidade desconhecida não vira número; fonte com ressalva não é lida."""
    saida = []
    if tem_ressalva(fonte):
        return saida
    for m in _MEDIDA.finditer(_liso(fonte.texto)):
        objeto, d, ud, t, ut = m.groups()
        if "avo" not in objeto.split() and ud in _METROS and ut in _SEGUNDOS and not _NEGACOES & set(objeto.split()):
            saida.append(Medida(fonte.id, fonte.versao, objeto.strip(), _numero(d) * _METROS[ud],
                                _numero(t) * _SEGUNDOS[ut], m.group().strip()))
    return saida


def _essencia(resposta):
    return resposta.estado, resposta.valor, resposta.fontes, resposta.texto


class Memoria:
    """Fontes e conclusões de um ensaio. Some quando o programa fecha."""

    def __init__(self, localizador=None, orcamento=20):
        if type(orcamento) is not int or orcamento < 0:
            raise ValueError("o orçamento é um número inteiro, zero ou mais")
        self._fontes = {}              # id -> [versões, da mais antiga à atual]
        self._conclusoes = {}          # pergunta lisa -> [respostas, da mais antiga à atual]
        self._perguntas = {}           # pergunta lisa -> texto digitado
        self._localizador = localizador
        self.orcamento = orcamento

    def fonte(self, id_):
        return self._fontes[id_][-1]

    def versoes(self, id_):
        return tuple(self._fontes.get(id_, ()))

    def historico(self, pergunta):
        return tuple(self._conclusoes.get(_liso(pergunta).strip(), ()))

    def registrar(self, fonte):
        """Guarda uma versão nova, refaz todas as conclusões e supera só as que mudaram.

        Devolve [(pergunta, resposta antiga, resposta nova)] das que mudaram.
        """
        anteriores = self._fontes.get(fonte.id, [])
        if anteriores and fonte.versao <= anteriores[-1].versao:
            raise ValueError("a versão nova precisa ser maior que a atual")
        self._fontes[fonte.id] = anteriores + [fonte]
        mudaram = []
        for chave, historia in self._conclusoes.items():
            antiga = historia[-1]
            nova = self._concluir(self._perguntas[chave])
            if _essencia(nova) == _essencia(antiga):
                continue
            motivo = (f"A fonte {fonte.id} passou para a versão {fonte.versao}." if anteriores
                      else f"Chegou uma fonte nova, {fonte.id} versão {fonte.versao}.")
            nova = Resposta(nova.estado, nova.texto, nova.objeto, nova.valor, nova.fontes, nova.limitacoes, motivo, nova.unidade)
            historia[-1] = Resposta(SUPERADA, antiga.texto, antiga.objeto, antiga.valor, antiga.fontes,
                                    antiga.limitacoes, antiga.motivo_da_mudanca, antiga.unidade)
            historia.append(nova)
            mudaram.append((self._perguntas[chave], antiga, nova))
        return mudaram

    def responder(self, pergunta):
        chave = _liso(pergunta).strip()
        resposta = self._concluir(pergunta)
        historia = self._conclusoes.setdefault(chave, [])
        self._perguntas[chave] = pergunta
        if not historia or _essencia(historia[-1]) != _essencia(resposta):
            historia.append(resposta)
        return historia[-1]

    def _ordem(self, pergunta, avisos):
        atuais = [versoes[-1] for versoes in self._fontes.values()]
        if self._localizador is None or not atuais or len(atuais) > self.orcamento:
            return atuais, []
        try:
            sugeridas = self._localizador(pergunta, tuple(f.texto for f in atuais))
            ordem = list(dict.fromkeys(i for i in islice(sugeridas or (), len(atuais)) if type(i) is int and 0 <= i < len(atuais)))
        except Exception:  # o localizador é opcional: defeito nele nunca muda a conta
            avisos.append("O localizador falhou; usei a ordem das regras.")
            return atuais, []
        return ([atuais[i] for i in ordem] + [f for i, f in enumerate(atuais) if i not in ordem],
                [atuais[i] for i in ordem])

    def _concluir(self, pergunta):
        lisa = _liso(pergunta)
        if re.search(r"\bavo\b", lisa):
            return Resposta(DESCONHECIDA, "Avô e avó podem se confundir. Use outro identificador.")
        duracao = re.fullmatch(r"\s*(?:qual (?:foi )?a )?duracao(?: (?:do|da) [a-z ]+)?[?.!]?\s*", lisa) is not None
        if not duracao and not re.search(r"\bvelocidade\b", lisa):
            return Resposta(DESCONHECIDA, "Este ensaio só responde sobre velocidade média e duração.")
        if duracao and re.search(r"\b(?:media|velocidade|duracao .*duracao)\b", lisa):
            return Resposta(DESCONHECIDA, "Pergunte uma grandeza por vez.")
        if duracao:
            lisa = lisa.replace("duracao", "velocidade", 1)
        if re.search(r"[^a-z0-9 .,?!\s]", lisa) or lisa.count("velocidade") != 1:
            return Resposta(DESCONHECIDA, "Não reconheci parte da pergunta.")
        avisos = []
        ordem, sugeridas = self._ordem(pergunta, avisos)
        lidas = ordem[:self.orcamento]
        medidas = [m for f in lidas for m in extrair(f)]
        palavras = set(re.findall(r"[a-z]+", lisa))
        conhecidos = sorted({m.objeto for m in medidas})
        pedidos = [o for o in conhecidos if set(o.split()) <= palavras]
        # O que a pergunta traz além do objeto. Havendo sobra ou número, é outra pergunta: não respondo no lugar dela.
        sobra = palavras - _IGNORADAS - {p for o in pedidos for p in o.split()}
        if pedidos and (sobra or re.search(r"\d", lisa)):
            return Resposta(DESCONHECIDA, "Não reconheci parte da pergunta (" + (", ".join(sorted(sobra)) or "um número")
                            + "). Só respondo a velocidade média do trecho, em m/s.", limitacoes=tuple(avisos))
        if not pedidos:
            if ordem and not lidas:
                texto = "O limite de consulta não deixou ler nenhuma fonte."
            elif sobra or re.search(r"\d", lisa):
                texto = "Não encontrei nas fontes uma medida do que foi perguntado."
            elif len(conhecidos) == 1:
                pedidos = conhecidos
            else:
                texto = ("Falta dizer de qual objeto é a pergunta: " + ", ".join(conhecidos) + "." if conhecidos
                         else "Não há fonte com distância e tempo que eu saiba ler.")
        # "carrinho azul" é mais específico que "carrinho".
        pedidos = [o for o in pedidos if not any(set(o.split()) < set(p.split()) for p in pedidos)]
        if len(pedidos) > 1:
            return Resposta(DESCONHECIDA, "A pergunta cita mais de um objeto: " + ", ".join(pedidos) + ".",
                            limitacoes=tuple(avisos))
        if not pedidos:
            ressalvadas = [f"{f.id} v{f.versao}" for f in lidas if tem_ressalva(f)]
            if ressalvadas:
                avisos.append("Não usei os números destas fontes, que têm ressalva: " + ", ".join(ressalvadas) + ".")
            if len(ordem) > len(lidas):
                avisos.append("O limite de consulta acabou antes de ler todas as fontes.")
            if sugeridas:
                avisos.append("Trecho para você conferir (sugestão, não é conclusão): "
                              + ", ".join(f"{f.id} v{f.versao}" for f in sugeridas[:3]) + ".")
            return Resposta(DESCONHECIDA, texto, limitacoes=tuple(avisos))
        objeto = pedidos[0]
        if len(ordem) > len(lidas):
            # Sem ler tudo não dá para afirmar que nenhuma outra fonte discorda.
            return Resposta(DESCONHECIDA, "O limite de consulta acabou antes de eu poder conferir todas as fontes.",
                            objeto=objeto, limitacoes=tuple(avisos))
        do_objeto = [m for m in medidas if m.objeto == objeto]
        do_objeto.sort(key=lambda m: (m.fonte, m.versao))
        fontes = tuple(sorted({(m.fonte, m.versao) for m in do_objeto}))
        nulas = [f"{m.fonte} v{m.versao}" for m in do_objeto if m.segundos == 0]
        if nulas and not duracao:
            return Resposta(DESCONHECIDA, f"O tempo informado em {', '.join(nulas)} é zero: a velocidade média não está definida.",
                            objeto, None, fontes, tuple(avisos))
        if duracao:
            tempos = {m.segundos for m in do_objeto}
            if len(tempos) != 1:
                return Resposta(CONTESTADA, "As durações divergem.", objeto, None, fontes, tuple(avisos), unidade="s")
            tempo = do_objeto[0].segundos
            citadas = ", ".join(f"{i} v{v}" for i, v in fontes)
            return Resposta(INFERIDA, f"Duração = {mostrar_numero(tempo)} s. Fonte: {citadas}.",
                            objeto, tempo, fontes, tuple(avisos), unidade="s")
        valores = sorted({m.metros / m.segundos for m in do_objeto})
        if len(valores) > 1:
            partes = "; ".join(f"{m.fonte} v{m.versao}: {mostrar_numero(m.metros / m.segundos)} m/s" for m in do_objeto)
            return Resposta(CONTESTADA, f"As fontes discordam sobre {objeto} ({partes}). Não escolho uma sem critério.",
                            objeto, None, fontes, tuple(avisos))
        # Cópia declarada e texto igual contam como uma evidência só.
        raizes = {self._raiz(m.fonte) for m in do_objeto}
        textos = {" ".join(_liso(self.fonte(m.fonte).texto).split()) for m in do_objeto}
        estado = CORROBORADA if min(len(raizes), len(textos)) > 1 else INFERIDA
        base = do_objeto[0]
        conta = (f"v = Δs/Δt = {mostrar_numero(base.metros)} m / {mostrar_numero(base.segundos)} s = "
                 f"{mostrar_numero(valores[0])} m/s")
        citadas = ", ".join(f"{i} v{v}" for i, v in fontes)
        avisos.append("É a média do trecho; não diz a velocidade em cada instante.")
        if estado == INFERIDA:
            avisos.append("Há uma só evidência independente; não conferi a medida em si.")
        else:
            avisos.append("A independência das fontes é a declarada; não foi verificada.")
            if len({(m.metros, m.segundos) for m in do_objeto}) > 1:
                avisos.append("As medidas são diferentes; o que coincide é a razão entre distância e tempo.")
        return Resposta(estado, f"{conta}. Fonte: {citadas}.", objeto, valores[0], fontes, tuple(avisos))

    def _raiz(self, id_):
        """Fontes que se copiam (inclusive em círculo) contam como uma só."""
        vistos, fila = set(), [id_]
        while fila:
            atual = fila.pop()
            if atual in vistos:
                continue
            vistos.add(atual)
            versoes = self._fontes.get(atual)
            fila.extend(versoes[-1].deriva_de if versoes else ())
            fila.extend(i for i, v in self._fontes.items() if atual in v[-1].deriva_de)
        return min(vistos)


def conferir_palpite(resposta, palpite):
    """Compara o número do estudante com a conclusão. Nunca altera fonte nem conclusão."""
    if resposta.valor is None:
        return "Ainda não há um valor para comparar."
    if resposta.unidade == "s":
        segundos = re.fullmatch(r"\s*(\d{1,13}(?:,\d{1,6})?)\s*s?\s*", palpite)
        if segundos and _numero(segundos[1]) == resposta.valor:
            return "Confere com a duração da fonte."
        return "Confira o tempo em segundos. Um minuto tem 60 segundos."
    lido = re.fullmatch(r"\s*(\d{1,9}(?:,\d{1,6}|\.\d{1,2})?)\s*(?:m\s*/\s*s)?\s*", palpite)
    if not lido:
        return "Escreva só o número, em m/s, como 6 ou 5,5."
    mostrado = mostrar_numero(resposta.valor).removeprefix("aproximadamente ")
    if _numero(lido.group(1)) == resposta.valor or lido.group(1) == mostrado:
        return "Confere com a conta feita a partir da fonte."
    return (f"A conta com a fonte dá {mostrar_numero(resposta.valor)} m/s. Divida a distância pelo tempo e confira "
            "as unidades.")


def demonstracao():
    """O roteiro fictício do comando `ensaio fontes`."""
    memoria = Memoria()
    pergunta = "Qual foi a velocidade média do carrinho?"
    memoria.registrar(Fonte("F1", 1, "O carrinho percorreu 120 metros em 20 segundos."))
    memoria.registrar(Fonte("F2", 1, "O ciclista percorreu 1 km em 4 min."))
    antes = memoria.responder(pergunta)
    outra = memoria.responder("Qual foi a velocidade média do ciclista?")
    (_, _, depois), = memoria.registrar(Fonte("F1", 2, "O carrinho percorreu 100 metros em 20 segundos."))
    return "\n".join((
        "Ensaio com dados fictícios. Nada é gravado, nenhum modelo é chamado.",
        "",
        "F1 versão 1: O carrinho percorreu 120 metros em 20 segundos.",
        f"Pergunta: {pergunta}",
        f"Resposta ({antes.estado}): {antes.texto}",
        "",
        "Chegou a correção, F1 versão 2: O carrinho percorreu 100 metros em 20 segundos.",
        f"A resposta anterior ficou {memoria.historico(pergunta)[0].estado}. {depois.motivo_da_mudanca}",
        f"Nova resposta ({depois.estado}): {depois.texto}",
        "",
        "O que não dependia de F1 continua igual:",
        f"{outra.texto}",
        "",
        "Qual a duração do ciclista?",
        memoria.responder("Qual a duração do ciclista?").texto,
        "Limites: " + " ".join(depois.limitacoes),
    ))
