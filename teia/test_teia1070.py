import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / 'auditoria107'))
from respostas import Instancia  # noqa: E402
from teia1070 import Aprendiz  # noqa: E402


class TesteEscrita(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = Aprendiz(Instancia(3).treino)

    def test_frase_com_premissa(self):
        self.assertEqual(self.m.escrever('com(v;valor(λ;igual(div(q(20;m/s);q(10;Hz));q(2;m))))'),
                         'Com a velocidade constante, o comprimento de onda final é 20 m/s ÷ 10 Hz = 2 m.')

    def test_numeros_novos_e_decimais(self):
        self.assertEqual(self.m.escrever('valor(T;igual(inv(q(12,5;Hz));q(0,08;s)))'),
                         'O período final é 1 ÷ 12,5 Hz = 0,08 s.')

    def test_falta(self):
        self.assertEqual(self.m.escrever('falta(v;cond(λ;q(3;m)))'),
                         'Falta saber a velocidade final. Supondo que não mude, o comprimento de onda final será 3 m.')

    def test_premissa_em_outro_papel(self):
        # No treino, a premissa é sempre a velocidade; o molde geral vem do léxico.
        self.assertEqual(self.m.escrever('com(f;valor(λ;igual(div(q(20;m/s);q(10;Hz));q(2;m))))'),
                         'Com a frequência constante, o comprimento de onda final é 20 m/s ÷ 10 Hz = 2 m.')

    def test_nao_sei(self):
        self.assertIsNone(self.m.escrever('pergunta(λ)'))
        self.assertIsNone(self.m.escrever('valor(ω;igual(inv(q(2;Hz));q(0,5;s)))'))

    def test_moldes_nao_partem_numeros(self):
        for origem, _ in self.m.escritor.moldes:
            self.assertNotIn('#10', origem)

    def test_deterministico_e_leve(self):
        self.assertEqual(Aprendiz(Instancia(3).treino).escritor.moldes, self.m.escritor.moldes)
        self.assertLess(self.m.bytes_modelo(), 65536)


if __name__ == '__main__':
    unittest.main()
