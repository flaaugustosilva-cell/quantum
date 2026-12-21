import unittest
from unittest.mock import Mock, patch

import main
from ai_engine import AIEngine, OllamaProvider, nome_modelo_ollama_valido
from tests.test_main_calculator import MemoriaFake


MODELO_PADRAO = OllamaProvider.modelo
MODELO_NUVEM = "nuvem-de-teste"


def criar_engine(provedor_atual="local"):
    """AIEngine real com Ollama simulado (sem rede) e nuvem falsa."""
    local = OllamaProvider.__new__(OllamaProvider)
    local.cliente = Mock()
    local.cliente.chat.return_value = {
        "message": {"content": "Resposta local."}
    }
    local.cliente_status = Mock()
    local.cliente_status.list.side_effect = ConnectionError("sem Ollama no teste")

    nuvem = Mock()
    nuvem.modelo = MODELO_NUVEM
    nuvem.status.return_value = {
        "ativo": True,
        "provedor": "Ollama Cloud",
        "modelo": MODELO_NUVEM,
        "motivo": "Ok",
    }

    engine = AIEngine.__new__(AIEngine)
    # A verificação cruzada da nuvem vai ao Groq: aqui, um Groq falso.
    groq = Mock()
    groq.gerar_resposta.return_value = ""
    groq.status.return_value = {
        "ativo": False,
        "provedor": "Groq",
        "modelo": "groq-de-teste",
        "motivo": "Falso",
    }
    engine.provedores = {"local": local, "ollama_nuvem": nuvem, "groq": groq}
    engine.provedor_atual = provedor_atual
    return engine, local, nuvem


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
        engine, local, _ = criar_engine(provedor_atual="ollama_nuvem")

        self.assertFalse(engine.selecionar_modelo_local("qwen3 4b"))

        self.assertEqual(engine.provedor_atual, "ollama_nuvem")
        self.assertEqual(local.modelo, MODELO_PADRAO)

    def test_nuvem_nao_e_afetada(self):
        engine, _, nuvem = criar_engine(provedor_atual="ollama_nuvem")

        engine.selecionar_modelo_local("qwen3:4b")

        self.assertEqual(nuvem.modelo, MODELO_NUVEM)
        nuvem.gerar_resposta.assert_not_called()
        nuvem.pesquisar_web.assert_not_called()

    def test_proxima_resposta_usa_modelo_novo(self):
        engine, local, _ = criar_engine()

        engine.selecionar_modelo_local("qwen3:4b")
        engine.gerar_resposta("contexto")

        self.assertEqual(local.cliente.chat.call_args.kwargs["model"], "qwen3:4b")


class TestComandoUsarModelo(unittest.TestCase):
    def executar_main(self, entradas, provedor_atual="local"):
        memoria = MemoriaFake()
        engine, local, nuvem = criar_engine(provedor_atual)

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
        return memoria, engine, local, nuvem, saida

    def test_comando_aparece_na_lista_de_comandos(self):
        *_, saida = self.executar_main(["sair"])

        self.assertIn("usar modelo <nome>", saida)

    def test_comando_troca_modelo_e_confirma(self):
        memoria, engine, local, _, saida = self.executar_main(
            ["usar modelo qwen3:4b", "sair"],
        )

        self.assertEqual(local.modelo, "qwen3:4b")
        self.assertIn("✓ Pronto, agora estou usando o Ollama", saida)
        self.assertIn("com o modelo qwen3:4b.", saida)
        # Comando não é conversa: nada vai para o histórico.
        self.assertEqual(memoria.mensagens, [])

    def test_proxima_pergunta_usa_modelo_novo(self):
        memoria, _, local, nuvem, _ = self.executar_main(
            ["usar modelo qwen3:4b", "O que é um átomo?", "sair"],
        )

        local.cliente.chat.assert_called_once()
        self.assertEqual(local.cliente.chat.call_args.kwargs["model"], "qwen3:4b")
        nuvem.gerar_resposta.assert_not_called()
        nuvem.gerar_verificacao.assert_not_called()
        self.assertEqual(memoria.mensagens[1]["provider"], "local")
        self.assertEqual(memoria.mensagens[1]["verificacao"], "nao_verificada")

    def test_nome_invalido_e_recusado_e_modelo_continua(self):
        memoria, engine, local, _, saida = self.executar_main(
            ["usar modelo qwen3:1.7b", "usar modelo Qwen3 4B", "sair"],
        )

        self.assertEqual(local.modelo, "qwen3:1.7b")
        self.assertIn("Esse nome de modelo não vale: 'Qwen3 4B'", saida)
        self.assertIn("Não mudei nada", saida)
        # Não virou pergunta para o modelo.
        local.cliente.chat.assert_not_called()
        self.assertEqual(memoria.mensagens, [])

    def test_sem_nome_mostra_exemplo(self):
        _, _, local, _, saida = self.executar_main(["usar modelo", "sair"])

        self.assertEqual(local.modelo, MODELO_PADRAO)
        self.assertIn("'usar modelo qwen3:4b'", saida)
        local.cliente.chat.assert_not_called()

    def test_em_modo_nuvem_passa_para_local_sem_mudar_a_nuvem(self):
        _, engine, local, nuvem, _ = self.executar_main(
            ["usar modelo qwen3:4b", "sair"],
            provedor_atual="ollama_nuvem",
        )

        self.assertEqual(engine.provedor_atual, "local")
        self.assertEqual(local.modelo, "qwen3:4b")
        self.assertEqual(nuvem.modelo, MODELO_NUVEM)

    def test_nome_invalido_em_modo_nuvem_continua_na_nuvem(self):
        _, engine, local, _, _ = self.executar_main(
            ["usar modelo qwen3 4b", "sair"],
            provedor_atual="ollama_nuvem",
        )

        self.assertEqual(engine.provedor_atual, "ollama_nuvem")
        self.assertEqual(local.modelo, MODELO_PADRAO)

    def test_status_e_provedores_mostram_modelo_escolhido(self):
        _, _, _, _, saida = self.executar_main(
            ["usar modelo qwen3:4b", "status", "provedores", "sair"],
        )

        # Status + provedores (a confirmação agora diz "com o modelo ...").
        self.assertEqual(saida.count("Modelo: qwen3:4b"), 2)
        self.assertIn("com o modelo qwen3:4b.", saida)
        self.assertIn(f"Modelo: {MODELO_NUVEM}", saida)

    def test_avisa_quando_ollama_nao_tem_o_modelo(self):
        _, _, _, _, saida = self.executar_main(
            ["usar modelo qwen3:4b", "sair"],
        )

        self.assertIn("⚠️ Ollama não respondeu", saida)


if __name__ == "__main__":
    unittest.main()


class TestModeloPadrao(unittest.TestCase):
    def test_padrao_e_o_gemma4_e2b(self):
        # Decisão de 16/10 (tarefa 4g): 43/52 e 20,1 s sem falha crítica.
        self.assertEqual(OllamaProvider.modelo, "gemma4:e2b")
