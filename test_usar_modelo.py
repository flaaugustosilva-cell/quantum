import unittest
from unittest.mock import Mock, patch

import main
from ai_engine import AIEngine, OllamaProvider, nome_modelo_ollama_valido
from test_main_calculator import MemoriaFake


MODELO_PADRAO = OllamaProvider.modelo
MODELO_GEMINI = "gemini-de-teste"


def criar_engine(provedor_atual="local"):
    """AIEngine real com Ollama simulado (sem rede) e Gemini falso."""
    local = OllamaProvider.__new__(OllamaProvider)
    local.cliente = Mock()
    local.cliente.chat.return_value = {
        "message": {"content": "Resposta local."}
    }
    local.cliente_status = Mock()
    local.cliente_status.list.side_effect = ConnectionError("sem Ollama no teste")

    gemini = Mock()
    gemini.modelo = MODELO_GEMINI
    gemini.status.return_value = {
        "ativo": True,
        "provedor": "Gemini",
        "modelo": MODELO_GEMINI,
        "motivo": "Ok",
    }

    engine = AIEngine.__new__(AIEngine)
    engine.provedores = {"local": local, "gemini": gemini}
    engine.provedor_atual = provedor_atual
    return engine, local, gemini


class TestNomeModeloOllama(unittest.TestCase):
    def test_nomes_validos(self):
        for nome in ["qwen3:4b", "qwen3:0.6b", "llama3.2", "phi-3_mini:latest"]:
            with self.subTest(nome=nome):
                self.assertTrue(nome_modelo_ollama_valido(nome))

    def test_nomes_invalidos(self):
        invalidos = [
            "",
            "Qwen3:4b",
            "qwen3 4b",
            "qwen3:4b\n",
            "../qwen3",
            "qwen3/4b",
            "qwen3;rm",
            ":4b",
            "modelo-ç",
            "a" * 101,
            None,
        ]
        for nome in invalidos:
            with self.subTest(nome=nome):
                self.assertFalse(nome_modelo_ollama_valido(nome))


class TestAIEngineSelecionarModeloLocal(unittest.TestCase):
    def test_nome_valido_troca_modelo_local(self):
        engine, local, _ = criar_engine()

        self.assertTrue(engine.selecionar_modelo_local("qwen3:4b"))

        self.assertEqual(local.modelo, "qwen3:4b")
        self.assertEqual(engine.provedor_atual, "local")
        # O padrão da classe não muda.
        self.assertEqual(OllamaProvider.modelo, MODELO_PADRAO)

    def test_nome_invalido_mantem_modelo_anterior(self):
        engine, local, _ = criar_engine()
        engine.selecionar_modelo_local("qwen3:1.7b")

        self.assertFalse(engine.selecionar_modelo_local("Qwen3 4B"))

        self.assertEqual(local.modelo, "qwen3:1.7b")

    def test_nome_invalido_nao_troca_provedor(self):
        engine, local, _ = criar_engine(provedor_atual="gemini")

        self.assertFalse(engine.selecionar_modelo_local("qwen3 4b"))

        self.assertEqual(engine.provedor_atual, "gemini")
        self.assertEqual(local.modelo, MODELO_PADRAO)

    def test_gemini_nao_e_afetado(self):
        engine, _, gemini = criar_engine(provedor_atual="gemini")

        engine.selecionar_modelo_local("qwen3:4b")

        self.assertEqual(gemini.modelo, MODELO_GEMINI)
        gemini.gerar_resposta.assert_not_called()
        gemini.pesquisar_web.assert_not_called()

    def test_proxima_resposta_usa_modelo_novo(self):
        engine, local, _ = criar_engine()

        engine.selecionar_modelo_local("qwen3:4b")
        engine.gerar_resposta("contexto")

        self.assertEqual(local.cliente.chat.call_args.kwargs["model"], "qwen3:4b")


class TestComandoUsarModelo(unittest.TestCase):
    def executar_main(self, entradas, provedor_atual="local"):
        memoria = MemoriaFake()
        engine, local, gemini = criar_engine(provedor_atual)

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

        saida = "\n".join(
            " ".join(str(arg) for arg in chamada.args)
            for chamada in imprimir.call_args_list
        )
        return memoria, engine, local, gemini, saida

    def test_comando_aparece_na_lista_de_comandos(self):
        *_, saida = self.executar_main(["sair"])

        self.assertIn("usar modelo <nome>", saida)

    def test_comando_troca_modelo_e_confirma(self):
        memoria, engine, local, _, saida = self.executar_main(
            ["usar modelo qwen3:4b", "sair"],
        )

        self.assertEqual(local.modelo, "qwen3:4b")
        self.assertIn("✓ Provedor alterado para: Ollama", saida)
        self.assertIn("✓ Modelo: qwen3:4b", saida)
        # Comando não é conversa: nada vai para o histórico.
        self.assertEqual(memoria.mensagens, [])

    def test_proxima_pergunta_usa_modelo_novo(self):
        memoria, _, local, gemini, _ = self.executar_main(
            ["usar modelo qwen3:4b", "O que é um átomo?", "sair"],
        )

        local.cliente.chat.assert_called_once()
        self.assertEqual(local.cliente.chat.call_args.kwargs["model"], "qwen3:4b")
        gemini.gerar_resposta.assert_not_called()
        gemini.gerar_verificacao.assert_not_called()
        self.assertEqual(memoria.mensagens[1]["provider"], "local")
        self.assertEqual(memoria.mensagens[1]["verificacao"], "nao_verificada")

    def test_nome_invalido_e_recusado_e_modelo_continua(self):
        memoria, engine, local, _, saida = self.executar_main(
            ["usar modelo qwen3:1.7b", "usar modelo Qwen3 4B", "sair"],
        )

        self.assertEqual(local.modelo, "qwen3:1.7b")
        self.assertIn("Nome de modelo inválido: 'Qwen3 4B'", saida)
        self.assertIn("Nada foi alterado", saida)
        # Não virou pergunta para o modelo.
        local.cliente.chat.assert_not_called()
        self.assertEqual(memoria.mensagens, [])

    def test_sem_nome_mostra_exemplo(self):
        _, _, local, _, saida = self.executar_main(["usar modelo", "sair"])

        self.assertEqual(local.modelo, MODELO_PADRAO)
        self.assertIn("Exemplo: usar modelo qwen3:4b", saida)
        local.cliente.chat.assert_not_called()

    def test_em_modo_gemini_passa_para_local_sem_mudar_gemini(self):
        _, engine, local, gemini, _ = self.executar_main(
            ["usar modelo qwen3:4b", "sair"],
            provedor_atual="gemini",
        )

        self.assertEqual(engine.provedor_atual, "local")
        self.assertEqual(local.modelo, "qwen3:4b")
        self.assertEqual(gemini.modelo, MODELO_GEMINI)

    def test_nome_invalido_em_modo_gemini_continua_no_gemini(self):
        _, engine, local, _, _ = self.executar_main(
            ["usar modelo qwen3 4b", "sair"],
            provedor_atual="gemini",
        )

        self.assertEqual(engine.provedor_atual, "gemini")
        self.assertEqual(local.modelo, MODELO_PADRAO)

    def test_status_e_provedores_mostram_modelo_escolhido(self):
        _, _, _, _, saida = self.executar_main(
            ["usar modelo qwen3:4b", "status", "provedores", "sair"],
        )

        # Confirmação + status + provedores.
        self.assertEqual(saida.count("Modelo: qwen3:4b"), 3)
        self.assertIn(f"Modelo: {MODELO_GEMINI}", saida)

    def test_avisa_quando_ollama_nao_tem_o_modelo(self):
        _, _, _, _, saida = self.executar_main(
            ["usar modelo qwen3:4b", "sair"],
        )

        self.assertIn("⚠️ Ollama não respondeu", saida)


if __name__ == "__main__":
    unittest.main()


class TestModeloPadrao(unittest.TestCase):
    def test_padrao_e_o_qwen3_1_7b(self):
        # Decisão de 05/10: maior nota no roteiro sem falha crítica.
        self.assertEqual(OllamaProvider.modelo, "qwen3:1.7b")
