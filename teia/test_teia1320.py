import unittest

from teia1310 import Leitor
from teia1320 import Biblioteca


class TestBiblioteca(unittest.TestCase):
    def setUp(self):
        leitor = Leitor()
        leitor.pesos = {'cob': 1.0}
        self.b = Biblioteca(leitor, {'texto': 1.0, 'frase': 1.0}, {'cob': 4.0, 'um': -2.0})
        self.b.guardar('aula de ondas', 'O som precisa de um meio. A luz viaja até no vácuo.')
        self.b.guardar('aula de plantas', 'A planta usa a luz do sol. A raiz busca água no solo.')

    def test_acha_o_texto_a_frase_e_a_fonte(self):
        k, f, fonte, chance = self.b.responder('O que a raiz busca no solo?')
        self.assertEqual((k, f, fonte), (1, 1, 'aula de plantas'))
        self.assertGreater(chance, .5)

    def test_sem_palavra_em_comum_diz_nao_sei(self):
        self.assertIsNone(self.b.responder('Quem ganhou o campeonato?'))
        self.assertIsNone(self.b.responder(''))

    def test_minimo_faz_calar(self):
        self.assertIsNone(self.b.responder('A luz é cara em qual cidade grande do país?', minimo=.9))

    def test_aprende_a_preferir_o_sinal_que_acerta(self):
        casos = [[({'x': 1.0}, True), ({'y': 1.0}, False)]] * 20
        self.b.treinar(casos)
        self.assertGreater(self.b.pesos['x'], self.b.pesos['y'])
        self.b.aprender_certeza([({'x': 1.0, 'um': 1.0}, 1.0), ({'x': 0.0, 'um': 1.0}, 0.0)] * 20)
        self.assertGreater(self.b.chance({'x': 1.0, 'um': 1.0}), .5)
        self.assertLess(self.b.chance({'x': 0.0, 'um': 1.0}), .5)


if __name__ == '__main__':
    unittest.main()
