"""Deterministic, controlled routing between QUANTUM capabilities."""

import ast
import re

from ai_engine import ErroProvedor
from calculator import avaliar_expressao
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

    def executar(self, entrada, contexto_modelo=None):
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
                resultado = self.web_searcher(self.engine, consulta)
            except ErroProvedor as erro:
                return self._erro("web_search", erro)

            return {**resultado, "tool": "web_search"}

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
            resposta = self.engine.gerar_resposta(contexto)
        except ErroProvedor as erro:
            return self._erro("model", erro)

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
        return isinstance(expressao, (ast.BinOp, ast.UnaryOp))

    @staticmethod
    def _erro(tool, erro):
        return {
            "success": False,
            "tool": tool,
            "answer": None,
            "error": str(erro),
        }
