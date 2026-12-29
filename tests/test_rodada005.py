"""Rodada 005. Núcleo, rede e entradas fictícias."""
import ast
from pathlib import Path
import queue
import sys
import threading
import unittest
from unittest.mock import Mock, patch

import ai_engine
import janela
import main
from proposta_comando import pergunta_de_fato_atual
from tests import test_t30_janela as tk_base, test_t30f2_aprovacao as f2


class TestAbertura(unittest.TestCase):
    def test_sdk_nao_importado_no_topo(self):
        arvore = ast.parse(Path(ai_engine.__file__).read_text(encoding="utf-8"))
        for no in arvore.body:
            if isinstance(no, ast.Import):
                self.assertNotIn("ollama", [item.name for item in no.names])
            if isinstance(no, ast.ImportFrom):
                self.assertNotEqual(no.module, "ollama")

    def test_sdk_ausente_nao_quebra_abertura_nem_expoe_detalhes(self):
        with patch.dict(sys.modules, {"ollama": None}), patch.object(ai_engine, "ollama", ai_engine._Ollama()):
            motor = ai_engine.AIEngine()
            local = motor.obter_provedor()
            self.assertFalse(local.status()["ativo"])
            with self.assertRaisesRegex(ai_engine.ErroProvedor, "dependência do Ollama"):
                local.gerar_resposta("Teste sem serviço")
            with self.assertRaises(ai_engine.ErroProvedor):
                local.gerar_plano("Teste sem serviço")
            with self.assertRaises(ai_engine.ErroProvedor):
                motor.provedores["ollama_nuvem"]._chat()

    def test_clientes_separados_somente_no_primeiro_uso(self):
        with patch("ai_engine.ollama.Client", side_effect=lambda **kw: Mock()) as criar:
            motor = ai_engine.AIEngine()
            local = motor.obter_provedor()
            criar.assert_not_called()
            self.assertIs(local.cliente_status, local.cliente_status)
            criar.assert_called_once_with(host=ai_engine.OLLAMA_HOST_LOCAL,
                                          timeout=ai_engine.OLLAMA_STATUS_TIMEOUT, trust_env=False)
            self.assertIs(local.cliente, local.cliente)
            self.assertIsNot(local.cliente, local.cliente_status)
            self.assertEqual(criar.call_count, 2)
            criar.assert_called_with(host=ai_engine.OLLAMA_HOST_LOCAL,
                                     timeout=ai_engine.OLLAMA_TIMEOUT, trust_env=False)

    def test_sem_sondagem_para_mostrar_o_nome(self):
        with patch.object(ai_engine.AIEngine, "status", side_effect=AssertionError), \
                patch.object(main, "Memory"), patch.object(main, "carregar_fatos", return_value={}), \
                patch("ai_engine.ollama.Client") as criar:
            saida = queue.Queue()
            canal = janela.CanalJanela(saida, na_janela=True)
            main.Nucleo(canal)
            self.assertIn("Provedor inicial: Ollama", "".join(item[1] for item in saida.queue))
            criar.assert_not_called()

    def test_parar_antes_do_nucleo_e_fechar_durante_abertura(self):
        for parar in (True, False):
            abriu, liberar = threading.Event(), threading.Event()
            nucleo = Mock()
            def criar(canal):
                abriu.set()
                liberar.wait(5)
                return nucleo
            c = janela.Controlador(criar_nucleo=criar, perguntas_na_janela=True)
            c.iniciar()
            try:
                self.assertTrue(abriu.wait(5))
                self.assertFalse(c.enviar("audio"))
                if parar:
                    c.parar()
                c.encerrar()
            finally:
                liberar.set()
                c.aguardar_fim(5)
            self.assertFalse(c._fio.is_alive())
            if parar:
                nucleo.processar.assert_called_once_with("parar")
                nucleo.portao.acionar_freio.assert_called_once()
            else:
                nucleo.processar.assert_not_called()

    def test_teia_indisponivel_nao_interrompe_a_conversa(self):
        nucleo = main.Nucleo.__new__(main.Nucleo)
        with patch.object(main, "Sugestor", side_effect=RuntimeError), patch.object(main, "escrever") as saida:
            nucleo._mostrar_sugestao_teia("Qual é a área de um triângulo?")
            saida.assert_not_called()

    def test_desligar_libera_sugestor_sem_alterar_coleta(self):
        nucleo = main.Nucleo.__new__(main.Nucleo)
        nucleo.guardar_pedidos = False
        nucleo.sugestor_teia = Mock()
        with patch.object(main, "escrever"), patch.object(main, "Sugestor") as criar:
            nucleo._ajustar_teia(False)
            self.assertIsNone(nucleo.sugestor_teia)
            nucleo._ajustar_teia(True)
            criar.assert_not_called()
            criar.return_value.sugerir.return_value = None
            nucleo._mostrar_sugestao_teia("Olá")
            criar.assert_called_once_with()
            self.assertFalse(nucleo.guardar_pedidos)

    def test_oito_perguntas_fixadas_antes_de_ler_a_prova(self):
        casos = ("Quem governa o Chile hoje?", "Quanto custa o euro agora?",
                 "Vai chover amanhã em Natal?", "Qual a versão mais recente do Rust?",
                 "Como se forma a chuva?", "O que é um preço de equilíbrio?",
                 "Sem pesquisar, quem preside o México hoje?", "Quanto vale hoje meu carro?")
        for i, frase in enumerate(casos):
            self.assertEqual(pergunta_de_fato_atual(frase), i < 4, frase)


@unittest.skipUnless(tk_base.tela_disponivel(), "sem Tk")
class TestHistorico(unittest.TestCase):
    ARMAR_MS = f2.TestJanelaTkDeVerdade.ARMAR_MS
    rodar = f2.TestJanelaTkDeVerdade.rodar
    botao_livre = f2.TestJanelaTkDeVerdade.botao_livre

    def test_resposta_comum_nao_volta_com_seta(self):
        def roteiro(w, ate, r):
            def pedir():
                w.campo.insert(0, "pedido")
                w.enviar.invoke()
                ate(lambda: w.pergunta() is not None, lambda: w.raiz.after(self.ARMAR_MS * 3, responder))

            def responder():
                w.campo.insert(0, "FICTICIO")
                w.enviar.invoke()
                ate(lambda: w.pergunta() is None and self.botao_livre(w) and "resposta" in r["caixa"], fim)

            def fim():
                w.andar_nos_pedidos(1)
                r["historico"] = (w.campo.get(), list(w.estado["pedidos"]))
                w.raiz.destroy()

            ate(lambda: self.botao_livre(w), pedir)

        resultado = self.rodar(roteiro, f2.NucleoPergunta)
        self.assertEqual(resultado["caixa"]["resposta"], "FICTICIO")
        self.assertEqual(resultado["historico"], ("pedido", ["pedido"]))
