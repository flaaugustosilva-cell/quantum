import unittest
from unittest.mock import Mock

import ai_engine
from ai_engine import AIEngine, ErroProvedor


class TestAIEngineVerificacao(unittest.TestCase):
    """Verificação cruzada (T18a): Ollama Cloud <-> Groq."""

    def setUp(self):
        self.prompt = "Prompt de verificação"
        self.local = Mock()
        self.ollama = Mock()
        self.groq = Mock()
        self.ollama.gerar_resposta.return_value = '{"status":"ok"}'
        self.groq.gerar_resposta.return_value = '{"status":"ok"}'
        self.engine = AIEngine.__new__(AIEngine)
        self.engine.provedores = {
            "local": self.local,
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

        for provedor in (self.local, self.ollama, self.groq):
            provedor.gerar_resposta.assert_not_called()

    def test_provedores_removidos_nao_verificam_nem_enviam_nada(self):
        for atual in ("gemini", "mistral"):
            self.engine.provedor_atual = atual
            with self.assertRaises(ErroProvedor):
                self.engine.verificar_com_outra_nuvem(self.prompt)
        for provedor in (self.local, self.ollama, self.groq):
            provedor.gerar_resposta.assert_not_called()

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


if __name__ == "__main__":
    unittest.main()
