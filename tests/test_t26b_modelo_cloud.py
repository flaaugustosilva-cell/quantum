"""T26b: o modo local recusa modelos "-cloud".

O Ollama local repassa modelos com "cloud" no nome (ex.: gpt-oss:120b-cloud)
a ollama.com. O que o QUANTUM manda a eles SAI do computador, o que quebra a
regra de privacidade do modo local. Estes testes não usam rede nem Ollama:
o cliente do Ollama é um Mock e o que se confere é se ele chegou a ser
chamado.
"""

import os
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import avaliar_roteiro
import avaliar_t21
import main
from ai_engine import (
    ErroProvedor,
    OllamaProvider,
    modelo_ollama_e_de_nuvem,
    nome_modelo_ollama_valido,
)
from tests.test_main_calculator import MemoriaFake
from tests.test_usar_modelo import MODELO_PADRAO, criar_engine

NOMES_DE_NUVEM = [
    "gpt-oss:120b-cloud",
    "qwen3-coder:480b-cloud",
    "glm-4.6:cloud",
    "GPT-OSS:120B-CLOUD",
    "Cloud:1b",
    "cloud",
    "meu-Cloud-modelo:1b",
    "qwen3:1.7b-CLOUD",
]
NOMES_LOCAIS = ["qwen3:1.7b", "gemma3:1b", "llama3.2:3b", "qwen3:4b", "phi-3_mini:latest"]


class TestFuncaoModeloDeNuvem(unittest.TestCase):
    def test_nomes_com_cloud_em_qualquer_caixa_e_posicao(self):
        for nome in NOMES_DE_NUVEM:
            with self.subTest(nome=nome):
                self.assertTrue(modelo_ollama_e_de_nuvem(nome))

    def test_modelos_locais_do_projeto_passam(self):
        for nome in NOMES_LOCAIS:
            with self.subTest(nome=nome):
                self.assertFalse(modelo_ollama_e_de_nuvem(nome))

    def test_valor_que_nao_e_texto_nao_quebra(self):
        for valor in (None, 123, b"x-cloud", ["x-cloud"]):
            with self.subTest(valor=valor):
                self.assertFalse(modelo_ollama_e_de_nuvem(valor))


class TestMotorRecusaModeloDeNuvem(unittest.TestCase):
    def test_selecionar_modelo_de_nuvem_devolve_false(self):
        for nome in NOMES_DE_NUVEM:
            engine, local, _ = criar_engine()
            with self.subTest(nome=nome):
                self.assertFalse(engine.selecionar_modelo_local(nome))
                self.assertEqual(local.modelo, MODELO_PADRAO)

    def test_recusa_nao_troca_modelo_anterior(self):
        engine, local, _ = criar_engine()
        engine.selecionar_modelo_local("gemma3:1b")

        self.assertFalse(engine.selecionar_modelo_local("gpt-oss:120b-cloud"))

        self.assertEqual(local.modelo, "gemma3:1b")

    def test_recusa_nao_troca_provedor(self):
        for provedor in ("ollama_nuvem", "groq"):
            engine, local, _ = criar_engine(provedor_atual=provedor)
            with self.subTest(provedor=provedor):
                self.assertFalse(
                    engine.selecionar_modelo_local("gpt-oss:120b-cloud")
                )
                self.assertEqual(engine.provedor_atual, provedor)

    def test_recusa_nao_mexe_na_escolha_de_pensamento_da_sessao(self):
        engine, local, _ = criar_engine()
        engine.selecionar_modelo_local("qwen3:1.7b")
        engine.definir_pensamento_local(False)

        engine.selecionar_modelo_local("gpt-oss:120b-cloud")

        self.assertIs(local.pensar, False)

    def test_recusa_nao_chama_nenhum_provedor(self):
        engine, local, nuvem = criar_engine()

        engine.selecionar_modelo_local("gpt-oss:120b-cloud")

        local.cliente.chat.assert_not_called()
        local.cliente_status.list.assert_not_called()
        nuvem.gerar_resposta.assert_not_called()

    def test_modelo_local_normal_continua_funcionando(self):
        engine, local, _ = criar_engine()

        self.assertTrue(engine.selecionar_modelo_local("llama3.2:3b"))
        self.assertEqual(local.modelo, "llama3.2:3b")


class TestProvedorLocalNuncaFalaComModeloDeNuvem(unittest.TestCase):
    """Trava de segunda camada: vale mesmo se o nome entrar por outro
    caminho (atributo trocado direto, outra versão do código)."""

    def provedor(self, modelo):
        local = OllamaProvider.__new__(OllamaProvider)
        local.cliente = Mock()
        local.cliente_status = Mock()
        local.modelo = modelo
        return local

    def test_gerar_resposta_recusa_antes_de_qualquer_pedido(self):
        local = self.provedor("gpt-oss:120b-cloud")

        with self.assertRaises(ErroProvedor) as erro:
            local.gerar_resposta("contexto com nome e histórico")

        self.assertIn("nuvem", str(erro.exception))
        local.cliente.chat.assert_not_called()

    def test_mensagem_de_erro_nao_foi_embrulhada_como_erro_inesperado(self):
        local = self.provedor("x:1b-cloud")

        with self.assertRaises(ErroProvedor) as erro:
            local.gerar_resposta("oi")

        self.assertNotIn("inesperado", str(erro.exception))

    def test_gerar_analise_recusa_antes_de_qualquer_pedido(self):
        local = self.provedor("gpt-oss:120b-cloud")

        with self.assertRaises(ErroProvedor):
            local.gerar_analise("prompt com texto da fonte")

        local.cliente.chat.assert_not_called()

    def test_chat_interno_tambem_recusa(self):
        local = self.provedor("gpt-oss:120b-cloud")

        with self.assertRaises(ErroProvedor):
            local._chat("contexto")

        local.cliente.chat.assert_not_called()

    def test_status_nunca_fica_ativo_com_modelo_de_nuvem(self):
        local = self.provedor("gpt-oss:120b-cloud")
        # Mesmo que o `ollama list` mostrasse o modelo, ele não é "ativo".
        local.cliente_status.list.return_value = SimpleNamespace(
            models=[SimpleNamespace(model="gpt-oss:120b-cloud")]
        )

        status = local.status()

        self.assertFalse(status["ativo"])
        self.assertIn("nuvem", status["motivo"])
        self.assertEqual(status["modelo"], "gpt-oss:120b-cloud")

    def test_modelo_local_normal_ainda_responde(self):
        local = self.provedor("qwen3:1.7b")
        local.cliente.chat.return_value = {"message": {"content": "Oi."}}

        self.assertEqual(local.gerar_resposta("oi"), "Oi.")
        local.cliente.chat.assert_called_once()


class TestComandoUsarModeloComNuvem(unittest.TestCase):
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

    def test_comando_recusa_com_mensagem_clara_e_nada_muda(self):
        memoria, engine, local, _, saida = self.executar_main(
            ["usar modelo gpt-oss:120b-cloud", "sair"],
        )

        self.assertIn("Modelo recusado: 'gpt-oss:120b-cloud'", saida)
        self.assertIn("Nada foi alterado", saida)
        self.assertNotIn("✓ Modelo:", saida)
        self.assertNotIn("Nome de modelo inválido", saida)
        self.assertEqual(local.modelo, MODELO_PADRAO)
        self.assertEqual(memoria.mensagens, [])

    def test_comando_recusa_em_maiusculas_tambem(self):
        # Maiúsculas seriam "nome inválido"; a recusa por nuvem vem antes e
        # explica o motivo real.
        *_, local, _, saida = self.executar_main(
            ["usar modelo GPT-OSS:120B-CLOUD", "sair"],
        )

        self.assertIn("Modelo recusado", saida)
        self.assertEqual(local.modelo, MODELO_PADRAO)

    def test_recusa_a_partir_da_nuvem_nao_volta_para_o_local(self):
        _, engine, _, _, saida = self.executar_main(
            ["usar nuvem", "usar modelo gpt-oss:120b-cloud", "sair"],
        )

        self.assertIn("Modelo recusado", saida)
        self.assertEqual(engine.provedor_atual, "ollama_nuvem")

    def test_pergunta_depois_da_recusa_vai_ao_modelo_local_normal(self):
        _, _, local, nuvem, _ = self.executar_main(
            ["usar modelo gpt-oss:120b-cloud", "Como funciona um átomo por dentro?", "sair"],
        )

        local.cliente.chat.assert_called_once()
        self.assertEqual(
            local.cliente.chat.call_args.kwargs["model"], MODELO_PADRAO
        )
        nuvem.gerar_resposta.assert_not_called()

    def test_modelo_local_valido_continua_aceito(self):
        *_, local, _, saida = self.executar_main(
            ["usar modelo gemma3:1b", "sair"],
        )

        self.assertEqual(local.modelo, "gemma3:1b")
        self.assertIn("com o modelo gemma3:1b", saida)

    def test_analisar_com_modelo_de_nuvem_nao_envia_nada_regressao(self):
        # O `analisar` usa a mesma função: um modelo "-cloud" posto direto
        # no provedor (sem passar pelo `usar modelo`) não recebe a fonte.
        memoria = MemoriaFake()
        engine, local, _ = criar_engine()
        local.modelo = "gpt-oss:120b-cloud"
        local.cliente_status.list.side_effect = None
        local.cliente_status.list.return_value = SimpleNamespace(models=[])
        with (
            patch.object(main, "Memory", return_value=memoria),
            patch.object(main, "AIEngine", return_value=engine),
            patch.object(
                main,
                "carregar_fatos",
                return_value={"usuario": {}, "quantum": {"nome": "QUANTUM"}},
            ),
            patch("builtins.input", side_effect=["analisar", "sair"]),
            patch("builtins.print"),
        ):
            main.main()

        local.cliente.chat.assert_not_called()


class TestScriptsDeAvaliacaoRecusamModeloDeNuvem(unittest.TestCase):
    def test_avaliar_roteiro_recusa_sem_criar_engine_nem_pedir_nada(self):
        criar = Mock()
        with tempfile.TemporaryDirectory() as pasta:
            for nome in ("gpt-oss:120b-cloud", "x:1b-CLOUD"):
                with self.subTest(nome=nome):
                    with self.assertRaises(avaliar_roteiro.ErroAvaliacao) as erro:
                        avaliar_roteiro.executar_roteiro(
                            nome, ["Oi."],
                            pasta_saida=os.path.join(pasta, "avaliacoes"),
                            criar_engine=criar,
                            eco=lambda *a, **k: None,
                        )
                    self.assertIn("cloud", str(erro.exception))
            self.assertFalse(os.path.exists(os.path.join(pasta, "avaliacoes")))
        criar.assert_not_called()

    def test_nomes_nuvem_e_groq_do_roteiro_nao_contam_como_cloud(self):
        # 'nuvem' e 'groq' são serviços do QUANTUM (outro domínio), não
        # modelos "-cloud" do Ollama local: seguem válidos.
        for nome in ("nuvem", "groq"):
            self.assertIn(nome, avaliar_roteiro.NUVENS)
            self.assertFalse(modelo_ollama_e_de_nuvem(nome))

    def test_avaliar_t21_continua_recusando(self):
        for nome in ("gpt-oss:120b-cloud", "my-cloud-model"):
            with self.subTest(nome=nome):
                with self.assertRaises(avaliar_t21.ErroAvaliacao):
                    avaliar_t21._validar_argumentos(nome, "ligado")

    def test_avaliar_t21_aceita_modelo_local_normal(self):
        # Não deve levantar erro.
        avaliar_t21._validar_argumentos("qwen3:1.7b", "ligado")
        self.assertTrue(nome_modelo_ollama_valido("qwen3:1.7b"))


if __name__ == "__main__":
    unittest.main()
