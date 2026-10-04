import unittest
from unittest.mock import Mock, patch

import main


class MemoriaFake:
    def carregar(self):
        return []

    def recentes(self):
        return []

    def adicionar(self, role, content):
        raise AssertionError("A pesquisa web não deve gravar na memória.")

    def __len__(self):
        return 0


class TestComandoPesquisaWeb(unittest.TestCase):
    def executar(self, entradas, resultado):
        engine = Mock()
        engine.status.return_value = {
            "provedor": "Ollama",
            "modelo": "qwen3:0.6b",
            "ativo": True,
            "motivo": "Ok",
        }
        memoria = MemoriaFake()
        with (
            patch.object(main, "Memory", return_value=memoria),
            patch.object(main, "AIEngine", return_value=engine),
            patch.object(
                main,
                "carregar_fatos",
                return_value={"usuario": {}, "quantum": {"nome": "QUANTUM"}},
            ),
            patch.object(main, "pesquisar_web", return_value=resultado) as pesquisar,
            patch("builtins.input", side_effect=entradas),
            patch("builtins.print") as imprimir,
        ):
            main.main()
        saida = "\n".join(
            " ".join(str(arg) for arg in chamada.args)
            for chamada in imprimir.call_args_list
        )
        return engine, pesquisar, saida

    def test_comando_encaminha_consulta_e_exibe_resposta_e_fontes(self):
        resultado = {
            "success": True,
            "answer": "Resumo pesquisado.",
            "sources": [
                {"title": "Fonte A", "url": "https://example.test/a"},
                {"title": "Fonte sem URL"},
            ],
            "error": None,
            "query": "consulta atual",
        }

        engine, pesquisar, saida = self.executar(
            ["pesquisar consulta atual", "sair"],
            resultado,
        )

        pesquisar.assert_called_once_with(engine, "consulta atual")
        self.assertIn("Pesquisa QUANTUM: Resumo pesquisado.", saida)
        self.assertIn("Fonte A — https://example.test/a", saida)
        self.assertIn("Fonte sem URL", saida)
        engine.gerar_resposta.assert_not_called()
        engine.verificar_com_gemini.assert_not_called()

    def test_erro_e_exibido_sem_quebrar_o_loop(self):
        resultado = {
            "success": False,
            "answer": "",
            "sources": [],
            "error": "Gemini indisponível.",
            "query": "consulta",
        }

        engine, pesquisar, saida = self.executar(
            ["pesquisar consulta", "sair"],
            resultado,
        )

        pesquisar.assert_called_once_with(engine, "consulta")
        self.assertIn("Pesquisa web indisponível: Gemini indisponível.", saida)
        engine.gerar_resposta.assert_not_called()

    def test_comando_sem_consulta_informa_erro_sem_chamar_provider(self):
        resultado = {
            "success": False,
            "answer": "",
            "sources": [],
            "error": "A consulta de pesquisa deve ser um texto não vazio.",
            "query": "",
        }

        engine, pesquisar, saida = self.executar(
            ["pesquisar", "sair"],
            resultado,
        )

        pesquisar.assert_called_once_with(engine, "")
        self.assertIn("Pesquisa web indisponível", saida)
        engine.gerar_resposta.assert_not_called()


if __name__ == "__main__":
    unittest.main()
