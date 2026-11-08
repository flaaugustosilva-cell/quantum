"""Lentidão do modo local, ajuste (b): comando `pensar ligado/desligado`.

O Flavio escolhe velocidade ou qualidade na hora. Vale só para o chat do modelo
local e só nesta sessão (ao reabrir, volta ao padrão `OLLAMA_PENSAR`). Não
mexe na análise de fontes (`OLLAMA_PENSAR_ANALISE`), na nuvem, na memória nem
na privacidade. Sem rede e sem Ollama.
"""

import unittest
from unittest.mock import Mock, patch

import ai_engine
import comandos
import main
from ai_engine import OllamaProvider
from tests.test_main_calculator import MemoriaFake
from tests.test_usar_modelo import criar_engine


def provedor_simulado():
    prov = OllamaProvider.__new__(OllamaProvider)
    prov.cliente = Mock()
    prov.cliente.chat.return_value = {"message": {"content": "ok"}}
    prov.cliente_status = Mock()
    return prov


def think_enviado(prov):
    return prov.cliente.chat.call_args.kwargs["think"]


class TestProvedorLocal(unittest.TestCase):
    def test_sem_escolha_usa_o_padrao_da_configuracao(self):
        # 16/10 (4g): o modelo padrão gemma4:e2b tem pensamento desligado na tabela.
        prov = provedor_simulado()
        self.assertIs(prov.pensar, False)
        prov.gerar_resposta("oi")
        self.assertIs(think_enviado(prov), False)

    def test_desligar_envia_think_false(self):
        prov = provedor_simulado()
        prov.definir_pensar(False)
        prov.gerar_resposta("oi")
        self.assertIs(think_enviado(prov), False)

    def test_ligar_de_novo_envia_think_true(self):
        prov = provedor_simulado()
        prov.definir_pensar(False)
        prov.definir_pensar(True)
        prov.gerar_resposta("oi")
        self.assertIs(think_enviado(prov), True)

    def test_a_escolha_da_sessao_vence_a_configuracao(self):
        prov = provedor_simulado()
        with patch.object(ai_engine, "OLLAMA_PENSAR", False):
            prov.definir_pensar(True)
            prov.gerar_resposta("oi")
        self.assertIs(think_enviado(prov), True)

    def test_sem_escolha_a_configuracao_continua_valendo(self):
        # Modelo fora da tabela por modelo: vale OLLAMA_PENSAR.
        prov = provedor_simulado()
        prov.modelo = "modelo-fora-da-tabela"
        with patch.object(ai_engine, "OLLAMA_PENSAR", False):
            prov.gerar_resposta("oi")
        self.assertIs(think_enviado(prov), False)

    def test_escolha_vale_so_para_aquela_instancia(self):
        a, b = provedor_simulado(), provedor_simulado()
        a.definir_pensar(True)
        self.assertIs(b.pensar, False)
        # O padrão da classe não muda: ao reabrir o QUANTUM, volta ao padrão.
        self.assertIsNone(OllamaProvider._pensar_sessao)
        self.assertIs(ai_engine.OLLAMA_PENSAR, True)

    def test_a_analise_de_fontes_nao_muda(self):
        prov = provedor_simulado()
        prov.modelo = "qwen3:1.7b"
        prov.definir_pensar(True)
        prov.gerar_analise("prompt")
        self.assertIs(think_enviado(prov), ai_engine.OLLAMA_PENSAR_ANALISE)
        prov.definir_pensar(False)
        prov.gerar_analise("prompt")
        self.assertIs(think_enviado(prov), ai_engine.OLLAMA_PENSAR_ANALISE)

    def test_status_mostra_a_escolha_atual(self):
        prov = provedor_simulado()
        prov.cliente_status.list.side_effect = ConnectionError("sem Ollama")
        self.assertIs(prov.status()["pensamento"], False)
        prov.definir_pensar(True)
        self.assertIs(prov.status()["pensamento"], True)
        prov.definir_pensar(False)
        self.assertIs(prov.status()["pensamento"], False)


class TestEngine(unittest.TestCase):
    def test_desligar_afeta_so_o_local(self):
        engine, local, nuvem = criar_engine(provedor_atual="ollama_nuvem")
        engine.definir_pensamento_local(False)
        self.assertIs(local.pensar, False)
        # Não troca de modo nem de modelo e não chama a nuvem.
        self.assertEqual(engine.provedor_atual, "ollama_nuvem")
        self.assertEqual(local.modelo, OllamaProvider.modelo)
        nuvem.gerar_resposta.assert_not_called()
        nuvem.definir_pensar.assert_not_called()

    def test_status_do_engine_reflete_a_escolha(self):
        engine, _, _ = criar_engine()
        engine.definir_pensamento_local(False)
        self.assertIs(engine.status()["pensamento"], False)
        engine.definir_pensamento_local(True)
        self.assertIs(engine.status()["pensamento"], True)


class TestComandosListados(unittest.TestCase):
    def test_os_dois_comandos_estao_na_lista_unica(self):
        lista = {comando for comando, _ in comandos.COMANDOS}
        self.assertIn("pensar ligado", lista)
        self.assertIn("pensar desligado", lista)


class TestComandoNoMain(unittest.TestCase):
    def executar(self, entradas, provedor_atual="local"):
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
            patch("builtins.input", side_effect=[*entradas, "sair"]),
            patch("builtins.print") as imprimir,
        ):
            main.main()
        saida = "\n".join(
            " ".join(str(arg) for arg in chamada.args)
            for chamada in imprimir.call_args_list
        )
        return memoria, engine, local, nuvem, saida

    def test_desligar_confirma_e_nao_vira_pergunta(self):
        memoria, _, local, nuvem, saida = self.executar(["pensar desligado"])
        self.assertIn("o pensamento do modelo local está desligado", saida)
        self.assertIs(local.pensar, False)
        local.cliente.chat.assert_not_called()
        nuvem.gerar_resposta.assert_not_called()
        # Comando não é conversa: nada vai para o histórico.
        self.assertEqual(memoria.mensagens, [])

    def test_ligar_confirma_e_nao_vira_pergunta(self):
        memoria, _, local, _, saida = self.executar(
            ["pensar desligado", "pensar ligado"]
        )
        self.assertIn("o pensamento do modelo local está ligado", saida)
        self.assertIs(local.pensar, True)
        local.cliente.chat.assert_not_called()
        self.assertEqual(memoria.mensagens, [])

    def test_a_proxima_pergunta_usa_o_pensamento_escolhido(self):
        _, _, local, _, _ = self.executar(
            ["pensar desligado", "O que é um átomo?"]
        )
        local.cliente.chat.assert_called_once()
        self.assertIs(think_enviado(local), False)

    def test_ligar_de_novo_volta_a_pensar_na_pergunta_seguinte(self):
        _, _, local, _, _ = self.executar(
            [
                "pensar desligado", "O que é um átomo?",
                "pensar ligado", "O que é um elétron?",
            ]
        )
        pensamentos = [
            chamada.kwargs["think"] for chamada in local.cliente.chat.call_args_list
        ]
        self.assertEqual(pensamentos, [False, True])

    def test_variacoes_de_digitacao_nao_viram_pergunta(self):
        for texto in (
            "pensar  desligado", "pensar desligado.", "PENSAR Desligado!",
            "pensar desligada", "Pensar desligado ",
        ):
            with self.subTest(texto=texto):
                memoria, _, local, _, saida = self.executar([texto])
                self.assertIs(local.pensar, False)
                self.assertIn("o pensamento do modelo local está desligado", saida)
                local.cliente.chat.assert_not_called()
                self.assertEqual(memoria.mensagens, [])

    def test_pergunta_que_comeca_com_pensar_continua_sendo_pergunta(self):
        for texto in (
            "pensar em química ajuda a estudar?",
            "pensar desligado é um bom nome para um comando?",
            "pensar sobre física é útil",
        ):
            with self.subTest(texto=texto):
                _, _, local, _, saida = self.executar([texto])
                self.assertIsNone(local._pensar_sessao)
                self.assertIs(local.pensar, False)
                self.assertNotIn("o pensamento do modelo local", saida)
                local.cliente.chat.assert_called_once()

    def test_em_modo_nuvem_avisa_que_nada_muda_agora(self):
        _, engine, local, nuvem, saida = self.executar(
            ["pensar desligado"], provedor_atual="ollama_nuvem"
        )
        self.assertIs(local.pensar, False)
        self.assertEqual(engine.provedor_atual, "ollama_nuvem")
        self.assertIn("Como agora não estou no modo local", saida)
        nuvem.gerar_resposta.assert_not_called()

    def test_em_modo_local_nao_mostra_o_aviso_de_nuvem(self):
        *_, saida = self.executar(["pensar desligado"])
        self.assertNotIn("Como agora não estou no modo local", saida)

    def test_status_mostra_o_pensamento_escolhido(self):
        *_, saida = self.executar(["pensar desligado", "status"])
        self.assertIn("Pensamento: desligado", saida)

    def test_a_escolha_nao_vai_a_memoria_nem_a_nuvem(self):
        memoria, _, local, nuvem, _ = self.executar(
            ["pensar desligado", "pensar ligado"]
        )
        self.assertEqual(memoria.mensagens, [])
        local.cliente.chat.assert_not_called()
        nuvem.gerar_resposta.assert_not_called()
        nuvem.gerar_verificacao.assert_not_called()


if __name__ == "__main__":
    unittest.main()
