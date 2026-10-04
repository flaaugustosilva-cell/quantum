import unittest
from calculator import avaliar_expressao

class TestOperacoesValidas(unittest.TestCase):
    def test_soma_simples(self):
        status, resultado = avaliar_expressao("2 + 2")
        self.assertTrue(status)
        self.assertEqual(resultado, 4)

    def test_multiplicacao_com_parenteses(self):
        status, resultado = avaliar_expressao("10.5 * (2 + 3)")
        self.assertTrue(status)
        self.assertEqual(resultado, 52.5)

    def test_adicao_com_negativo(self):
        status, resultado = avaliar_expressao("-5 + 10")
        self.assertTrue(status)
        self.assertEqual(resultado, 5)

    def test_divisao_com_ponto_flutuante(self):
        status, resultado = avaliar_expressao("100 / 3")
        self.assertTrue(status)
        self.assertAlmostEqual(resultado, 33.333333333333336, places=7)

    def test_exponenciacao_valida(self):
        status, resultado = avaliar_expressao("2 ** 10")
        self.assertTrue(status)
        self.assertEqual(resultado, 1024)

    def test_expressao_com_parenteses_e_multiplicacao(self):
        status, resultado = avaliar_expressao("2 * (50 + 5)")
        self.assertTrue(status)
        self.assertEqual(resultado, 110)

    def test_precedencia_operadores_sem_parenteses(self):
        status, resultado = avaliar_expressao("2 + 3 * 4")
        self.assertTrue(status)
        self.assertEqual(resultado, 14)

    def test_precedencia_operadores_com_parenteses(self):
        status, resultado = avaliar_expressao("(2 + 3) * 4")
        self.assertTrue(status)
        self.assertEqual(resultado, 20)

class TestOperacoesUnarias(unittest.TestCase):
    def test_unario_negativo(self):
        status, resultado = avaliar_expressao("-5")
        self.assertTrue(status)
        self.assertEqual(resultado, -5)

    def test_unario_positivo(self):
        status, resultado = avaliar_expressao("+5")
        self.assertTrue(status)
        self.assertEqual(resultado, 5)

    def test_adicao_com_unario_positivo(self):
        status, resultado = avaliar_expressao("2 + +2")
        self.assertTrue(status)
        self.assertEqual(resultado, 4)

class TestEntradasNaoCalculaveis(unittest.TestCase):
    def test_variaveis_e_letras(self):
        self.assertEqual(avaliar_expressao("x + 5"), (False, None))
        self.assertEqual(avaliar_expressao("2a + 3b"), (False, None))

    def test_linguagem_natural(self):
        self.assertEqual(avaliar_expressao("raiz quadrada de 144"), (False, None))
        self.assertEqual(avaliar_expressao("5 dólares em reais"), (False, None))

    def test_chamadas_de_funcoes_e_modulos(self):
        self.assertEqual(avaliar_expressao("math.sqrt(9)"), (False, None))
        self.assertEqual(avaliar_expressao("eval('1')"), (False, None))
        self.assertEqual(avaliar_expressao("open('file.txt')"), (False, None))
        self.assertEqual(avaliar_expressao("import os"), (False, None))
        self.assertEqual(avaliar_expressao("__import__('os')"), (False, None))
        self.assertEqual(avaliar_expressao("os.system('dir')"), (False, None))

    def test_entradas_vazias_e_espacos(self):
        self.assertEqual(avaliar_expressao(""), (False, None))
        self.assertEqual(avaliar_expressao("   "), (False, None))

    def test_tipo_nao_string(self):
        self.assertEqual(avaliar_expressao(123), (False, None))
        self.assertEqual(avaliar_expressao(None), (False, None))

class TestSegurancaAST(unittest.TestCase):
    def test_rejeita_nos_ast_nao_permitidos(self):
        invalid_expressions = [
            "...",
            "1()",
            "(1)(2)",
            "(1 + 2)(3)",
            "1 & 2",
            "1 | 2",
            "1 ^ 2",
            "~1",
            "1 << 2",
            "1 >> 2",
            "1 == 1",
            "1 < 2"
        ]
        for expr in invalid_expressions:
            with self.subTest(expr=expr):
                self.assertEqual(avaliar_expressao(expr), (False, None))

class TestErrosMatematicos(unittest.TestCase):
    def test_divisao_por_zero(self):
        status, resultado = avaliar_expressao("10 / 0")
        self.assertTrue(status)
        self.assertEqual(resultado, "Erro: Divisão por zero.")

    def test_exponenciacao_acima_do_limite(self):
        status, resultado = avaliar_expressao("2 ** 101")
        self.assertTrue(status)
        self.assertEqual(resultado, "Erro: Limite de exponenciação excedido.")

    def test_base_exponenciacao_acima_do_limite(self):
        status, resultado = avaliar_expressao("10001 ** 2")
        self.assertTrue(status)
        self.assertEqual(resultado, "Erro: Limite de exponenciação excedido.")

    def test_numero_complexo_rejeitado(self):
        status, resultado = avaliar_expressao("(-1) ** 0.5")
        self.assertTrue(status)
        self.assertEqual(resultado, "Erro: A operação resultou em um número complexo, o que não é suportado.")

    def test_overflow_retorna_erro_controlado(self):
        status, resultado = avaliar_expressao("10000.0**100")

        self.assertTrue(status)
        self.assertEqual(
            resultado,
            "Erro: resultado numérico fora dos limites suportados.",
        )

    def test_inteiro_gigante_retorna_erro_controlado(self):
        # Cerca de 4.400 dígitos: excederia o limite de conversão para texto.
        status, resultado = avaliar_expressao("*".join(["9999**99"] * 11))

        self.assertTrue(status)
        self.assertEqual(
            resultado,
            "Erro: resultado numérico fora dos limites suportados.",
        )

    def test_inteiro_grande_dentro_do_limite_continua_calculado(self):
        status, resultado = avaliar_expressao("10000**100")

        self.assertTrue(status)
        self.assertEqual(resultado, 10000 ** 100)

class TestLimiteDeTamanho(unittest.TestCase):
    def test_expressao_maior_que_100_caracteres(self):
        expressao_longa = "1 + " * 30 + "1"
        self.assertEqual(avaliar_expressao(expressao_longa), (False, None))

if __name__ == '__main__':
    unittest.main()