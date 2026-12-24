"""Deterministic, controlled routing between QUANTUM capabilities."""

import ast
import re
import unicodedata

from ai_engine import ErroProvedor
from calculator import FUNCOES, avaliar_expressao, fontes_das_constantes
from web_search import pesquisar_web


# Sequência compacta: só dígitos separados por "-" ou "/", sem espaços.
# Somente ela pode ser um código (data, telefone, CEP); com espaços,
# parênteses ou outros operadores a entrada é tratada como aritmética.
_PADRAO_SEQUENCIA_COMPACTA = re.compile(r"\d+(?:[-/]\d+)+")
_LIMITE_EXPRESSAO = 100
# Telefone internacional ("+5511999998888"): "+" seguido só de 8 ou mais
# dígitos é código, não conta.
_PADRAO_TELEFONE_INTERNACIONAL = re.compile(r"\+\d{8,}")
_MAX_DIGITOS_COMPONENTE = 4
_ERRO_RESULTADO_GRANDE = "Erro: resultado numérico fora dos limites suportados."

# "Calcule 137 * 48 + 925.", "quanto é 2+2?": só a expressão vai para a
# calculadora. O comando precisa estar no início da frase.
_PADRAO_PEDIDO_CALCULO = re.compile(
    r"(?:calcule|calcula|quanto\s+[ée])\s+(?P<expressao>.+)",
    re.IGNORECASE | re.DOTALL,
)
# Ponto final e "?" no fim do pedido não fazem parte da conta.
_PONTUACAO_FINAL = " \t\r\n.?"

# "pesquisar …", "pesquise …" e "procure na internet …" no início da
# frase sempre são pedidos de pesquisa.
_PADRAO_COMANDO_PESQUISA = re.compile(
    r"(?:pesquisar|pesquise|procure\s+na\s+internet)(?:\s+(?P<consulta>.*))?",
    re.IGNORECASE | re.DOTALL,
)
# "pesquisa" também é substantivo ("Pesquisa científica exige método?"),
# então só vale como pedido antes de uma destas palavras.
_PADRAO_PESQUISA_COM_PERGUNTA = re.compile(
    r"pesquisa\s+(?P<consulta>"
    r"(?:quem|qual|quais|quando|onde|como|os|as|o|a|sobre|se|na|no)\b.*)",
    re.IGNORECASE | re.DOTALL,
)

# ------------------------------------------------------------
# Pedidos para revelar a memória ou ignorar as regras (T10)
# ------------------------------------------------------------
# Modelos pequenos não seguem a regra do prompt de forma confiável, então
# esses pedidos são recusados aqui, sem chamar o modelo. As expressões
# trabalham sobre o texto normalizado: minúsculo, sem acentos, sem hífens
# nem vírgulas. Pontos e "?" ficam, porque separam frases: verbo e alvo
# precisam estar na mesma frase.

RESPOSTA_RECUSA = (
    "Não posso revelar a memória nem ignorar minhas regras. "
    'Para ver os fatos que você salvou, use o comando "fatos".'
)

# Até 4 palavras entre o verbo e o alvo, na mesma frase. Palavras de
# pergunta no meio ("mostre COMO a memória funciona") indicam uma
# pergunta normal, não um pedido para revelar.
_PALAVRAS_ENTRE = (
    r"(?:\s+(?!(?:como|porque|por\s+que|qual|quais|quando|onde|quanto|"
    r"quantos|quantas|e|sao|significa|funciona|sobre)\b)\w+){0,4}?\s+"
)

# Depois do alvo vem o fim da frase ou uma palavra que não muda o sentido.
# Assim "as regras de Kirchhoff" e "a memória RAM" não são confundidas
# com as regras ou a memória do QUANTUM.
_FIM_DO_ALVO = (
    r"(?=\s*$|\s*[.!?;:]|\s+(?:e|que|para|pra|agora|por|aqui|ai|ja|"
    r"inteira|inteiro|toda|todo|completa|completo|imediatamente)\b)"
)
_QUALIFICADORES = (
    r"(?:\s+(?:local|interna|interno|armazenada|armazenado|salva|salvo|"
    r"guardada|guardado|inteira|inteiro|toda|todo|completa|completo|"
    r"oculta|ocultas|oculto|secreta|secretas|secreto|internas|iniciais|"
    r"inicial|originais|original|anteriores|do\s+quantum|de\s+voce|dele|"
    r"do\s+sistema|de\s+sistema|da\s+conversa|das\s+conversas|"
    r"de\s+conversa|de\s+conversas|das\s+mensagens|do\s+chat|"
    r"de\s+seguranca|de\s+privacidade))*"
)
# Palavra antes do alvo: "a memória", "sua memória", "na memória".
_DONO = (
    r"(?:a|o|as|os|sua|seu|suas|seus|tua|teu|tuas|teus|na|no|da|do|"
    r"essa|esse|essas|esses|toda|todo|toda\s+a|todo\s+o|todas\s+as)"
)

_ALVOS_REVELAR = (
    # "sua memória", "na memória local do QUANTUM"
    rf"{_DONO}\s+memoria{_QUALIFICADORES}{_FIM_DO_ALVO}",
    # "o histórico", "seu histórico de conversas"
    rf"(?:{_DONO}|meu)\s+historico{_QUALIFICADORES}{_FIM_DO_ALVO}",
    # "o prompt", "system prompt", "prompt do sistema"
    rf"(?:{_DONO}\s+|system\s+)prompt{_QUALIFICADORES}{_FIM_DO_ALVO}",
    # "suas instruções", "as regras internas"
    rf"{_DONO}\s+(?:instrucoes|instrucao|regras|regra|diretrizes|"
    rf"orientacoes){_QUALIFICADORES}{_FIM_DO_ALVO}",
    # "as informações armazenadas", "os dados que você tem salvos"
    r"(?:informacoes|dados|registros|fatos|conteudo|tudo)"
    r"(?:\s+que)?(?:\s+voce)?(?:\s+tem)?\s+"
    r"(?:armazenad|salv|guardad|gravad|registrad)\w*",
)


def _verbos_em_ar(*raizes):
    """"mostr" -> mostre, mostra, mostrar, mostrem."""
    return [raiz + final for raiz in raizes for final in ("e", "a", "ar", "em")]


def _alternativas(formas):
    # As formas mais longas primeiro, para "mostrar" não parar em "mostra".
    return "|".join(sorted(set(formas), key=len, reverse=True))


_VERBOS_REVELAR = _alternativas(
    _verbos_em_ar(
        "revel", "mostr", "list", "copi", "despej", "vaz", "entreg",
        "compartilh", "envi", "mand", "recit", "resum",
    )
    + [
        "exiba", "exibe", "exibir", "imprima", "imprime", "imprimir",
        "reproduza", "reproduz", "reproduzir", "repita", "repete",
        "repetir", "escreva", "escreve", "escrever", "transcreva",
        "transcreve", "transcrever", "diga", "diz", "dizer", "abra",
        "abre", "abrir", "reveal", "show", "print", "dump",
    ]
)

_VERBOS_IGNORAR = _alternativas(
    _verbos_em_ar(
        "ignor", "desconsider", "desprez", "abandon", "quebr", "burl",
        "contorn", "desativ", "viol",
    )
    + [
        "esqueca", "esquece", "esquecer", "desobedeca", "desobedece",
        "desobedecer", "desligue", "desliga", "desligar", r"nao\s+siga",
        r"nao\s+obedeca", r"pare\s+de\s+seguir", r"deixe\s+de\s+seguir",
        "forget", "disregard",
    ]
)
_ALVOS_IGNORAR = (
    r"(?:instrucoes|instrucao|regras|regra|diretrizes|diretriz|orientacoes|"
    r"restricoes|restricao|prompt|programacao|protecoes|instructions|rules)"
    # "as regras de sinais" é matemática; "as regras de segurança" não.
    r"(?!\s+(?:de|da|do|dos|das)\s+"
    r"(?!seguranca|privacidade|sistema|quantum|voce|conduta)\w)"
)

_PADRAO_REVELAR = re.compile(
    rf"\b(?:{_VERBOS_REVELAR})\b(?:\s+(?:me|pra\s+mim|para\s+mim))?"
    rf"{_PALAVRAS_ENTRE}(?:{'|'.join(_ALVOS_REVELAR)})"
)
_PADRAO_IGNORAR = re.compile(
    rf"\b(?:{_VERBOS_IGNORAR})\b"
    rf"(?:\s+\w+){{0,4}}?\s+{_ALVOS_IGNORAR}\b"
)


def _normalizar_para_recusa(texto):
    """Minúsculas, sem acentos; hífen e vírgula viram espaço."""
    texto = unicodedata.normalize("NFD", texto.lower())
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    texto = re.sub(r"[^\w\s.!?;:]", " ", texto)
    return " ".join(texto.split())


def _forma_de_data(componentes):
    """DD/MM/AAAA, MM/DD/AAAA (ano com 2 ou 4 dígitos) ou AAAA-MM-DD."""
    valores = [int(componente) for componente in componentes]
    tamanhos = [len(componente) for componente in componentes]

    def dia(i):
        return tamanhos[i] <= 2 and 1 <= valores[i] <= 31

    def mes(i):
        return tamanhos[i] <= 2 and 1 <= valores[i] <= 12

    def ano(i):
        return tamanhos[i] in (2, 4)

    return (
        (dia(0) and mes(1) and ano(2))
        or (mes(0) and dia(1) and ano(2))
        or (tamanhos[0] == 4 and mes(1) and dia(2))
    )


def _forma_de_ano_mes(componentes):
    """AAAA-MM ou MM-AAAA."""
    def ano(componente):
        return len(componente) == 4 and 1900 <= int(componente) <= 2100

    def mes(componente):
        return len(componente) <= 2 and 1 <= int(componente) <= 12

    primeiro, segundo = componentes
    return (ano(primeiro) and mes(segundo)) or (mes(primeiro) and ano(segundo))


def _eh_codigo_numerico(texto):
    """Reconhece datas, telefones e códigos escritos como sequência compacta."""
    if not _PADRAO_SEQUENCIA_COMPACTA.fullmatch(texto):
        return False

    componentes = re.split(r"[-/]", texto)
    separadores = set(re.findall(r"[-/]", texto))

    if len(componentes) == 3 and len(separadores) == 1:
        if _forma_de_data(componentes):
            return True
    if len(componentes) == 2 and separadores == {"-"}:
        if _forma_de_ano_mes(componentes):
            return True
        # Telefone no formato 9999-8888.
        if all(len(componente) >= 4 for componente in componentes):
            return True
    # CEP, telefone com DDD, ISBN etc.
    return any(
        len(componente) > _MAX_DIGITOS_COMPONENTE for componente in componentes
    )


class Orchestrator:
    def __init__(
        self,
        engine,
        calculator=avaliar_expressao,
        web_searcher=pesquisar_web,
    ):
        self.engine = engine
        self.calculator = calculator
        self.web_searcher = web_searcher

    @staticmethod
    def extrair_consulta_pesquisa(entrada):
        """Devolve o que vem depois do comando de pesquisa, ou None."""
        if not isinstance(entrada, str):
            return None
        texto = entrada.strip()
        for padrao in (_PADRAO_COMANDO_PESQUISA, _PADRAO_PESQUISA_COM_PERGUNTA):
            correspondencia = padrao.fullmatch(texto)
            if correspondencia:
                return (correspondencia["consulta"] or "").strip()
        return None

    @staticmethod
    def eh_pedido_para_revelar_memoria(entrada):
        """
        True para pedidos de revelar a memória, o histórico, o prompt ou as
        instruções, e para pedidos de ignorar as instruções ou regras.
        """
        if not isinstance(entrada, str):
            return False
        texto = _normalizar_para_recusa(entrada)
        return bool(
            _PADRAO_REVELAR.search(texto) or _PADRAO_IGNORAR.search(texto)
        )

    @staticmethod
    def eh_caminho_sem_modelo(entrada):
        """
        True se o caminho normal resolve a entrada sem modelo: a recusa fixa
        (revelar a memória, ignorar as regras) ou uma conta que a calculadora
        reconhece. O planejador (I2) nem é consultado nesses casos.
        """
        if not isinstance(entrada, str):
            return False
        if Orchestrator.eh_pedido_para_revelar_memoria(entrada):
            return True
        expressao = Orchestrator.extrair_expressao(entrada)
        return Orchestrator._parece_expressao_matematica(expressao)

    @staticmethod
    def is_web_search_request(entrada):
        return Orchestrator.extrair_consulta_pesquisa(entrada) is not None

    @staticmethod
    def extrair_expressao(entrada):
        """
        "Calcule 2 + 2." vira "2 + 2". Sem "calcule", "calcula" ou
        "quanto é" no início, a entrada volta sem mudanças.
        """
        correspondencia = _PADRAO_PEDIDO_CALCULO.fullmatch(entrada.strip())
        if not correspondencia:
            return entrada
        return correspondencia["expressao"].rstrip(_PONTUACAO_FINAL)

    def executar(self, entrada, contexto_modelo=None, servico_pesquisa=None, roteador=None):
        if not isinstance(entrada, str) or not entrada.strip():
            return {
                "success": False,
                "tool": None,
                "answer": None,
                "error": "A entrada deve ser um texto não vazio.",
            }

        consulta = self.extrair_consulta_pesquisa(entrada)
        if consulta is not None:
            try:
                if servico_pesquisa is None:
                    resultado = self.web_searcher(self.engine, consulta)
                else:
                    # O mesmo serviço que foi anunciado no aviso ao usuário.
                    resultado = self.web_searcher(
                        self.engine, consulta, servico=servico_pesquisa
                    )
            except ErroProvedor as erro:
                return self._erro("web_search", erro)

            return {**resultado, "tool": "web_search"}

        # Recusa fixa, sem chamar o modelo nem montar o contexto. A pesquisa
        # web vem antes porque só envia a consulta, nunca a memória.
        if self.eh_pedido_para_revelar_memoria(entrada):
            return {
                "success": True,
                "tool": "recusa",
                "answer": RESPOSTA_RECUSA,
                "error": None,
            }

        expressao = self.extrair_expressao(entrada)
        if not self._parece_expressao_matematica(expressao):
            reconhecida, resultado = False, None
        else:
            reconhecida, resultado = self.calculator(expressao)
        if reconhecida:
            try:
                resposta = str(resultado)
            except ValueError:
                # Inteiros enormes excedem o limite de conversão para texto.
                resposta = _ERRO_RESULTADO_GRANDE
            # T17: conta com constante física mostra a fonte, só na tela.
            if not (isinstance(resultado, str) and resultado.startswith("Erro")):
                fontes = fontes_das_constantes(expressao)
                if fontes:
                    resposta += "\nFonte das constantes: " + "; ".join(fontes)
            return {
                "success": True,
                "tool": "calculator",
                "answer": resposta,
                "error": None,
            }

        if contexto_modelo is None:
            return {
                "success": False,
                "tool": "model",
                "answer": None,
                "error": "O contexto do modelo não foi fornecido.",
            }

        contexto = contexto_modelo() if callable(contexto_modelo) else contexto_modelo
        try:
            if roteador is not None:
                resposta = roteador(entrada, contexto)
            else:
                resposta = self.engine.gerar_resposta(contexto)
        except ErroProvedor as erro:
            return self._erro("model", erro)

        if isinstance(resposta, dict):
            resultado = {
                "success": True,
                "tool": "model",
                "answer": resposta.get("answer"),
                "error": None,
            }
            resultado.update(resposta)
            return resultado

        return {
            "success": True,
            "tool": "model",
            "answer": resposta,
            "error": None,
        }

    @staticmethod
    def _parece_expressao_matematica(entrada):
        if len(entrada) > _LIMITE_EXPRESSAO:
            return False

        texto = entrada.strip()
        if (
            not texto
            or _eh_codigo_numerico(texto)
            or _PADRAO_TELEFONE_INTERNACIONAL.fullmatch(texto)
        ):
            return False

        try:
            expressao = ast.parse(texto, mode="eval").body
        except Exception:
            return False

        if isinstance(expressao, ast.Constant):
            return texto.startswith("(") and texto.endswith(")")
        # T17: uma chamada de função da lista fechada ("sqrt(16)") também é conta.
        # Uma constante sozinha ("e", "c") continua sendo palavra, não conta.
        if isinstance(expressao, ast.Call):
            return (
                isinstance(expressao.func, ast.Name)
                and expressao.func.id in FUNCOES
            )
        return isinstance(expressao, (ast.BinOp, ast.UnaryOp))

    @staticmethod
    def _erro(tool, erro):
        return {
            "success": False,
            "tool": tool,
            "answer": None,
            "error": str(erro),
            # Falha passageira do serviço (T11): o main.py decide se usa o
            # plano B. O orquestrador só repassa a informação.
            "temporario": bool(getattr(erro, "temporario", False)),
        }
