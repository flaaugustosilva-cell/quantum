"""Modo de ensino e nome verdadeiro do modelo. Sem rede e sem modelo."""

import json
import os
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import ensino
import main
from papeis_conversa import montar_mensagens
from proposta_comando import identificar_proposta
from tests import abrir_nucleo

VAZIA = SimpleNamespace(mensagens=[])


class TestFrases(unittest.TestCase):
    def test_pergunta_sobre_o_modelo_e_do_sistema(self):
        for frase in (
            "Qual o modelo de linguagem que responde aqui?", "Qual modelo está me respondendo?",
            "qual é o modelo que está respondendo agora?", "Qual modelo você é?", "Que modelo você usa?",
            "Qual modelo de IA você está usando?", "Qual é o seu modelo atual?", "Qual IA responde aqui?",
            "Você é o GPT-4?", "você é o ChatGPT?", "Você usa Gemini?", "Você é o GPT-4o?", "Você é o GPT-4 Turbo?", "Qual é o seu modelo?", "Quantum é o Claude?", "Qual modelo está ativo?",
            "Qual o nome do modelo que responde aqui?",
        ):
            with self.subTest(frase=frase):
                proposta = identificar_proposta(frase)
                self.assertIsNotNone(proposta)
                self.assertEqual((proposta.comando, proposta.argumento), ("status", "modelo"))

    def test_conversa_sobre_modelos_nao_vira_consulta(self):
        for frase in (
            "O que é um modelo de linguagem?", "Qual modelo de carro você recomenda?", "Qual é o modelo atômico de Bohr?",
            "Qual modelo?", "Qual modelo de linguagem é melhor para programar?", "Você é o professor?", "Aqui é o Claude", "Qual é o seu modelo de carro?",
            "Você conhece o GPT-4?", "O GPT-4 é um modelo?", "Qual modelo responde melhor em português?",
        ):
            with self.subTest(frase=frase):
                self.assertIsNone(identificar_proposta(frase))

    def test_liga_e_desliga_so_com_frase_clara(self):
        for frase in ("ensinar ligado", "Ensinar ligado."):
            self.assertIs(ensino.interpretar_comando(frase), True)
        for frase in ("ensinar desligado", "Fim da aula!", "pare de ensinar", "Encerrar a aula", "chega de aula", "Acabou a aula", "pode parar a aula"):
            self.assertIs(ensino.interpretar_comando(frase, True), False, frase)
        self.assertIs(ensino.interpretar_comando("ensinar desligado"), False)
        self.assertIsNone(ensino.interpretar_comando("fim da aula"))
        for frase in ("ensinar", "o fim da aula foi bom", "como ensinar ligado ao tema?", "Para a aula.", "", None):
            self.assertIsNone(ensino.interpretar_comando(frase, True), frase)

    def test_pedido_de_aula(self):
        for frase in ("Me ensine frações", "me ensina o que é energia?", "Quero aprender física",
                      "Você pode me ensinar química?", "Quantum, vamos estudar matemática", "Me dá uma aula de biologia"):
            self.assertTrue(ensino.eh_pedido_de_aula(frase), frase)
        for frase in ("O que é energia?", "Como se ensina frações?", "Meu filho quer aprender inglês",
                      "não me ensine", "me ensinaram errado", None,
                      "Quero aprender sobre buracos negros, pesquise artigos sobre isso"):
            self.assertFalse(ensino.eh_pedido_de_aula(frase), frase)


class TestContexto(unittest.TestCase):
    def montar(self, **extra):
        return main.preparar_contexto("Oi", {}, VAZIA, provedor="local", **extra)

    def test_desligado_nada_muda_e_ligado_so_soma_o_bloco(self):
        ligado = self.montar(ensino_ligado=True)
        self.assertNotIn("MODO DE ENSINO", self.montar())
        self.assertEqual(ligado.replace(ensino.BLOCO_ENSINO, ""), self.montar())
        self.assertTrue(ligado.startswith(main.SYSTEM_PROMPT + "\n\n"))

    def test_bloco_vai_nas_regras_da_conversa_com_papeis(self):
        mensagens = montar_mensagens(self.montar(ensino_ligado=True))
        self.assertEqual([m["role"] for m in mensagens], ["system", "user"])
        self.assertIn(ensino.BLOCO_ENSINO.strip(), mensagens[0]["content"])
        self.assertEqual(mensagens[1]["content"], "Oi")


class TestNucleo(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(pasta.name)
        os.makedirs(os.path.dirname(main.FACTS_FILE), exist_ok=True)
        with open(main.FACTS_FILE, "w", encoding="utf-8") as arquivo:
            json.dump({"usuario": {}, "quantum": {"nome": "QUANTUM"}}, arquivo)
        self.canal = main.CanalColetor()
        self.nucleo = abrir_nucleo(self.canal)
        self.gerar = MagicMock(return_value="Resposta.")
        remendo = patch.object(self.nucleo.engine, "gerar_resposta", self.gerar)
        remendo.start()
        self.addCleanup(remendo.stop)

    def contexto(self):
        return self.gerar.call_args.args[0]

    def test_nome_do_modelo_sem_chamar_modelo(self):
        with patch.object(self.nucleo.engine, "status", return_value={
            "provedor": "Ollama", "modelo": "gemma4:e2b", "ativo": True, "motivo": "ok",
        }):
            self.nucleo.processar("Qual o modelo de linguagem que responde aqui?")
        self.gerar.assert_not_called()
        self.assertIn("Quem responde aqui é o modelo gemma4:e2b", self.canal.texto())
        self.assertIn("pode responder o gemma3:1b", self.canal.texto())

    def dizer(self, modelo):
        self.canal = main.CanalColetor()
        self.nucleo.canal = self.canal
        with patch.object(self.nucleo.engine, "status", return_value={
            "provedor": "Ollama", "modelo": modelo, "ativo": True, "motivo": "ok",
        }):
            self.nucleo.processar("Qual modelo responde aqui?")
        return self.canal.texto()

    def test_nome_e_o_de_quem_vai_responder_e_nao_o_ultimo_usado(self):
        for ultimo in ("qwen3:4b", "gemma3:1b"):
            self.assertIn("é o modelo gemma4:e2b", self.dizer(ultimo))
        self.nucleo.planejador_ligado = True
        self.assertNotIn("gemma3:1b", self.dizer("gemma3:1b"))
        self.nucleo.planejador_ligado = False
        self.nucleo.ensino_ligado = True
        self.assertNotIn("gemma3:1b", self.dizer("gemma3:1b"))
        self.nucleo.modelo_local_fixo = True
        self.assertIn("é o modelo qwen3:4b", self.dizer("qwen3:4b"))

    def test_ensina_mais_chega_ao_modelo(self):
        self.nucleo.processar("Ensina mais")
        self.gerar.assert_called_once()

    def test_pedido_liga_e_ja_responde_como_aula(self):
        self.assertFalse(self.nucleo.ensino_ligado)
        self.nucleo.processar("O que é energia?")
        self.assertNotIn("MODO DE ENSINO", self.contexto())
        self.nucleo.processar("Me ensine frações")
        self.assertIn(ensino.BLOCO_ENSINO, self.contexto())
        self.nucleo.processar("Já conheço um pouco")
        self.assertIn(ensino.BLOCO_ENSINO, self.contexto())
        self.nucleo.processar("fim da aula")
        self.assertEqual(self.gerar.call_count, 3)
        self.nucleo.processar("O que é calor?")
        self.assertNotIn("MODO DE ENSINO", self.contexto())

    def test_na_aula_fica_no_modelo_inteligente_e_nao_sobe(self):
        self.nucleo.processar("ensinar ligado")
        self.nucleo.estado_automatico.ligado = True
        for porta in (main.PORTA_LOCAL_RAPIDO, main.PORTA_NUVEM):
            with self.subTest(porta=porta), patch.object(main, "decidir_rota", return_value=(porta, "teste")), \
                    patch.object(self.nucleo.portao, "propor") as propor, \
                    patch.object(main.registro_rotas, "montar_evento_desfecho") as registro:
                self.nucleo.processar("Explique de novo a ideia principal")
            propor.assert_not_called()
            registro.assert_not_called()
            self.assertEqual(self.nucleo.estado_automatico.ultimo_modelo_local, main.MODELO_LOCAL_INTELIGENTE)
            self.assertIn("modo de ensino", self.canal.texto())

    def test_na_aula_a_resposta_do_aluno_nao_vai_ao_planejador(self):
        self.nucleo.planejador_ligado = True
        with patch.object(self.nucleo, "_tentar_plano", return_value=True) as plano:
            self.nucleo.processar("Me ensine frações")
            plano.assert_not_called()
            self.nucleo.processar("ensinar desligado")
            self.nucleo.processar("O que é energia?")
            plano.assert_called_once()

    def test_resposta_de_aluno_curta_chega_ao_modelo(self):
        self.nucleo.processar("ensinar ligado")
        for resposta in ("12", "sim", "não sei", "acho que é 3/4"):
            self.gerar.reset_mock()
            self.nucleo.processar(resposta)
            self.assertEqual(self.gerar.call_count, 1, resposta)


if __name__ == "__main__":
    unittest.main()
