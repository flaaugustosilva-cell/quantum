"""Perguntas de aula que a TEIA errou ou não soube: só com a permissão dele, só no PC, sem dado pessoal."""

import json
import os
from unittest.mock import patch

import botoes_janela
import main
import registro_erros_teia as re_teia
import registro_pedidos as rp
import fila_celular
from sugestao_frase import PROIBIDOS
from tests.test_registro_pedidos import ComNucleo

PERGUNTA = "O que é ceticismo?"
NAO_SABE = "O empirismo foi importante para a medicina?"


class TestErros(ComNucleo):
    def setUp(self):
        super().setUp()
        self.arquivo = os.path.join("dados", "quantum_casos_aulas.jsonl")

    def abrir(self):
        super().abrir()
        self.canal._respostas = ["nenhuma"] * 9  # depois de "não é isso", nenhum dos outros trechos serve

    def dizer(self, *frases):
        for frase in frases:
            self.nucleo.processar(frase)

    def test_nada_e_gravado_sem_permissao(self):
        self.dizer(PERGUNTA, "não é isso", NAO_SABE)
        self.assertFalse(os.path.exists(self.arquivo))
        self.assertEqual(self.canal.texto().count("posso anotar"), 1)

    def test_pode_anotar_grava_so_a_pergunta(self):
        self.dizer(PERGUNTA, "não é isso", "pode anotar")
        self.assertEqual(re_teia.anotados(), [(PERGUNTA, "errou")])
        with open(self.arquivo, encoding="utf-8") as arquivo:
            linhas = [json.loads(x) for x in arquivo]
        self.assertEqual(set(linhas[-1]), {"v", "quando", "texto", "motivo", "mostrou"})
        self.assertNotIn("Resposta secreta", json.dumps(linhas))
        self.modelo.assert_called_once()  # a pergunta original foi ao modelo; "pode anotar" não

    def test_nao_anote_vale_ao_reabrir(self):
        self.dizer(PERGUNTA, "não é isso", "Não anote.")
        self.abrir()
        self.dizer(PERGUNTA, "não é isso", NAO_SABE)
        self.assertEqual(re_teia.anotados(), [])
        self.assertNotIn("posso anotar", self.canal.texto())

    def test_sim_solto_nao_e_permissao(self):
        self.dizer(PERGUNTA, "não é isso", "sim")
        self.assertIsNone(self.nucleo.anotar_erros)
        self.assertEqual(re_teia.anotados(), [])

    def test_nao_pode_anotar_e_recusa(self):
        self.dizer(PERGUNTA, "não é isso", "não pode anotar")
        self.assertIs(self.nucleo.anotar_erros, False)

    def test_pode_anotar_sem_convite_vai_para_a_conversa(self):
        self.dizer("pode anotar")
        self.modelo.assert_called_once()
        self.assertFalse(os.path.exists(self.arquivo))

    def test_nao_soube_e_anotado_uma_vez(self):
        self.dizer("teia erros ligado", NAO_SABE, NAO_SABE, "O que é fotossíntese?", "bom dia")
        self.assertEqual(re_teia.anotados(), [(NAO_SABE, "não soube")])

    def test_nao_repete_a_resposta_errada_nem_ao_reabrir(self):
        self.dizer("teia erros ligado", PERGUNTA, "errou", "versao", PERGUNTA)
        self.assertEqual(self.canal.texto().count("Corrente que questiona"), 1)
        self.abrir()
        self.assertIn("anotando neste PC", self.canal.texto())
        self.dizer(PERGUNTA)
        self.assertNotIn("Corrente que questiona", self.canal.texto())
        self.dizer("teia erros apagar tudo", PERGUNTA)
        self.assertIn("Corrente que questiona", self.canal.texto())
        self.assertIs(re_teia.escolha(), True)

    def test_queixa_com_continuacao_segue_com_o_que_ele_escreveu(self):
        self.dizer("teia erros ligado", PERGUNTA, "não é isso, quero saber de cinema")
        self.assertEqual(re_teia.anotados(), [(PERGUNTA, "errou")])
        self.modelo.assert_called_once()
        self.assertIn("cinema", str(self.modelo.call_args))

    def test_queixa_so_vale_logo_depois_da_teia(self):
        self.dizer("teia erros ligado", PERGUNTA, "versao", "não é isso")
        self.assertEqual(re_teia.anotados(), [])

    def test_o_que_e_queixa(self):
        for frase in ("não é isso", "Não era isso.", "nao e isso", "errou", "Está errada!", "tá errado, teia", "resposta errada",
                      "não foi isso que eu perguntei", "não respondeu minha pergunta", "Não, não é isso"):
            self.assertTrue(main.NAO_ERA_ISSO.match(frase), frase)
        for frase in ("não é isso que Platão dizia?", "errou por quê?", "entendi", "não", "é isso", "errado é mentir", "não é isso?", "está errado?"):
            self.assertIsNone(main.NAO_ERA_ISSO.match(frase), frase)

    def test_dado_pessoal_fica_de_fora(self):
        self.dizer("teia erros ligado", "O Zenóbio Quimera entendeu o empirismo?")
        self.assertEqual(re_teia.anotados(), [])

    def test_pedido_do_celular_nao_entra(self):
        self.dizer("teia erros ligado")
        with main.usar_canal(self.canal):
            self.nucleo._processar_do_celular(NAO_SABE)
        self.assertEqual(re_teia.anotados(), [])

    def test_queixa_nao_mistura_celular_e_pc(self):
        self.dizer("teia erros ligado")
        with main.usar_canal(self.canal):
            self.nucleo._processar_do_celular(PERGUNTA)
        self.dizer("não é isso")
        self.dizer(PERGUNTA)
        self.nucleo._anterior_da_teia = self.nucleo._pergunta_da_teia
        with main.usar_canal(self.canal):
            self.nucleo._processar_do_celular("não é isso")
        self.assertEqual(re_teia.anotados(), [])

    def test_celular_e_modelo_nao_mexem_na_opcao(self):
        for comando in ("teia erros", "teia erros ligado", "teia, erros ligado", "teia: erros apagar tudo"):
            self.assertIsNone(fila_celular.pedido_valido(comando, PROIBIDOS), comando)

    def test_convite_so_vale_para_a_mensagem_seguinte(self):
        self.dizer(PERGUNTA, "não é isso", "bom dia", "pode anotar")
        self.assertIsNone(self.nucleo.anotar_erros)
        self.assertFalse(os.path.exists(self.arquivo))

    def test_pode_anotar_com_interrogacao_nao_e_permissao(self):
        self.dizer(PERGUNTA, "não é isso", "pode anotar?")
        self.assertFalse(os.path.exists(self.arquivo))

    def test_rotina_dele_nao_e_pergunta_de_aula(self):
        self.dizer("teia erros ligado", "Que horas é a aula da minha filha amanhã?", "Onde deixei meu caderno?",
                   "Qual a sua opinião sobre a revisão do carro?", "Onde é a aula de natação?")
        self.assertEqual(re_teia.anotados(), [])
        self.dizer("Qual o exemplo de conhecimento artístico do caderno?")
        self.assertEqual(len(re_teia.anotados()), 1)

    def test_reenvio_nao_repete_na_coleta(self):
        self.dizer("teia guardar ligado", PERGUNTA, "não é isso")
        self.assertEqual(rp.pedidos().count(PERGUNTA), 1)

    def test_mudar_so_a_pontuacao_nao_traz_a_resposta_errada(self):
        self.dizer(PERGUNTA, "não é isso", "versao", "o que é ceticismo")
        self.assertEqual(self.canal.texto().count("Corrente que questiona"), 1)

    def test_defeito_ao_reconhecer_nao_derruba(self):
        self.dizer("teia erros ligado")
        with patch.object(self.nucleo.aulas_teia, "da_aula", side_effect=RuntimeError("x")):
            self.dizer(NAO_SABE)
        self.modelo.assert_called_once()

    def test_ver_parar_e_apagar(self):
        self.dizer("teia erros ligado", NAO_SABE, "teia erros", "teia erros desligar", "O racionalismo morreu na medicina?")
        self.assertIn(f"  {NAO_SABE} (não soube)", self.canal.texto())
        self.assertEqual(len(re_teia.anotados()), 1)
        self.dizer("teia erros apagar tudo")
        self.assertEqual(re_teia.anotados(), [])
        self.assertIs(re_teia.escolha(), False)
        self.modelo.reset_mock()
        self.dizer("Teia  Erros lista")
        self.modelo.assert_not_called()

    def test_apagar_antes_de_escolher_nao_vira_recusa(self):
        self.dizer("teia erros apagar tudo")
        self.assertIsNone(re_teia.escolha())

    def test_falha_do_disco_avisa_uma_vez_e_a_conversa_segue(self):
        self.dizer("teia erros ligado")
        with patch.object(rp, "_gravar", return_value=rp.FALHOU):
            self.dizer(NAO_SABE, "O racionalismo morreu na medicina?")
        self.assertEqual(self.canal.texto().count("não consegui anotar"), 1)
        self.assertEqual(self.modelo.call_count, 2)

    def test_defeito_na_leitura_nao_impede_de_abrir_nem_liga(self):
        with patch.object(re_teia, "escolha", side_effect=RuntimeError("x")):
            self.abrir()
        self.assertIs(self.nucleo.anotar_erros, False)

    def test_nao_mistura_com_os_pedidos(self):
        self.dizer("teia erros ligado", NAO_SABE)
        self.assertEqual(rp.pedidos(), [])
        self.assertFalse(rp.esta_ligado())


class TestCorrecao(ComNucleo):
    """Depois de "não é isso", ele aponta o trecho certo numa lista (ideia aproveitada do PR 38)."""

    PERGUNTA = "Qual a diferença entre percepção e interpretação?"

    def corrigir(self, *respostas):
        self.nucleo.processar(self.PERGUNTA)
        self.canal._respostas = list(respostas)
        return self.nucleo.processar("não é isso")

    def test_escolhida_vira_a_resposta_e_fica_ao_reabrir(self):
        self.nucleo.processar("teia guardar ligado")
        self.corrigir("2")
        titulo = list(re_teia.certas().values())[0]
        self.assertEqual(titulo, "Ilusão")
        self.modelo.assert_not_called()
        self.nucleo.processar("teia erros")
        self.assertIn("o certo era: Ilusão", self.canal.texto())
        self.abrir()
        self.nucleo.processar(self.PERGUNTA.lower())
        self.assertIn(", Ilusão)", self.canal.texto())
        self.nucleo.processar("o que é percepção?")
        self.assertIn(", Percepção)", self.canal.texto())  # só a pergunta corrigida muda
        self.nucleo.processar("teia pedidos apagar tudo")
        self.assertEqual((re_teia.certas(), self.nucleo._certas_da_teia), ({}, {}))

    def test_jeitos_de_escolher(self):
        for resposta in ("2.", "2!", "opção 2", "a 2", "2)"):
            with self.subTest(resposta=resposta):
                self.abrir()
                self.corrigir(resposta)
                self.assertEqual(list(self.nucleo._certas_da_teia.values()), ["Ilusão"])

    def test_cancelar_nao_manda_nada_ao_modelo(self):
        self.corrigir()  # sem resposta: a janela fechou, o prazo venceu ou ele clicou em Parar
        self.modelo.assert_not_called()
        self.assertIn("correção cancelada", self.canal.texto())

    def test_parar_no_lugar_do_numero_aciona_o_freio(self):
        self.corrigir("parar")
        self.modelo.assert_not_called()
        self.assertEqual(self.nucleo._certas_da_teia, {})

    def test_filtro_nao_grava_e_a_tela_nao_promete(self):
        self.nucleo.processar("teia guardar ligado")
        with patch.object(rp, "pode_guardar", return_value=False):
            self.corrigir("1")
        self.assertEqual(re_teia.certas(), {})
        self.assertIn("nesta sessão", self.canal.texto())

    def test_queixa_com_anotar_desligado_avisa_que_volta(self):
        self.nucleo.processar("teia guardar ligado")
        self.corrigir("2")
        self.nucleo.processar("teia guardar desligado")
        self.abrir()
        self.corrigir("nenhuma")
        self.assertIn("pode voltar quando você reabrir", self.canal.texto())

    def test_a_recusada_nao_e_oferecida_de_novo(self):
        self.corrigir("2")
        self.canal._respostas = ["nenhuma"]
        self.nucleo.processar("não é isso")
        ultima = self.canal.texto().rsplit("Era uma destas?", 1)[1]
        self.assertNotIn(". Ilusão:", ultima)
        self.assertNotIn(". Percepção:", ultima)

    def test_a_mesma_pergunta_conta_uma_vez(self):
        self.nucleo.processar("teia guardar ligado")
        self.corrigir("1")
        self.assertEqual(len(re_teia.anotados()), 1)

    def test_defeito_na_lista_segue_para_o_modelo(self):
        with patch.object(self.nucleo.aulas_teia, "outras", side_effect=RuntimeError("x")):
            self.corrigir()
        self.modelo.assert_called_once()

    def test_nenhuma_passa_para_o_modelo(self):
        for resposta in ("nenhuma", "", "9", "nenhuma delas", "não, nenhuma dessas", "não é isso"):
            with self.subTest(resposta=resposta):
                self.abrir()
                self.corrigir(resposta)
                self.modelo.assert_called_once()
                self.assertEqual(self.nucleo._certas_da_teia, {})

    def test_sem_permissao_vale_so_na_sessao(self):
        self.corrigir("1")
        self.assertIn("nesta sessão", self.canal.texto())
        self.assertEqual(re_teia.anotados(), [])
        self.nucleo.processar("pode anotar")
        self.assertEqual(len(re_teia.certas()), 1)

    def test_outra_frase_no_lugar_do_numero_e_atendida(self):
        self.corrigir("versao")
        self.modelo.assert_not_called()
        self.assertEqual(self.nucleo._certas_da_teia, {})
        self.abrir()
        self.assertFalse(self.corrigir("sair"))

    def test_queixa_nova_desfaz_a_correcao(self):
        self.nucleo.processar("teia guardar ligado")
        self.corrigir("2")
        self.nucleo.processar("versao")
        self.corrigir("nenhuma")
        self.assertEqual((re_teia.certas(), self.nucleo._certas_da_teia), ({}, {}))

    def test_trecho_que_saiu_da_aula_passa_para_o_modelo(self):
        self.nucleo.processar("teia guardar ligado")
        self.corrigir("1")
        self.nucleo._certas_da_teia = {q: "Título que não existe" for q in self.nucleo._certas_da_teia}
        self.nucleo.processar("versao")
        self.nucleo.processar(self.PERGUNTA)
        self.modelo.assert_called_once()

    def test_pedido_do_celular_nao_pergunta(self):
        self.nucleo._pedido_do_celular = True
        self.assertIsNone(self.nucleo._corrigir_com_outra(self.PERGUNTA, "x"))
        self.assertEqual(self.canal.perguntas, [])

    def test_perguntas_tem_botoes(self):
        for n, texto in enumerate(main.QUAL_ERA, 2):
            self.assertEqual(len(botoes_janela.respostas(texto)[1]), n)
