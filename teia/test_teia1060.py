from fractions import Fraction
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / 'auditoria106'))
from aula import Instancia  # noqa: E402
from teia1060 import Aprendiz, _numeros  # noqa: E402


class TesteLeitura(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = Aprendiz(Instancia(7).treino)

    def test_numeros_e_unidades(self):
        self.assertEqual([(n, u) for _, _, n, u in _numeros('A velocidade é 2,5 m/s. Depois, 40 cm.')],
                         [(Fraction(5, 2), 'm/s'), (40, 'cm')])
        self.assertEqual(self.m.unidades['cm/s'], ('v', Fraction(1, 100)))

    def test_relacoes_aprendidas(self):
        self.assertIn(('vezes', 'v', 'f', 'λ'), self.m.relacoes)
        self.assertIn(('inverso', 'T', 'f', None), self.m.relacoes)

    def test_frequencia_dobra(self):
        frases = ['Uma onda tem frequência de 5 Hz.', 'A velocidade inicial é 20 m/s.', 'A frequência dobra.',
                  'A velocidade não muda.', 'O que acontece com o comprimento de onda?']
        self.assertEqual(self.m.responder(frases), ('valor', 'λ', 2, ('v',)))
        self.assertEqual(self.m.responder(frases[:3] + frases[4:]), ('falta', 'v'))

    def test_correcao_e_retirada(self):
        base = ['Uma onda tem frequência de 5 Hz.', 'A velocidade inicial é 20 m/s.', 'A frequência dobra.',
                'A velocidade não muda.', 'Qual é o comprimento de onda final?']
        self.assertEqual(self.m.responder(base + ['Correção: a frequência inicial é 10 Hz.']),
                         ('valor', 'λ', 1, ('v',)))
        self.assertEqual(self.m.responder(base + ['Correção: a velocidade pode mudar.']), ('falta', 'v'))

    def test_nao_sei(self):
        self.assertIsNone(self.m.responder(['Xyzzy plugh 3 quarks.', 'Qual é o comprimento de onda final?']))
        self.assertIsNone(self.m.responder(['Uma onda tem frequência de 5 Hz.']))

    def test_desenvolvimento(self):
        inst = Instancia(11)
        certos = sum(self.m.responder(p['frases']) == p['resposta'] for p in inst.teste())
        self.assertGreaterEqual(certos, 33)

    def test_deterministico_e_leve(self):
        self.assertEqual(Aprendiz(Instancia(7).treino).relacoes, self.m.relacoes)
        self.assertLess(self.m.bytes_modelo(), 65536)


if __name__ == '__main__':
    unittest.main()
