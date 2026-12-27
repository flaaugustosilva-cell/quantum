import unittest

from teia1360 import Lexico, Modelo

PARES = [('acende a luz da sala', 'luz'), ('apaga a luz do quarto', 'luz'), ('põe o alarme para as sete', 'alarme'),
         ('muda o alarme de amanhã', 'alarme'), ('por favor me conta como foi o dia', 'conversa')]


class Teste(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lexico = Lexico()
        cls.modelo = Modelo(PARES, cls.lexico)

    def test_palavra_comum_vale_menos(self):
        self.assertLess(self.lexico.valor('o'), self.lexico.valor('despertador'))
        self.assertEqual(self.lexico.valor('xyzabc'), 1.0)

    def test_entende_palavra_parecida_que_nunca_viu(self):
        self.assertEqual(self.modelo.decidir('despertador')[0], 'alarme')
        self.assertIsNone(Modelo(PARES, Lexico(parecidas=False)).decidir('despertador')[0])

    def test_frase_vazia_ou_desconhecida(self):
        self.assertEqual(self.modelo.decidir(''), (None, 0.0))
        self.assertEqual(self.modelo.decidir('xyzabc'), (None, 0.0))

    def test_sempre_igual(self):
        frase = 'desliga a lâmpada'
        self.assertEqual(self.modelo.decidir(frase), Modelo(PARES, self.lexico).decidir(frase))


if __name__ == '__main__':
    unittest.main()
