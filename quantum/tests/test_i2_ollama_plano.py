"""`OllamaProvider.gerar_plano` (I2): só o modelo local, JSON curto, sem pensar."""

import unittest
from unittest.mock import MagicMock, patch

import httpx
import ollama

import ai_engine
from ai_engine import ErroProvedor, OllamaProvider


def resposta(texto):
    return {"message": {"content": texto}}


def provedor_com_cliente(cliente):
    with patch("ai_engine.ollama.Client", return_value=MagicMock()):
        provedor = OllamaProvider()
    provedor._cliente_plano = cliente
    return provedor


class TestGerarPlano(unittest.TestCase):
    def test_devolve_o_texto_e_usa_as_opcoes_do_planejador(self):
        cliente = MagicMock()
        cliente.chat.return_value = resposta('  {"entendi": "x", "passos": []}  ')
        provedor = provedor_com_cliente(cliente)
        esquema = {"type": "object"}

        saida = provedor.gerar_plano("PROMPT", esquema)

        self.assertEqual(saida, {"texto": '{"entendi": "x", "passos": []}'})
        _, argumentos = cliente.chat.call_args
        self.assertEqual(argumentos["model"], provedor.modelo)
        self.assertEqual(argumentos["messages"], [{"role": "user", "content": "PROMPT"}])
        self.assertIs(argumentos["think"], False)
        self.assertEqual(argumentos["format"], esquema)
        self.assertEqual(argumentos["options"]["temperature"], 0)
        self.assertEqual(
            argumentos["options"]["num_predict"], ai_engine.OLLAMA_PLANO_NUM_PREDICT
        )
        self.assertEqual(argumentos["options"]["num_ctx"], ai_engine.OLLAMA_NUM_CTX)

    def test_cai_para_json_e_depois_sem_formato_quando_o_ollama_recusa(self):
        cliente = MagicMock()
        cliente.chat.side_effect = [
            ollama.ResponseError("invalid format", 400),
            ollama.ResponseError("invalid format", 400),
            resposta("{}"),
        ]
        provedor = provedor_com_cliente(cliente)

        provedor.gerar_plano("P", {"type": "object"})

        formatos = [c.kwargs.get("format", "SEM") for c in cliente.chat.call_args_list]
        self.assertEqual(formatos, [{"type": "object"}, "json", "SEM"])

    def test_sem_esquema_comeca_por_json(self):
        cliente = MagicMock()
        cliente.chat.return_value = resposta("{}")
        provedor_com_cliente(cliente).gerar_plano("P")
        self.assertEqual(cliente.chat.call_args.kwargs["format"], "json")

    def test_erro_400_no_ultimo_formato_vira_erro_do_provedor(self):
        cliente = MagicMock()
        cliente.chat.side_effect = ollama.ResponseError("quebrou", 400)
        with self.assertRaises(ErroProvedor):
            provedor_com_cliente(cliente).gerar_plano("P", {"type": "object"})
        self.assertEqual(cliente.chat.call_count, 3)

    def test_outros_erros_nao_tentam_outro_formato(self):
        cliente = MagicMock()
        cliente.chat.side_effect = ollama.ResponseError("servidor", 500)
        with self.assertRaises(ErroProvedor) as contexto:
            provedor_com_cliente(cliente).gerar_plano("P", {"type": "object"})
        self.assertIn("500", str(contexto.exception))
        self.assertEqual(cliente.chat.call_count, 1)

    def test_tempo_esgotado_conexao_e_erro_inesperado(self):
        casos = (
            (httpx.ReadTimeout("lento"), "demorou"),
            (ConnectionError("fora"), "conectar ao Ollama"),
            (RuntimeError("estranho"), "Erro inesperado"),
        )
        for excecao, trecho in casos:
            with self.subTest(excecao=type(excecao).__name__):
                cliente = MagicMock()
                cliente.chat.side_effect = excecao
                with self.assertRaises(ErroProvedor) as contexto:
                    provedor_com_cliente(cliente).gerar_plano("P")
                self.assertIn(trecho, str(contexto.exception))

    def test_resposta_vazia_ou_sem_texto(self):
        for conteudo in ("", "   ", None):
            with self.subTest(conteudo=conteudo):
                cliente = MagicMock()
                cliente.chat.return_value = resposta(conteudo)
                with self.assertRaises(ErroProvedor):
                    provedor_com_cliente(cliente).gerar_plano("P")

    def test_modelo_de_nuvem_e_recusado_antes_de_qualquer_envio(self):
        cliente = MagicMock()
        provedor = provedor_com_cliente(cliente)
        provedor.modelo = "gpt-oss:120b-cloud"
        with self.assertRaises(ErroProvedor):
            provedor.gerar_plano("P")
        cliente.chat.assert_not_called()

    def test_modelo_explicito_e_usado_sem_trocar_o_modelo_do_chat(self):
        cliente = MagicMock()
        cliente.chat.return_value = resposta("{}")
        provedor = provedor_com_cliente(cliente)
        provedor.modelo = "gemma3:1b"
        provedor.gerar_plano("P", modelo="gemma4:e2b")
        _, argumentos = cliente.chat.call_args
        self.assertEqual(argumentos["model"], "gemma4:e2b")
        self.assertEqual(provedor.modelo, "gemma3:1b")

    def test_modelo_explicito_de_nuvem_ou_invalido_e_recusado_antes_do_envio(self):
        for modelo in ("gpt-oss:120b-cloud", "gemma4:e2b-CLOUD", "", "modelo com espaço", 3):
            with self.subTest(modelo=modelo):
                cliente = MagicMock()
                with self.assertRaises(ErroProvedor):
                    provedor_com_cliente(cliente).gerar_plano("P", modelo=modelo)
                cliente.chat.assert_not_called()

    def test_o_cliente_do_plano_aponta_so_para_o_ollama_local_com_tempo_proprio(self):
        with patch("ai_engine.ollama.Client") as fabrica:
            provedor = OllamaProvider()
            fabrica.reset_mock()
            fabrica.return_value.chat.return_value = resposta("{}")
            provedor.gerar_plano("P")
        fabrica.assert_called_once_with(
            host="http://127.0.0.1:11434", timeout=ai_engine.OLLAMA_PLANO_TIMEOUT,
            trust_env=False,
        )
        self.assertLess(ai_engine.OLLAMA_PLANO_TIMEOUT, ai_engine.OLLAMA_TIMEOUT)


if __name__ == "__main__":
    unittest.main()
