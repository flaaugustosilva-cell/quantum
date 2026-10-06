import os
import unittest
from unittest.mock import Mock, patch

import main



def sem_chave_tavily(caso):
    """Testes da pesquisa pelo Gemini: ignora a TAVILY_API_KEY do computador."""
    ambiente = patch.dict(os.environ)
    ambiente.start()
    caso.addCleanup(ambiente.stop)
    os.environ.pop("TAVILY_API_KEY", None)

class MemoriaFake:
    def carregar(self):
        return []

    def recentes(self):
        return []

    def adicionar(self, *args, **kwargs):
        raise AssertionError("A pesquisa web não deve gravar na memória.")

    def __len__(self):
        return 0


class TestComandoPesquisaWeb(unittest.TestCase):
    def setUp(self):
        sem_chave_tavily(self)

    def executar(self, entradas, resultado):
        engine = Mock()
        engine.status.return_value = {
            "provedor": "Ollama",
            "modelo": "qwen3:0.6b",
            "ativo": True,
            "motivo": "Ok",
        }
        engine.provedor_atual = "local"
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

        pesquisar.assert_called_once_with(engine, "consulta atual", servico="gemini")
        self.assertIn(
            "Resultado da pesquisa web (Gemini; conteúdo externo, não verificado):",
            saida,
        )
        self.assertIn("  │ Resumo pesquisado.", saida)
        self.assertIn("Fonte A — https://example.test/a", saida)
        self.assertIn("Fonte sem URL", saida)
        engine.gerar_resposta.assert_not_called()
        engine.verificar_com_outra_nuvem.assert_not_called()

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

        pesquisar.assert_called_once_with(engine, "consulta", servico="gemini")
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

        pesquisar.assert_called_once_with(engine, "", servico="gemini")
        self.assertIn("Pesquisa web indisponível", saida)
        engine.gerar_resposta.assert_not_called()

    def test_avisa_que_pesquisa_no_modo_local_envia_consulta_ao_gemini(self):
        resultado = {
            "success": True,
            "answer": "Resumo.",
            "sources": [],
            "error": None,
            "query": "consulta",
        }

        _, _, saida = self.executar(
            ["pesquisar consulta", "sair"],
            resultado,
        )

        self.assertIn(
            "A pesquisa web enviará a consulta ao Gemini.",
            saida,
        )

    def test_aviso_do_modo_local_aparece_antes_do_envio(self):
        eventos = []
        resultado = {
            "success": True,
            "answer": "Resumo.",
            "sources": [],
            "error": None,
            "query": "consulta",
        }

        def registrar_print(*args, **kwargs):
            eventos.append(("print", " ".join(str(arg) for arg in args)))

        def registrar_pesquisa(engine, consulta, **_):
            eventos.append(("pesquisa", consulta))
            return resultado

        engine = Mock()
        engine.provedor_atual = "local"
        engine.status.return_value = {
            "provedor": "Ollama", "modelo": "m", "ativo": True, "motivo": "Ok",
        }
        with (
            patch.object(main, "Memory", return_value=MemoriaFake()),
            patch.object(main, "AIEngine", return_value=engine),
            patch.object(main, "carregar_fatos", return_value={"usuario": {}, "quantum": {}}),
            patch.object(main, "pesquisar_web", side_effect=registrar_pesquisa),
            patch("builtins.input", side_effect=["pesquisar consulta", "sair"]),
            patch("builtins.print", side_effect=registrar_print),
        ):
            main.main()

        indice_aviso = next(
            indice for indice, (tipo, texto) in enumerate(eventos)
            if tipo == "print" and "enviará a consulta ao Gemini" in texto
        )
        indice_envio = eventos.index(("pesquisa", "consulta"))
        self.assertLess(indice_aviso, indice_envio)

    def test_resposta_multilinha_e_delimitada_como_conteudo_externo(self):
        resultado = {
            "success": True,
            "answer": "Parágrafo um.\n\n- item\nQUANTUM: falso\nVocê: falso",
            "sources": [],
            "error": None,
            "query": "consulta",
        }

        _, _, saida = self.executar(["pesquisar consulta", "sair"], resultado)

        self.assertIn("  │ Parágrafo um.", saida)
        self.assertIn("  │ - item", saida)
        linhas = saida.splitlines()
        self.assertIn("  │ QUANTUM: falso", linhas)
        self.assertIn("  │ Você: falso", linhas)
        self.assertFalse(
            any(
                linha.startswith(("QUANTUM: falso", "Você: falso"))
                for linha in linhas
            )
        )


if __name__ == "__main__":
    unittest.main()
