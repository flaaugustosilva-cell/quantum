"""Medição do planejador: a linha '⏱ Planejado em X s' mostra o detalhe que o
Ollama informa (carregar o modelo, ler o prompt, gerar), para achar onde vão os
segundos. Só números e tela: nada vai à memória, a modelo ou à nuvem.
"""

import json
import unittest
from unittest.mock import MagicMock, Mock, patch

import main
from ai_engine import AIEngine, ErroProvedor, OllamaProvider, PROVEDOR_LOCAL
from tests.test_i2_integracao import BaseI2, plano, passo

RESPOSTA_PLANO = {
    "message": {"content": json.dumps({"entendi": "x", "passos": []})},
    "load_duration": 40_000_000_000,
    "prompt_eval_duration": 5_000_000_000,
    "prompt_eval_count": 900,
    "eval_duration": 9_000_000_000,
    "eval_count": 60,
}


def provedor_simulado(resposta):
    prov = OllamaProvider.__new__(OllamaProvider)
    prov.modelo = "gemma4:e2b"
    prov._cliente_plano = Mock()
    prov._cliente_plano.chat.return_value = resposta
    return prov


class TestProvedorGuardaMedicaoDoPlano(unittest.TestCase):
    def test_guarda_a_medicao_sem_tocar_na_do_chat(self):
        prov = provedor_simulado(RESPOSTA_PLANO)
        prov.ultima_medicao = {"tokens": 7}
        prov.gerar_plano("prompt")
        self.assertEqual(prov.ultima_medicao_plano["carregar_s"], 40.0)
        self.assertEqual(prov.ultima_medicao_plano["tokens"], 60)
        self.assertEqual(prov.ultima_medicao, {"tokens": 7})

    def test_falha_limpa_a_medicao_anterior(self):
        prov = provedor_simulado(RESPOSTA_PLANO)
        prov.gerar_plano("prompt")
        prov._cliente_plano.chat.side_effect = ConnectionError("fora")
        with self.assertRaises(ErroProvedor):
            prov.gerar_plano("de novo")
        self.assertIsNone(prov.ultima_medicao_plano)

    def test_motor_so_devolve_dicionario(self):
        motor = AIEngine.__new__(AIEngine)
        local = Mock()
        local.ultima_medicao_plano = "lixo"
        motor.provedores = {PROVEDOR_LOCAL: local}
        self.assertIsNone(motor.medicao_do_ultimo_plano())
        local.ultima_medicao_plano = {"tokens": 1}
        self.assertEqual(motor.medicao_do_ultimo_plano(), {"tokens": 1})


class TestLinhaDoPlanejador(BaseI2):
    def rodar(self, medicao):
        nucleo, canal = self.abrir(["s"])
        ctx, _ = self.modelo_normal(nucleo)
        with (
            ctx,
            patch.object(nucleo.engine, "gerar_plano", return_value=plano([])),
            patch.object(nucleo.engine, "medicao_do_ultimo_plano",
                         return_value=medicao, create=True),
        ):
            nucleo.processar("Por que o céu é azul?")
        return canal.texto()

    def test_mostra_carregar_ler_e_gerar(self):
        texto = self.rodar({
            "carregar_s": 40.0, "contexto_s": 5.0, "contexto_tokens": 900,
            "gerar_s": 9.0, "tokens": 60,
        })
        self.assertIn("carregar o modelo: 40,0 s", texto)
        self.assertIn("ler o contexto: 5,0 s, 900 tokens", texto)
        self.assertIn("gerar: 60 tokens", texto)
        self.assertIn("⏱ Planejado em", texto)

    def test_sem_medicao_a_linha_continua_a_de_sempre(self):
        texto = self.rodar(None)
        self.assertRegex(texto, r"⏱ Planejado em [\d,]+ s \([^;()]+, local\)\.")

    def test_motor_sem_o_metodo_ou_com_erro_nao_atrapalha(self):
        class SemMetodo:
            pass

        class ComErro:
            def medicao_do_ultimo_plano(self):
                raise RuntimeError("x")

        self.assertIsNone(main._medicao_do_plano(SemMetodo()))
        self.assertIsNone(main._medicao_do_plano(ComErro()))


if __name__ == "__main__":
    unittest.main()
