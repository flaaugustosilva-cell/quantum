"""Deterministic, controlled routing between QUANTUM capabilities."""

from ai_engine import ErroProvedor
from calculator import avaliar_expressao
from web_search import pesquisar_web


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
    def is_web_search_request(entrada):
        if not isinstance(entrada, str):
            return False
        comando = entrada.strip().casefold()
        return comando == "pesquisar" or comando.startswith("pesquisar ")

    def executar(self, entrada, contexto_modelo=None):
        if not isinstance(entrada, str) or not entrada.strip():
            return {
                "success": False,
                "tool": None,
                "answer": None,
                "error": "A entrada deve ser um texto não vazio.",
            }

        if self.is_web_search_request(entrada):
            consulta = entrada.strip()[len("pesquisar"):].strip()
            try:
                resultado = self.web_searcher(self.engine, consulta)
            except ErroProvedor as erro:
                return self._erro("web_search", erro)

            return {**resultado, "tool": "web_search"}

        reconhecida, resultado = self.calculator(entrada)
        if reconhecida:
            return {
                "success": True,
                "tool": "calculator",
                "answer": str(resultado),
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
    def _erro(tool, erro):
        return {
            "success": False,
            "tool": tool,
            "answer": None,
            "error": str(erro),
        }
