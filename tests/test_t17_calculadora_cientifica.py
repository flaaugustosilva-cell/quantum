"""Tarefa 17: calculadora científica (raiz, logaritmo, seno, cosseno e constantes)."""

import math
import unittest

import gravidade
from calculator import TABELA_CONSTANTES, avaliar_expressao
from orchestrator import Orchestrator


class _MotorProibido:
    def gerar_resposta(self, contexto):
        raise AssertionError("a conta não pode ir ao modelo")


def _responder(entrada):
    return Orchestrator(_MotorProibido()).executar(entrada)


class _Base(unittest.TestCase):
    def confere(self, expressao, esperado):
        with self.subTest(expressao=expressao):
            status, resultado = avaliar_expressao(expressao)
            self.assertTrue(status)
            self.assertNotIsInstance(resultado, str, resultado)
            self.assertTrue(
                math.isclose(resultado, esperado, rel_tol=1e-14), (resultado, esperado)
            )

    def confere_erro(self, expressao, trecho):
        with self.subTest(expressao=expressao):
            status, resultado = avaliar_expressao(expressao)
            self.assertTrue(status)
            self.assertIsInstance(resultado, str)
            self.assertTrue(resultado.startswith("Erro: "), resultado)
            self.assertIn(trecho, resultado)


class TestRaizELogaritmo(_Base):
    def test_raiz(self):
        self.confere("raiz(2)", 1.4142135623730951)
        self.confere("sqrt(2.25)", 1.5)
        self.confere("1 + raiz(raiz(16)) * 3", 7)

    def test_raiz_de_quadrado_perfeito_e_inteira(self):
        self.assertEqual(repr(avaliar_expressao("raiz(144)")), "(True, 12)")
        self.assertEqual(avaliar_expressao("raiz(10**100)"), (True, 10 ** 50))

    def test_logaritmos(self):
        self.confere("log(1000)", 3)
        self.confere("log(8, base=2)", 3)
        self.confere("ln(10)", 2.302585092994046)

    def test_logaritmo_exato_em_outra_base(self):
        # math.log(125, 5) dá 3.0000000000000004.
        self.assertEqual(avaliar_expressao("log(125, base=5)"), (True, 3.0))

    def test_dominio(self):
        self.confere_erro("raiz(-1)", "número negativo")
        for expressao in ("log(0)", "log(-10)", "ln(0)", "log(0, base=2)"):
            self.confere_erro(expressao, "maior que zero")
        for base in ("0", "1", "-2"):
            self.confere_erro(f"log(8, base={base})", "a base do logaritmo")
        self.confere_erro("raiz((-1)**0.5)", "número complexo")

    def test_virgula_decimal_nao_e_adivinhada(self):
        for expressao in ("raiz(2,25)", "log(2,5)", "sen(1,5 rad)", "ln(2,5)"):
            self.confere_erro(expressao, "separador decimal é o ponto")


class TestSenoECosseno(_Base):
    def test_graus(self):
        self.confere("sen(45 graus)", math.sqrt(0.5))
        self.confere("cos(45°)", math.sqrt(0.5))
        self.confere("SEN(100 Graus)", math.sin(math.radians(100)))
        self.confere("cosseno(-200 graus)", math.cos(math.radians(-200)))
        self.confere("sen(10 + 20 graus)", 0.5)

    def test_graus_com_valor_exato(self):
        esperados = {0: (0, 1), 30: (0.5, None), 60: (None, 0.5), 90: (1, 0),
                     120: (None, -0.5), 150: (0.5, None), 180: (0, -1),
                     210: (-0.5, None), 270: (-1, 0), 300: (None, 0.5),
                     330: (-0.5, None), 360: (0, 1), 750: (0.5, None), -90: (-1, 0)}
        for angulo, (seno, cosseno) in esperados.items():
            with self.subTest(angulo=angulo):
                if seno is not None:
                    self.assertEqual(avaliar_expressao(f"sen({angulo} graus)"), (True, seno))
                if cosseno is not None:
                    self.assertEqual(avaliar_expressao(f"cos({angulo} graus)"), (True, cosseno))

    def test_graus_concorda_com_a_biblioteca_em_todo_o_circulo(self):
        for angulo in range(-720, 721, 7):
            for nome, funcao in (("sen", math.sin), ("cos", math.cos)):
                with self.subTest(nome=nome, angulo=angulo):
                    _, resultado = avaliar_expressao(f"{nome}({angulo} graus)")
                    self.assertAlmostEqual(resultado, funcao(math.radians(angulo)), places=12)

    def test_radianos(self):
        self.confere("sen(0.5 rad)", math.sin(0.5))
        self.confere("cos(pi/3 radianos)", 0.5)

    def test_zero_em_radianos_sem_residuo(self):
        self.assertEqual(avaliar_expressao("sen(pi rad)"), (True, 0.0))
        self.assertEqual(avaliar_expressao("cos(pi/2 rad)"), (True, 0.0))
        # Um ângulo pequeno de verdade não pode virar zero.
        self.assertEqual(avaliar_expressao("sen(1e-20 rad)"), (True, 1e-20))

    def test_unidade_e_obrigatoria(self):
        for expressao in ("sen(30)", "cos(pi)", "sen()", "sen(30, 2)"):
            self.confere_erro(expressao, "diga a unidade")

    def test_angulo_grande_demais(self):
        self.confere_erro("sen(10**10 rad)", "ângulo grande demais")


class TestConstantes(_Base):
    def test_valores_codata_2022(self):
        esperados = {
            "c": 299792458, "h": 6.62607015e-34, "hbar": 1.054571817646e-34,
            "e": 1.602176634e-19, "k_B": 1.380649e-23, "N_A": 6.02214076e23,
            "R": 8.31446261815, "g": 9.80665, "G": 6.67430e-11,
            "eps0": 8.8541878188e-12, "m_e": 9.1093837139e-31, "m_p": 1.67262192595e-27,
        }
        self.assertEqual(set(TABELA_CONSTANTES), set(esperados))
        for simbolo, esperado in esperados.items():
            with self.subTest(simbolo=simbolo):
                _, valor = avaliar_expressao(f"const({simbolo})")
                self.assertTrue(math.isclose(valor, esperado, rel_tol=1e-11))
                self.assertIn("CODATA 2022", TABELA_CONSTANTES[simbolo][3])

    def test_mesmos_valores_do_modulo_de_gravidade(self):
        for simbolo in ("c", "G", "hbar"):
            with self.subTest(simbolo=simbolo):
                self.assertTrue(math.isclose(
                    TABELA_CONSTANTES[simbolo][1],
                    gravidade.TABELA_CONSTANTES[simbolo]["valor"], rel_tol=1e-9))

    def test_energia_de_repouso_do_eletron(self):
        # CODATA 2022: 8.1871057880(26)e-14 J.
        _, energia = avaliar_expressao("const(m_e) * const(c)**2")
        self.assertTrue(math.isclose(energia, 8.1871057880e-14, rel_tol=1e-10))

    def test_constante_desconhecida_lista_as_disponiveis(self):
        self.confere_erro("const(z)", "Disponíveis: c, h, hbar")
        self.confere_erro("const()", "use const(símbolo)")

    def test_letra_solta_nao_e_constante(self):
        for expressao in ("c * 2", "e + 1", "G", "h", "c**2 * pi"):
            with self.subTest(expressao=expressao):
                self.assertEqual(avaliar_expressao(expressao), (False, None))


class TestListaFechada(unittest.TestCase):
    def test_nada_fora_da_lista_e_calculado(self):
        for expressao in (
            "abs(-1)", "print(3)", "eval(1)", "raiz(abs(-1))", "raiz.x(9)", "raiz(9).real",
            "raiz(9)(2)", "raiz(x)", "sen(x graus)", "raiz(True)", "raiz(1j)", "raiz(*(1, 2))",
            "raiz(9 if 1 else 2)", "raiz(7 // 2)", "raiz(7 = 2)", "const(c).real", "raiz",
            "raiz('9')", "raiz([9])", "2e3 + 1", "raiz de 9", "math.sqrt(9) + pi",
            "raiz quadrada de 144", "log(x)",
        ):
            with self.subTest(expressao=expressao):
                self.assertEqual(avaliar_expressao(expressao), (False, None))

    def test_limites_de_tamanho(self):
        self.assertEqual(avaliar_expressao("raiz(" + "1+" * 50 + "1)"), (False, None))
        grande = "Erro: resultado numérico fora dos limites suportados."
        self.assertEqual(avaliar_expressao("raiz(1e999)"), (True, grande))
        self.assertEqual(avaliar_expressao("const(c)**100"), (True, grande))

    def test_potencia_de_inteiros_continua_limitada(self):
        limite = (True, "Erro: Limite de exponenciação excedido.")
        for expressao in ("raiz(9**9**9)", "raiz(10001**2)", "pi * 2**101", "10001.0**2"):
            with self.subTest(expressao=expressao):
                self.assertEqual(avaliar_expressao(expressao), limite)


class TestNoOrquestrador(unittest.TestCase):
    def test_contas_cientificas_nao_vao_ao_modelo(self):
        for entrada, esperado in (
            ("raiz(144)", "12"), ("Calcule raiz(144).", "12"),
            ("quanto é sen(30 graus)?", "0.5"), ("cos(60°) * 2", "1.0"),
            ("-log(1000)", "-3.0"),
        ):
            with self.subTest(entrada=entrada):
                resultado = _responder(entrada)
                self.assertEqual(resultado["tool"], "calculator")
                self.assertEqual(resultado["answer"], esperado)
                self.assertTrue(Orchestrator.eh_caminho_sem_modelo(entrada))

    def test_resposta_mostra_a_fonte_de_cada_constante_uma_vez(self):
        linhas = _responder("const(G) * const(c) / const(c)")["answer"].splitlines()
        self.assertEqual(len(linhas), 3)
        self.assertTrue(linhas[1].startswith("G = 6.6743e-11 m³/(kg s²) ("))
        self.assertTrue(linhas[2].startswith("c = 299792458.0 m/s ("))
        self.assertIn("CODATA 2022", linhas[1])
        self.assertIn("6.67430(15)e-11", linhas[1])

    def test_erro_nao_leva_fonte(self):
        self.assertEqual(_responder("const(c) / 0")["answer"], "Erro: Divisão por zero.")

    def test_outros_textos_continuam_indo_ao_modelo(self):
        class Motor:
            def gerar_resposta(self, contexto):
                return "do modelo"

        for entrada in ("raiz quadrada de 144", "log(x)", "print(3)", "o que é raiz(9)?",
                        "calcule a derivada de sen(x)"):
            with self.subTest(entrada=entrada):
                resultado = Orchestrator(Motor()).executar(entrada, contexto_modelo="ctx")
                self.assertEqual(resultado["tool"], "model")


if __name__ == "__main__":
    unittest.main()
