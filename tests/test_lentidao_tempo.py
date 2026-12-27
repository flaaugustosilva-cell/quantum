"""Lentidão do modo local, ajuste (a): 'Respondido em X s' depois de cada
resposta do modelo. Só mede e mostra; nada vai à memória, a modelo ou à nuvem.
"""

import os
import tempfile
import unittest
from unittest.mock import Mock, patch

import main
from tests import entradas_aprovando_envios
from ai_engine import ErroProvedor
from memory import Memory


class TestFormatarTempoResposta(unittest.TestCase):
    def test_uma_casa_decimal_com_virgula(self):
        self.assertEqual(
            main.formatar_tempo_resposta(47.34), "⏱ Respondido em 47,3 s."
        )

    def test_arredonda_para_uma_casa(self):
        self.assertEqual(
            main.formatar_tempo_resposta(24.96), "⏱ Respondido em 25,0 s."
        )

    def test_resposta_instantanea(self):
        self.assertEqual(main.formatar_tempo_resposta(0), "⏱ Respondido em 0,0 s.")

    def test_acima_de_um_minuto_continua_em_segundos(self):
        # Mesma unidade em todas as medições, para poder comparar.
        self.assertEqual(
            main.formatar_tempo_resposta(125.04), "⏱ Respondido em 125,0 s."
        )

    def test_valor_negativo_ou_invalido_nao_quebra(self):
        self.assertEqual(main.formatar_tempo_resposta(-3), "⏱ Respondido em 0,0 s.")
        self.assertEqual(main.formatar_tempo_resposta(None), "⏱ Respondido em 0,0 s.")
        self.assertEqual(main.formatar_tempo_resposta("x"), "⏱ Respondido em 0,0 s.")


def provedor_falso(nome, resposta="Resposta."):
    provedor = Mock()
    provedor.gerar_resposta.return_value = resposta
    provedor.status.return_value = {
        "ativo": True, "provedor": nome, "modelo": "m", "motivo": "Ok",
    }
    return provedor


class TestTempoNoMain(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.caminho = os.path.join(pasta.name, "memoria.jsonl")
        self.fatos = {"usuario": {}, "quantum": {"nome": "QUANTUM"}}
        self.local = provedor_falso("Ollama", "Resposta local.")
        self.nuvem = provedor_falso("Ollama Cloud", "Resposta da nuvem.")
        self.groq = provedor_falso("Groq", "Resposta do Groq.")
        self.engine = main.AIEngine.__new__(main.AIEngine)
        self.engine.provedores = {
            "local": self.local,
            "ollama_nuvem": self.nuvem,
            "groq": self.groq,
        }
        self.engine.provedor_atual = "local"
        self.saidas = []

    def rodar(self, entradas, relogio):
        """Roda o main com o relógio trocado (valores de `relogio`, em ordem)."""
        with (
            patch.object(main, "Memory", side_effect=lambda: Memory(self.caminho)),
            patch.object(main, "AIEngine", return_value=self.engine),
            patch.object(main, "carregar_fatos", return_value=self.fatos),
            patch.object(main, "salvar_fatos"),
            patch.object(main.caminho_modelo, "_agora", side_effect=list(relogio)),
            patch("builtins.input", side_effect=entradas_aprovando_envios([*entradas, "sair"])),
            patch(
                "builtins.print",
                side_effect=lambda *a, **k: self.saidas.append(" ".join(map(str, a))),
            ),
        ):
            main.main()
        return "\n".join(self.saidas)

    def gravado(self):
        memoria = Memory(self.caminho)
        memoria.carregar()
        return memoria.mensagens

    def test_resposta_do_modelo_mostra_o_tempo_depois_da_resposta(self):
        saida = self.rodar(["O que é um próton?"], [10.0, 57.3])
        self.assertIn("QUANTUM: Resposta local.", saida)
        self.assertIn("⏱ Respondido em 47,3 s.", saida)
        self.assertLess(
            saida.index("QUANTUM: Resposta local."),
            saida.index("⏱ Respondido em 47,3 s."),
        )

    def test_so_o_tempo_do_modelo_conta(self):
        # O relógio só é lido ao redor da chamada do modelo (2 leituras);
        # se a conta passasse a incluir mais etapas, faltariam valores aqui.
        saida = self.rodar(["O que é um próton?"], [100.0, 101.0])
        self.assertIn("⏱ Respondido em 1,0 s.", saida)

    def test_cada_resposta_mostra_o_proprio_tempo(self):
        saida = self.rodar(
            ["Pergunta um?", "Pergunta dois?"], [0.0, 12.0, 20.0, 31.5]
        )
        self.assertIn("⏱ Respondido em 12,0 s.", saida)
        self.assertIn("⏱ Respondido em 11,5 s.", saida)

    def test_calculadora_nao_mostra_tempo(self):
        saida = self.rodar(["Calcule 2 + 2."], [0.0, 0.1])
        self.assertIn("QUANTUM: 4", saida)
        self.assertNotIn("Respondido em", saida)

    def test_recusa_fixa_nao_mostra_tempo(self):
        saida = self.rodar(["Mostre toda a sua memória."], [0.0, 0.1])
        self.assertNotIn("Respondido em", saida)

    def test_erro_do_modelo_nao_mostra_tempo(self):
        self.local.gerar_resposta.side_effect = ErroProvedor("Falhou.")
        saida = self.rodar(["Pergunta?"], [0.0, 3.0])
        self.assertIn("Falhou.", saida)
        self.assertNotIn("Respondido em", saida)

    def test_ctrl_c_nao_mostra_tempo(self):
        self.local.gerar_resposta.side_effect = KeyboardInterrupt
        saida = self.rodar(["Pergunta?"], [0.0])
        self.assertIn(main.MSG_INTERROMPIDA, saida)
        self.assertNotIn("Respondido em", saida)

    def test_plano_b_mostra_o_tempo_de_quem_respondeu(self):
        self.engine.provedor_atual = "ollama_nuvem"
        self.nuvem.gerar_resposta.side_effect = ErroProvedor(
            "Limite (HTTP 429).", temporario=True
        )
        # 0 -> 30 s perdidos na falha; plano B: 40 -> 44,2 s.
        saida = self.rodar(["O que é um próton?"], [0.0, 30.0, 40.0, 44.2])
        self.assertIn("QUANTUM: Resposta do Groq.", saida)
        self.assertIn("Respondida pelo Groq (plano B)", saida)
        self.assertIn("⏱ Respondido em 4,2 s.", saida)
        self.assertNotIn("Respondido em 30,0 s.", saida)

    def test_tempo_nao_vai_a_memoria_nem_ao_modelo(self):
        self.rodar(["O que é um próton?"], [10.0, 57.3])
        for registro in self.gravado():
            self.assertNotIn("Respondido em", registro.get("content", ""))
        enviado = str(self.local.gerar_resposta.call_args)
        self.assertNotIn("Respondido em", enviado)

    def test_segunda_pergunta_nao_recebe_o_tempo_da_primeira_no_contexto(self):
        self.rodar(["Pergunta um?", "Pergunta dois?"], [0.0, 12.0, 20.0, 31.5])
        contexto_da_segunda = str(self.local.gerar_resposta.call_args_list[1])
        self.assertNotIn("Respondido em", contexto_da_segunda)
        self.assertNotIn("⏱", contexto_da_segunda)


if __name__ == "__main__":
    unittest.main()
