"""T17: calculadora científica (funções e constantes com fonte, lista fechada)."""

import math
import unittest

import calculator
from calculator import avaliar_expressao, fontes_das_constantes
from orchestrator import Orchestrator


class FakeEngine:
    def gerar_resposta(self, contexto):
        return "modelo"


class TestFuncoes(unittest.TestCase):
    def test_raiz_e_logaritmos(self):
        self.assertEqual(avaliar_expressao("sqrt(16)"), (True, 4.0))
        self.assertEqual(avaliar_expressao("log(1000)"), (True, 3.0))
        self.assertEqual(avaliar_expressao("log2(8)"), (True, 3.0))
        self.assertEqual(avaliar_expressao("ln(e)"), (True, 1.0))
        self.assertEqual(avaliar_expressao("exp(0)"), (True, 1.0))

    def test_trigonometria_em_radianos(self):
        self.assertEqual(avaliar_expressao("sin(0)"), (True, 0.0))
        self.assertEqual(avaliar_expressao("cos(0)"), (True, 1.0))
        ok, valor = avaliar_expressao("sin(pi/2)")
        self.assertTrue(ok)
        self.assertAlmostEqual(valor, 1.0)
        ok, valor = avaliar_expressao("cos(rad(60))")
        self.assertAlmostEqual(valor, 0.5)
        ok, valor = avaliar_expressao("tan(pi/4)")
        self.assertAlmostEqual(valor, 1.0)

    def test_funcoes_aninhadas_e_com_operadores(self):
        ok, valor = avaliar_expressao("2 * sqrt(9) + abs(-3)")
        self.assertEqual((ok, valor), (True, 9.0))
        self.assertEqual(avaliar_expressao("sqrt(sqrt(81))"), (True, 3.0))

    def test_erro_de_dominio_vira_mensagem(self):
        ok, msg = avaliar_expressao("sqrt(-4)")
        self.assertTrue(ok)
        self.assertTrue(msg.startswith("Erro:") and "sqrt" in msg)
        for conta in ("log(0)", "ln(-1)", "log2(0)"):
            ok, msg = avaliar_expressao(conta)
            self.assertTrue(ok, conta)
            self.assertTrue(msg.startswith("Erro:"), conta)

    def test_estouro_vira_mensagem(self):
        ok, msg = avaliar_expressao("exp(1000)")
        self.assertTrue(ok)
        self.assertTrue(msg.startswith("Erro:"))


class TestConstantes(unittest.TestCase):
    def test_valores_codata(self):
        self.assertEqual(avaliar_expressao("c"), (True, 299792458.0))
        self.assertEqual(avaliar_expressao("2 * h"), (True, 2 * 6.62607015e-34))
        self.assertEqual(avaliar_expressao("G * 2"), (True, 6.67430e-11 * 2))
        ok, valor = avaliar_expressao("pi * 2")
        self.assertAlmostEqual(valor, 2 * math.pi)

    def test_toda_constante_tem_fonte_unidade_e_valor_finito(self):
        for nome, info in calculator.CONSTANTES.items():
            self.assertTrue(info["fonte"], nome)
            self.assertIn("unidade", info)
            self.assertTrue(math.isfinite(info["valor"]), nome)

    def test_fontes_so_das_constantes_usadas(self):
        linhas = fontes_das_constantes("m * c**2")
        self.assertEqual(len(linhas), 1)
        self.assertIn("CODATA 2018", linhas[0])
        self.assertEqual(fontes_das_constantes("2 * pi"), [])
        self.assertEqual(fontes_das_constantes("2 + 2"), [])


class TestListaFechada(unittest.TestCase):
    def test_nada_fora_da_lista_e_aceito(self):
        for texto in (
            "x + 5", "__import__('os')", "import os", "open(1)", "exec(1)",
            "eval(1)", "print(1)", "math.pi", "(1).real", "sqrt.__class__",
            "sqrt(1, 2)", "sqrt()", "sqrt(x=1)", "sqrt(*1)", "max(1, 2)",
            "lambda: 1", "1 if 1 else 2", "[1]", "0x10 + 1", "0b11 + 1",
            "abs", "sin", "dir()", "globals()", "__builtins__",
        ):
            self.assertEqual(avaliar_expressao(texto), (False, None), texto)

    def test_lista_de_funcoes_e_fechada(self):
        self.assertEqual(
            set(calculator.FUNCOES),
            {"sqrt", "ln", "log", "log2", "sin", "cos", "tan", "exp", "abs", "rad"},
        )

    def test_comportamento_antigo_intacto(self):
        self.assertEqual(avaliar_expressao("2 + 2"), (True, 4))
        self.assertEqual(avaliar_expressao("10 / 0"), (True, "Erro: Divisão por zero."))
        self.assertEqual(avaliar_expressao("Qual o clima?"), (False, None))


class TestOrquestrador(unittest.TestCase):
    def setUp(self):
        self.o = Orchestrator(FakeEngine())

    def test_reconhece_chamada_de_funcao(self):
        for texto in ("sqrt(16)", "sin(pi/2)", "log(1000) + 1", "calcule sqrt(2)"):
            expr = Orchestrator.extrair_expressao(texto)
            self.assertTrue(Orchestrator._parece_expressao_matematica(expr), texto)

    def test_constante_sozinha_nao_vira_conta(self):
        for texto in ("e", "c", "pi", "G", "calcule pi", "quanto é c"):
            expr = Orchestrator.extrair_expressao(texto)
            self.assertFalse(Orchestrator._parece_expressao_matematica(expr), texto)
            self.assertFalse(Orchestrator.eh_caminho_sem_modelo(texto), texto)

    def test_funcao_fora_da_lista_nao_e_conta(self):
        for texto in ("max(1, 2)", "print(1)", "open(1)", "foo(2)", "sqrt.x(1)"):
            self.assertFalse(Orchestrator._parece_expressao_matematica(texto), texto)

    def test_frase_comum_continua_indo_ao_modelo(self):
        for texto in ("e agora", "c é a velocidade da luz", "Qual a raiz de 16?"):
            self.assertFalse(Orchestrator.eh_caminho_sem_modelo(texto), texto)

    def test_resposta_com_constante_traz_a_fonte(self):
        r = self.o.executar("calcule 2 * c")
        self.assertEqual(r["tool"], "calculator")
        self.assertTrue(r["answer"].startswith("599584916.0"))
        self.assertIn("Fonte das constantes", r["answer"])
        self.assertIn("CODATA 2018", r["answer"])

    def test_resposta_sem_constante_fica_igual(self):
        self.assertEqual(self.o.executar("2 + 2")["answer"], "4")
        self.assertEqual(self.o.executar("calcule sqrt(16)")["answer"], "4.0")

    def test_erro_nao_leva_fonte(self):
        r = self.o.executar("sqrt(0 - c)")
        self.assertTrue(r["answer"].startswith("Erro:"))
        self.assertNotIn("Fonte", r["answer"])


if __name__ == "__main__":
    unittest.main()
