import unittest
from unittest.mock import Mock, patch

import main


class MemoriaFake:
    def __init__(self):
        self.mensagens = []

    def carregar(self):
        return self.mensagens

    def recentes(self):
        return self.mensagens

    def adicionar(
        self,
        role,
        content,
        source=None,
        verificacao=None,
        provider=None,
        producer=None,
        caso_id=None,
    ):
        registro = {"role": role, "content": content}
        if source is not None:
            registro["source"] = source
        if verificacao is not None:
            registro["verificacao"] = verificacao
        if provider is not None:
            registro["provider"] = provider
        if producer is not None:
            registro["producer"] = producer
        if caso_id is not None:
            registro["caso_id"] = caso_id
        self.mensagens.append(registro)

    def __len__(self):
        return len(self.mensagens)


class TestIntegracaoCalculadora(unittest.TestCase):
    def executar_main(self, entradas, resposta_modelo="Resposta do modelo."):
        memoria = MemoriaFake()
        engine = Mock()
        engine.provedor_atual = "local"
        engine.status.return_value = {
            "provedor": "Ollama",
            "modelo": "qwen3:0.6b",
            "ativo": True,
            "motivo": "Ok",
        }
        engine.gerar_resposta.return_value = resposta_modelo

        with (
            patch.object(main, "Memory", return_value=memoria),
            patch.object(main, "AIEngine", return_value=engine),
            patch.object(
                main,
                "carregar_fatos",
                return_value={"usuario": {}, "quantum": {"nome": "QUANTUM"}},
            ),
            patch("builtins.input", side_effect=entradas),
            patch("builtins.print") as imprimir,
        ):
            main.main()

        saida = "\n".join(str(chamada.args) for chamada in imprimir.call_args_list)
        return memoria, engine, saida

    def test_main_encaminha_calculos_ao_orquestrador_e_a_calculadora(self):
        memoria, engine, saida = self.executar_main(
            ["2 + 2", "10 * 5", "sair"],
        )

        self.assertEqual(
            memoria.mensagens,
            [
                {
                    "role": "user", "content": "2 + 2",
                    "provider": "local", "producer": "usuario",
                },
                {
                    "role": "quantum", "content": "4",
                    "provider": "local", "producer": "calculadora",
                },
                {
                    "role": "user", "content": "10 * 5",
                    "provider": "local", "producer": "usuario",
                },
                {
                    "role": "quantum", "content": "50",
                    "provider": "local", "producer": "calculadora",
                },
            ],
        )
        engine.gerar_resposta.assert_not_called()
        engine.verificar_com_outra_nuvem.assert_not_called()
        self.assertIn("QUANTUM: 4", saida)
        self.assertIn("QUANTUM: 50", saida)

    def test_subtracao_associativa_usa_calculadora_local(self):
        memoria, engine, saida = self.executar_main(["5-3-1", "sair"])

        self.assertIn("QUANTUM: 1", saida)
        self.assertEqual(memoria.mensagens[1]["content"], "1")
        engine.gerar_resposta.assert_not_called()

    def test_divisao_por_zero_mantem_erro_controlado(self):
        memoria, engine, saida = self.executar_main(["10/0", "sair"])

        self.assertIn("Erro: Divisão por zero.", saida)
        self.assertEqual(
            memoria.mensagens[1]["content"],
            "Erro: Divisão por zero.",
        )
        engine.gerar_resposta.assert_not_called()

    def test_pergunta_normal_segue_para_modelo_e_fica_nao_verificada(self):
        memoria, engine, saida = self.executar_main(
            ["O que é um átomo?", "sair"],
        )

        self.assertIn("QUANTUM: Resposta do modelo.", saida)
        self.assertIn("Resposta não verificada", saida)
        engine.gerar_resposta.assert_called_once()
        engine.verificar_com_outra_nuvem.assert_not_called()
        self.assertEqual(memoria.mensagens[1]["provider"], "local")
        self.assertEqual(memoria.mensagens[1]["producer"], "quantum")
        self.assertEqual(memoria.mensagens[1]["verificacao"], "nao_verificada")

    def test_regressoes_de_datas_e_aritmetica_no_fluxo_real(self):
        entradas = ["25/12/2024", "10-12-2024", "5/3/24", "8/2", "10-2", "sair"]
        memoria, engine, saida = self.executar_main(entradas)

        self.assertEqual(engine.gerar_resposta.call_count, 3)
        calculos = [
            registro["content"]
            for registro in memoria.mensagens
            if registro.get("producer") == "calculadora"
        ]
        self.assertEqual(calculos, ["4.0", "8"])

    def test_resultado_gigante_nao_derruba_o_loop(self):
        memoria, engine, saida = self.executar_main(
            ["*".join(["9999**99"] * 11), "sair"],
        )

        self.assertIn("resultado numérico fora dos limites suportados", saida)
        engine.gerar_resposta.assert_not_called()


if __name__ == "__main__":
    unittest.main()
