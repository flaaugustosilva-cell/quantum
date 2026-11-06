"""AUD2: serviço em português e `audio explicar` sem supor defeito quando o veredito é OK."""
import unittest

import main
from percepcao_audio import diagnosticar_audio, rotulo_servico


def estado(audiosrv="running", builder="running"):
    return {
        "suportado": True,
        "servicos": {"Audiosrv": {"status": audiosrv}, "AudioEndpointBuilder": {"status": builder}},
        "resumo_dispositivos": {"total": 1, "ativos": 1},
    }


class TestRotulos(unittest.TestCase):
    def test_estados_conhecidos_em_portugues(self):
        self.assertEqual(rotulo_servico("stopped"), "parado")
        self.assertEqual(rotulo_servico("running"), "em execução")
        self.assertEqual(rotulo_servico("start_pending"), "iniciando")
        self.assertEqual(rotulo_servico("nao_encontrado"), "não encontrado")

    def test_estado_desconhecido_ou_vazio_nao_quebra(self):
        self.assertEqual(rotulo_servico("erro_X"), "erro_X")
        self.assertEqual(rotulo_servico(""), "inativo")
        self.assertEqual(rotulo_servico(None), "inativo")

    def test_veredito_sem_ingles(self):
        for diag in (diagnosticar_audio(estado(audiosrv="stopped")),
                     diagnosticar_audio(estado(builder="stopped"))):
            self.assertIn("está parado", diag["veredito"])
            self.assertNotIn("stopped", diag["veredito"])


class TestPromptExplicacao(unittest.TestCase):
    def test_veredito_ok_proibe_supor_defeito(self):
        prompt = main.prompt_explicacao_audio("OK: Serviços de áudio em execução.")
        self.assertIn("NÃO encontrou problema", prompt)
        self.assertIn("NÃO suponha", prompt)
        self.assertIn("OK: Serviços de áudio em execução.", prompt)

    def test_veredito_com_defeito_pede_passos(self):
        prompt = main.prompt_explicacao_audio("O serviço 'Áudio do Windows' está parado.")
        self.assertNotIn("NÃO encontrou problema", prompt)
        self.assertIn("o que o usuário deve fazer", prompt)
        self.assertIn("SOMENTE", prompt)


if __name__ == "__main__":
    unittest.main()
