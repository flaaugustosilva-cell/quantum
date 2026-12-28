"""Rodada 001. O catálogo ajuda a descobrir comandos, sem executá-los."""

import unittest
from unittest.mock import patch

import botoes_janela as botoes
import comandos
import main
from tests import abrir_nucleo
from tests.test_t30a_nucleo import BaseT30a


def item_menu(comando):
    return next(item for _, itens in botoes.MENU for item in itens if item.comando == comando)


class TestGuia(unittest.TestCase):
    def test_todas_as_entradas_uma_vez_e_cada_uma_com_destino(self):
        secoes = comandos._secoes_ajuda()
        self.assertEqual(list(secoes), [nome for nome, _ in botoes.MENU] + ["Outros comandos"])
        itens = [(nome, descricao) for grupo in secoes.values() for nome, descricao, _ in grupo]
        self.assertCountEqual(itens, comandos.COMANDOS)
        self.assertEqual({n for n, _, _ in secoes["Outros comandos"]}, set(botoes.FORA_DO_MENU))
        texto = comandos.texto_ajuda()
        for nome, descricao in itens:
            self.assertEqual(texto.count(f"  {nome}: {descricao}"), 1)
        self.assertIn("ajuda buscar", texto)
        self.assertIn("raiz(144)", texto)

    def test_busca_por_comando_descricao_botao_e_secao(self):
        for termo, esperado in (
            ("som", "Meu PC → Conferir o som"),
            ("GuArDiÃo registro", "conferir auditoria:"),
            ("botões", "agir botoes:"),
            ("abri arqui bibli", "Abrir um arquivo da biblioteca"),
            ("corrigir rota", "IA rápida"),
            ("freio", "parar:"),
            ("calculadora", "sen(30 graus)"),
            ("ajustes", "pensar ligado:"),
        ):
            with self.subTest(termo=termo):
                self.assertIn(esperado, comandos.texto_ajuda(termo))
        self.assertNotIn("usar groq", comandos.texto_ajuda("som"))
        self.assertEqual(comandos.texto_ajuda("áudio"), comandos.texto_ajuda("AUDIO"))

    def test_ajuda_separa_acao_unica_de_tarefa_na_tela(self):
        ajuda = comandos.texto_ajuda("agir")
        self.assertIn("uma ação por vez, com captura da janela", ajuda)
        self.assertIn("vários passos com os nomes dos botões", ajuda)
        self.assertIn("Mexer na tela → 2. Pedir uma tarefa", ajuda)

    def test_busca_sem_correspondencia_sem_eco_e_com_limite(self):
        self.assertIn("Não encontrei", comandos.texto_ajuda("xyz987"))
        self.assertNotIn("xyz987", comandos.texto_ajuda("xyz987"))
        self.assertIn("Escreva", comandos.texto_ajuda("???"))
        self.assertIn("120", comandos.texto_ajuda("a" * 121))

    def test_menu_procura_sem_executar_e_freio_continua_imediato(self):
        busca = item_menu("ajuda buscar")
        self.assertEqual(botoes.montar(busca, "usar groq"), ("ajuda buscar usar groq", None))
        self.assertEqual(botoes.montar(busca, "sair"), ("ajuda buscar sair", None))
        for _, itens in botoes.MENU:
            for item in itens:
                if item.pergunta:
                    self.assertEqual(botoes.montar(item, " PARAR! "), ("parar", None))
                    if item != busca:
                        self.assertEqual(botoes.montar(item, "sair"), ("sair", None))

    def test_experiencia_sem_palavras_pede_correcao_no_menu(self):
        for texto in ("...", "! ?", "?"):
            linha, erro = botoes.montar(item_menu("buscar experiencia"), texto)
            self.assertIsNone(linha)
            self.assertIn("palavras", erro)


class TestComandosDiretos(BaseT30a):
    def setUp(self):
        super().setUp()
        self.canal = main.CanalColetor()
        self.nucleo = abrir_nucleo(self.canal)

    def test_ajuda_nao_vira_acao_envio_historico_ou_treino(self):
        n = self.nucleo
        n.planejador_ligado = n.guardar_pedidos = True
        antes = n.engine.provedor_atual
        with (
            patch.object(n, "_guardar_pedido_teia") as coleta,
            patch.object(n, "_guardar_frase_usuario_sessao") as contexto,
            patch.object(n.memoria, "adicionar") as gravar,
            patch.object(n.portao, "propor") as propor,
            patch.object(n, "_tentar_plano") as plano,
            patch.object(n.orquestrador, "executar") as conversar,
            patch.object(main, "identificar_proposta") as sugerir,
        ):
            for entrada in ("Ajuda!", "VERSÃO.", "ajuda buscar usar groq", "ajuda buscar sair",
                            "ajuda buscar criar nota", "ajuda buscar teia pedidos apagar tudo",
                            "ajuda buscar parar", "AJUDA  BUSCAR  som?", "ajuda buscar xyz987"):
                self.assertTrue(n.processar(entrada), entrada)
            for chamada in (coleta, contexto, gravar, propor, plano, conversar, sugerir):
                chamada.assert_not_called()
        self.assertEqual(n.engine.provedor_atual, antes)
        self.assertFalse(n.portao.freio_acionado)
        self.assertEqual(self.canal.perguntas, [])
        self.assertEqual(self.tentativas_de_rede, [])
        self.assertIn("Meu PC → Conferir o som", self.canal.texto())
        self.assertNotIn("xyz987", self.canal.texto())

    def test_experiencia_incompleta_continua_local(self):
        with (
            patch.object(main, "identificar_proposta") as proposta,
            patch.object(main.experiencias, "buscar_experiencias", return_value=[]) as buscar,
            patch.object(self.nucleo, "_guardar_pedido_teia") as coleta,
        ):
            for texto in ("buscar experiência", "buscar experiencia ???", "buscar experiencia ! ?",
                      "buscar  EXPERIÊNCIA ..."):
                self.assertTrue(self.nucleo.processar(texto))
            self.assertIn("Use buscar experiencia", self.canal.texto())
            buscar.assert_not_called()
            self.assertTrue(self.nucleo.processar("buscar experiência Óptica!"))
            buscar.assert_called_once_with("optica")
            proposta.assert_not_called()
            coleta.assert_not_called()

    def test_mesma_porta_para_leituras_e_apelidos(self):
        n = self.nucleo
        with patch.object(main, "mostrar_estado_audio") as audio, \
                patch.object(main, "mostrar_estado_sistema") as sistema:
            for texto in ("audio", "audio status", "diagnostico audio", "audio explicar",
                          "diagnostico audio explicar"):
                self.assertTrue(n.processar(texto))
                audio.assert_called_with(n.portao, engine=n.engine, explicar=texto.endswith("explicar"))
            self.assertEqual(audio.call_count, 5)
            self.assertTrue(n.processar("SISTEMA"))
            sistema.assert_called_once_with(n.portao)

    def test_limites_de_palavra_e_interrogacao_nao_disparam_comandos(self):
        for texto in ("ajuda buscaram", "ajuda com física", "versão?", "sistema solar", "telas",
                      "parar de estudar?", "usar groq?", "agir?", "desfazer isso?", "artigos são fontes?"):
            with self.subTest(texto=texto):
                self.assertFalse(self.nucleo._despachar_comando(texto))

    def test_argumentos_originais_e_confirmacao_antes_do_executor(self):
        n = self.nucleo
        with (
            patch.object(n, "_fonte_cientifica_com_confirmacao") as confirmar,
            patch.object(n, "_executar_fonte_cientifica") as executar,
            patch.object(n, "_executar_leitura_pagina") as ler,
            patch.object(n, "_comando_desfazer") as desfazer,
            patch.object(n, "_guardar_pedido_teia") as coleta,
        ):
            self.assertTrue(n.processar("Wikipédia Óptica em São Luís"))
            confirmar.assert_called_once_with("Wikipédia", "Óptica em São Luís")
            executar.assert_not_called()
            self.assertTrue(n.processar("ler https://example.org/Texto?A=b"))
            ler.assert_called_once_with("https://example.org/Texto?A=b")
            self.assertTrue(n.processar("desfazer Ab12"))
            desfazer.assert_called_once_with("Ab12")
            coleta.assert_not_called()
