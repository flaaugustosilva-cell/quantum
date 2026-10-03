import unittest

from main import processar_calculadora


class MemoriaFake:
    def __init__(self):
        self.registros = []

    def adicionar(self, role, content):
        self.registros.append(
            {
                "role": role,
                "content": content
            }
        )


class TestIntegracaoCalculadora(unittest.TestCase):

    def test_expressao_matematica_e_processada_localmente(self):
        memoria = MemoriaFake()

        processado = processar_calculadora(
            "2 + 2",
            memoria
        )

        self.assertTrue(processado)

        self.assertEqual(
            memoria.registros,
            [
                {
                    "role": "user",
                    "content": "2 + 2"
                },
                {
                    "role": "quantum",
                    "content": "4"
                }
            ]
        )

    def test_expressao_complexa_mas_valida_e_processada_localmente(self):
        memoria = MemoriaFake()

        processado = processar_calculadora(
            "2 * (50 + 5)",
            memoria
        )

        self.assertTrue(processado)

        self.assertEqual(
            memoria.registros,
            [
                {
                    "role": "user",
                    "content": "2 * (50 + 5)"
                },
                {
                    "role": "quantum",
                    "content": "110"
                }
            ]
        )

    def test_divisao_por_zero_e_processada_localmente(self):
        memoria = MemoriaFake()

        processado = processar_calculadora(
            "10 / 0",
            memoria
        )

        self.assertTrue(processado)

        self.assertEqual(
            memoria.registros[0],
            {
                "role": "user",
                "content": "10 / 0"
            }
        )

        self.assertEqual(
            memoria.registros[1],
            {
                "role": "quantum",
                "content": "Erro: Divisão por zero."
            }
        )

    def test_pergunta_normal_nao_e_consumida_pela_calculadora(self):
        memoria = MemoriaFake()

        processado = processar_calculadora(
            "O que é um átomo?",
            memoria
        )

        self.assertFalse(processado)

        self.assertEqual(
            memoria.registros,
            []
        )

    def test_texto_nao_matematico_nao_e_consumido(self):
        memoria = MemoriaFake()

        processado = processar_calculadora(
            "quanto é dois mais dois?",
            memoria
        )

        self.assertFalse(processado)

        self.assertEqual(
            memoria.registros,
            []
        )


if __name__ == "__main__":
    unittest.main()