import unittest
from unittest.mock import Mock, patch

import ollama

import ai_engine
from ai_engine import ErroProvedor, OllamaProvider
import main


def provedor_simulado():
    prov = OllamaProvider.__new__(OllamaProvider)
    prov.cliente = Mock()
    prov.cliente.chat.return_value = {"message": {"content": "ok"}}
    prov.cliente_status = Mock()
    return prov


class TestPensamentoDoOllama(unittest.TestCase):
    def test_padrao_e_ligado(self):
        # Decisão do Flavio em 05/10: qualidade antes de velocidade.
        self.assertIs(ai_engine.OLLAMA_PENSAR, True)

    def test_envia_think_conforme_padrao_do_modelo(self):
        # 16/10 (4g): o modelo padrão local passou a ser gemma4:e2b, que tem
        # pensamento desligado na tabela (43/52 em 20,1 s contra 73,0 s ligado).
        prov = provedor_simulado()
        prov.gerar_resposta("oi")
        self.assertIs(prov.cliente.chat.call_args.kwargs["think"], False)
        # Modelo fora da tabela por família segue OLLAMA_PENSAR (True).
        prov.modelo = "modelo-fora-da-tabela"
        prov.gerar_resposta("oi")
        self.assertIs(prov.cliente.chat.call_args.kwargs["think"], True)

    def test_respeita_a_configuracao(self):
        # Modelo fora da tabela por modelo: vale OLLAMA_PENSAR.
        prov = provedor_simulado()
        prov.modelo = "modelo-fora-da-tabela"
        with patch.object(ai_engine, "OLLAMA_PENSAR", False):
            prov.gerar_resposta("oi")
        self.assertIs(prov.cliente.chat.call_args.kwargs["think"], False)

    def test_analise_tem_pensamento_proprio_desligado_por_padrao(self):
        # 09/10: na análise de fontes o desligado fez 18/28 e o ligado 17/28,
        # 3 a 5 vezes mais lento. O pensamento do chat não muda.
        self.assertIs(ai_engine.OLLAMA_PENSAR_ANALISE, False)
        prov = provedor_simulado()
        prov.modelo = "qwen3:1.7b"
        prov.gerar_analise("prompt")
        self.assertIs(prov.cliente.chat.call_args.kwargs["think"], False)
        prov.gerar_resposta("oi")
        self.assertIs(prov.cliente.chat.call_args.kwargs["think"], True)

    def test_analise_respeita_a_propria_configuracao(self):
        prov = provedor_simulado()
        prov.modelo = "qwen3:1.7b"
        with patch.object(ai_engine, "OLLAMA_PENSAR_ANALISE", True):
            prov.gerar_analise("prompt")
        self.assertIs(prov.cliente.chat.call_args.kwargs["think"], True)
        with patch.object(ai_engine, "OLLAMA_PENSAR", False):
            prov.gerar_analise("prompt")
        self.assertIs(prov.cliente.chat.call_args.kwargs["think"], False)

    def test_biblioteca_antiga_vira_erro_provedor(self):
        prov = provedor_simulado()
        prov.cliente.chat.side_effect = TypeError(
            "chat() got an unexpected keyword argument 'think'"
        )
        with self.assertRaises(ErroProvedor) as ctx:
            prov.gerar_resposta("oi")
        self.assertIn("Atualize o Ollama", str(ctx.exception))

    def test_servidor_antigo_vira_erro_provedor(self):
        prov = provedor_simulado()
        prov.cliente.chat.side_effect = ollama.ResponseError(
            "json: unknown field \"think\"", 400
        )
        with self.assertRaises(ErroProvedor) as ctx:
            prov.gerar_resposta("oi")
        self.assertIn("Atualize o Ollama", str(ctx.exception))

    def test_outro_erro_400_continua_com_mensagem_propria(self):
        prov = provedor_simulado()
        prov.cliente.chat.side_effect = ollama.ResponseError("modelo ruim", 400)
        with self.assertRaises(ErroProvedor) as ctx:
            prov.gerar_resposta("oi")
        self.assertNotIn("Atualize o Ollama", str(ctx.exception))
        self.assertIn("400", str(ctx.exception))

    def test_status_informa_pensamento(self):
        prov = provedor_simulado()
        prov.cliente_status.list.side_effect = ConnectionError("sem Ollama")
        prov.modelo = "modelo-fora-da-tabela"
        self.assertIs(prov.status()["pensamento"], True)
        with patch.object(ai_engine, "OLLAMA_PENSAR", False):
            self.assertIs(prov.status()["pensamento"], False)


class TestStatusMostraPensamento(unittest.TestCase):
    def saida(self, funcao, engine):
        with patch("builtins.print") as imprimir:
            funcao(engine)
        return "\n".join(str(c.args[0]) for c in imprimir.call_args_list if c.args)

    def engine(self, pensamento):
        status = {"ativo": True, "provedor": "Ollama", "modelo": "m",
                  "motivo": "x", "pensamento": pensamento}
        engine = Mock()
        engine.status.return_value = status
        engine.status_todos.return_value = {
            "local": status,
            "ollama_nuvem": {"ativo": False, "provedor": "Ollama Cloud", "modelo": "g", "motivo": "y"},
        }
        return engine

    def test_status_desligado_e_ligado(self):
        self.assertIn("Pensamento: desligado", self.saida(main.mostrar_status, self.engine(False)))
        self.assertIn("Pensamento: ligado", self.saida(main.mostrar_status, self.engine(True)))

    def test_provedores_mostra_so_para_o_ollama(self):
        saida = self.saida(main.mostrar_provedores, self.engine(False))
        self.assertEqual(saida.count("Pensamento:"), 1)


if __name__ == "__main__":
    unittest.main()
