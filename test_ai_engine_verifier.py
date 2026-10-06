import os
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import ai_engine
from ai_engine import AIEngine, ErroProvedor, GeminiProvider


class TestGeminiProviderVerificacao(unittest.TestCase):
    def setUp(self):
        self.prompt = "Prompt de verificação"
        self.texto_resposta = (
            '{"status":"ok","resumo":"Tudo certo.","problemas":[]}'
        )
        self.provider = GeminiProvider.__new__(GeminiProvider)
        self.provider.api_key = "chave-de-teste"
        self.provider.modelo = "modelo-de-teste"
        self.provider.client = Mock()
        self.provider.client.interactions.create.return_value = SimpleNamespace(
            output_text=f"  {self.texto_resposta}\n"
        )

    @patch("ai_engine.GEMINI_NAO_GUARDAR", True)
    def test_gerar_verificacao_retorna_texto_limpo(self):
        resultado = self.provider.gerar_verificacao(self.prompt)

        self.assertEqual(resultado, self.texto_resposta)
        self.provider.client.interactions.create.assert_called_once_with(
            model="modelo-de-teste",
            input=self.prompt,
            timeout=ai_engine.GEMINI_TIMEOUT,
            store=False,
        )

    @patch("ai_engine.GEMINI_NAO_GUARDAR", True)
    def test_gerar_resposta_envia_timeout_por_requisicao(self):
        resultado = self.provider.gerar_resposta("Contexto de geração")

        self.assertEqual(resultado, self.texto_resposta)
        self.provider.client.interactions.create.assert_called_once_with(
            model="modelo-de-teste",
            input="Contexto de geração",
            timeout=ai_engine.GEMINI_TIMEOUT,
            store=False,
        )

    @patch("ai_engine.GEMINI_NAO_GUARDAR", True)
    def test_resposta_vazia_gera_erro_provedor(self):
        self.provider.client.interactions.create.return_value = SimpleNamespace(
            output_text="  \n"
        )

        with self.assertRaises(ErroProvedor):
            self.provider.gerar_verificacao(self.prompt)

    def test_cliente_indisponivel_gera_erro_provedor(self):
        self.provider.client = None
        self.provider.motivo_inativo = "Gemini desativado para teste."

        with self.assertRaises(ErroProvedor):
            self.provider.gerar_verificacao(self.prompt)


class TestAIEngineVerificacao(unittest.TestCase):
    """Verificação cruzada (T18a): Ollama Cloud <-> Groq."""

    def setUp(self):
        self.prompt = "Prompt de verificação"
        self.local = Mock()
        self.gemini = Mock()
        self.ollama = Mock()
        self.groq = Mock()
        self.ollama.gerar_resposta.return_value = '{"status":"ok"}'
        self.groq.gerar_resposta.return_value = '{"status":"ok"}'
        self.engine = AIEngine.__new__(AIEngine)
        self.engine.provedores = {
            "local": self.local,
            "gemini": self.gemini,
            "ollama_nuvem": self.ollama,
            "groq": self.groq,
        }

    def test_mapa_e_cruzado_e_nunca_aponta_para_si_mesmo(self):
        self.assertEqual(
            ai_engine.VERIFICADOR_DE,
            {"ollama_nuvem": "groq", "groq": "ollama_nuvem"},
        )
        for origem, verificador in ai_engine.VERIFICADOR_DE.items():
            self.assertNotEqual(origem, verificador)

    def test_resposta_do_ollama_cloud_e_verificada_pelo_groq(self):
        self.engine.provedor_atual = "ollama_nuvem"

        resultado = self.engine.verificar_com_outra_nuvem(self.prompt)

        self.assertEqual(resultado, '{"status":"ok"}')
        self.groq.gerar_resposta.assert_called_once_with(self.prompt)
        self.ollama.gerar_resposta.assert_not_called()

    def test_resposta_do_groq_e_verificada_pelo_ollama_cloud(self):
        self.engine.provedor_atual = "groq"

        self.engine.verificar_com_outra_nuvem(self.prompt)

        self.ollama.gerar_resposta.assert_called_once_with(self.prompt)
        self.groq.gerar_resposta.assert_not_called()

    def test_modo_local_nao_envia_nada(self):
        self.engine.provedor_atual = "local"

        with self.assertRaisesRegex(ErroProvedor, "local"):
            self.engine.verificar_com_outra_nuvem(self.prompt)

        for provedor in (self.local, self.gemini, self.ollama, self.groq):
            provedor.gerar_resposta.assert_not_called()

    def test_gemini_nao_verifica_mais_nem_e_verificado(self):
        for atual in ("gemini", "mistral"):
            self.engine.provedor_atual = atual
            with self.assertRaises(ErroProvedor):
                self.engine.verificar_com_outra_nuvem(self.prompt)
        self.gemini.gerar_verificacao.assert_not_called()
        self.gemini.gerar_resposta.assert_not_called()

    def test_propaga_erro_do_verificador(self):
        erro = ErroProvedor("Groq indisponível.")
        self.groq.gerar_resposta.side_effect = erro
        self.engine.provedor_atual = "ollama_nuvem"

        with self.assertRaises(ErroProvedor) as contexto:
            self.engine.verificar_com_outra_nuvem(self.prompt)

        self.assertIs(contexto.exception, erro)
        self.assertEqual(self.engine.provedor_atual, "ollama_nuvem")

    def test_geracao_normal_continua_usando_provedor_selecionado(self):
        self.engine.provedor_atual = "local"
        self.local.gerar_resposta.return_value = "Resposta local."

        resultado = self.engine.gerar_resposta("contexto")

        self.assertEqual(resultado, "Resposta local.")
        self.local.gerar_resposta.assert_called_once_with("contexto")
        self.groq.gerar_resposta.assert_not_called()


class TestRepeticaoDoGemini(unittest.TestCase):
    def test_limite_de_uso_429_nao_e_repetido(self):
        # O SDK repetia o 429 esperando o tempo pedido pelo servidor, e o
        # QUANTUM parecia travado. Só falhas do servidor (5xx) repetem.
        from google.genai import types

        with (
            patch.dict(os.environ, {"GEMINI_API_KEY": "chave-de-teste"}),
            patch("google.genai.Client") as cliente,
        ):
            GeminiProvider()

        opcoes = cliente.call_args.kwargs["http_options"]
        self.assertIsInstance(opcoes, types.HttpOptions)
        repeticao = opcoes.retry_options
        self.assertEqual(repeticao.attempts, 1)
        self.assertNotIn(429, repeticao.http_status_codes)
        self.assertIn(503, repeticao.http_status_codes)


if __name__ == "__main__":
    unittest.main()
