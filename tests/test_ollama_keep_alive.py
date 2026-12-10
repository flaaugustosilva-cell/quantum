"""Manter o modelo local carregado (keep_alive): sem isso o Ollama descarrega
o modelo em 5 minutos e a chamada seguinte gasta 25 a 40 s só carregando.
Não muda o que o modelo recebe nem o que sai do computador.
"""

import unittest
from unittest.mock import Mock

import ai_engine
from ai_engine import OllamaProvider
from tests.sentinela_ambiente import com_chave

RESPOSTA = {"message": {"content": "ok"}}


def provedor():
    prov = OllamaProvider.__new__(OllamaProvider)
    prov.modelo = "gemma4:e2b"
    prov.cliente = Mock()
    prov.cliente.chat.return_value = RESPOSTA
    prov._cliente_plano = Mock()
    prov._cliente_plano.chat.return_value = RESPOSTA
    return prov


class TestKeepAlive(unittest.TestCase):
    def test_valor_e_um_tempo_razoavel(self):
        self.assertEqual(ai_engine.OLLAMA_KEEP_ALIVE, "15m")

    def test_chat_pede_manter_o_modelo(self):
        prov = provedor()
        prov.gerar_resposta("oi")
        self.assertEqual(
            prov.cliente.chat.call_args.kwargs["keep_alive"], "15m"
        )

    def test_planejador_pede_manter_o_modelo(self):
        prov = provedor()
        prov.gerar_plano("prompt")
        self.assertEqual(
            prov._cliente_plano.chat.call_args.kwargs["keep_alive"], "15m"
        )

    def test_analise_pede_manter_o_modelo(self):
        prov = provedor()
        prov.gerar_analise("prompt")
        self.assertEqual(
            prov.cliente.chat.call_args.kwargs["keep_alive"], "15m"
        )

    def test_planejador_manda_keep_alive_em_todos_os_formatos(self):
        import ollama
        prov = provedor()
        recusa = ollama.ResponseError("formato", 400)
        prov._cliente_plano.chat.side_effect = [recusa, recusa, RESPOSTA]
        prov.gerar_plano("prompt", {"type": "object"})
        chamadas = prov._cliente_plano.chat.call_args_list
        self.assertEqual(len(chamadas), 3)
        for chamada in chamadas:
            self.assertEqual(chamada.kwargs["keep_alive"], "15m")

    @com_chave("OLLAMA_API_KEY")  # 02.0: o provedor de nuvem exige a chave (falsa aqui)
    def test_nuvem_nao_recebe_keep_alive(self):
        from ai_engine import OllamaNuvemProvider
        cliente = Mock()
        cliente.chat.return_value = RESPOSTA
        prov = OllamaNuvemProvider(cliente=cliente)
        prov.gerar_resposta("oi")
        self.assertNotIn("keep_alive", cliente.chat.call_args.kwargs)


if __name__ == "__main__":
    unittest.main()
