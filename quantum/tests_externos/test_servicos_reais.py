"""Integração externa real (Etapa 02, 02.0). Só roda com QUANTUM_TESTES_EXTERNOS=1.

Não importa o pacote `tests` (que bloqueia a rede e retira as chaves): aqui a rede e as chaves
são as de verdade. Cada teste diz o que manda para fora.
"""

import os
import unittest

LIGADO = os.environ.get("QUANTUM_TESTES_EXTERNOS") == "1"
MOTIVO = "integração externa: rode com QUANTUM_TESTES_EXTERNOS=1 (ver tests_externos/README.md)"


@unittest.skipUnless(LIGADO, MOTIVO)
class TestOllamaLocalReal(unittest.TestCase):
    """Fala só com o Ollama em 127.0.0.1 (não sai do computador)."""

    def test_servidor_local_responde_e_tem_o_modelo_padrao(self):
        import ai_engine
        provedor = ai_engine.OllamaProvider()
        resposta = provedor.cliente_status.list()
        nomes = {getattr(m, "model", None) for m in getattr(resposta, "models", [])}
        self.assertIn("gemma4:e2b", nomes)


@unittest.skipUnless(LIGADO, MOTIVO)
class TestTavilyReal(unittest.TestCase):
    """Manda à Tavily só a consulta fixa "fotossíntese"; nada é gravado em dados/."""

    def setUp(self):
        if not os.environ.get("TAVILY_API_KEY"):
            self.skipTest("TAVILY_API_KEY não definida neste PC")
        import web_search
        self._arquivo = web_search.ARQUIVO_RETORNO_BRUTO
        web_search.ARQUIVO_RETORNO_BRUTO = None
        self.addCleanup(setattr, web_search, "ARQUIVO_RETORNO_BRUTO", self._arquivo)

    def test_pesquisa_real_devolve_fontes(self):
        import web_search
        resultado = web_search.pesquisar_web(None, "fotossíntese", servico="tavily")
        self.assertTrue(resultado.get("success"), resultado.get("error"))
        self.assertTrue(resultado.get("sources"))


if __name__ == "__main__":
    unittest.main()
