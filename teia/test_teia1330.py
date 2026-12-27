import unittest

from teia1310 import Leitor
from teia1330 import Biblioteca, alvo, outro_numero, pedido


class TestPedido(unittest.TestCase):
    def test_reconhece_definicao(self):
        for p in ('O que é uma falácia?', 'me explica o que é falácia', 'Defina falácia.', 'Teia, o que é falácia?', 'o q é falácia',
                  'Falácia é o quê?', 'E falácia, o que é?', 'Não entendi o que é falácia', 'O que é falácia, afinal?'):
            self.assertEqual(pedido(p).lower(), 'falácia', p)

    def test_o_resto_nao_e_definicao(self):
        for p in ('', '?', 'O que a raiz busca no solo?', 'Que horas são?', 'O que é, o que é?', 'Bom dia!'):
            self.assertEqual(alvo(p), [], p)

    def test_verbo_antes_do_sinal_e_frase_com_outro_assunto(self):
        self.assertEqual(pedido('procure a definição de amor no dicionário'), 'amor')
        self.assertEqual(pedido('Como a maioria dos naturalistas viu o conceito de espécie?'), '')
        self.assertEqual(pedido('Quem é o artista que canta esta música?'), '')

    def test_singular_e_plural(self):
        self.assertEqual(outro_numero('refrações'), 'refração')
        self.assertEqual(outro_numero('falácia'), 'falácias')


class TestBiblioteca(unittest.TestCase):
    def setUp(self):
        leitor = Leitor()
        leitor.pesos = {'cob': 1.0}
        self.b = Biblioteca(leitor, {'texto': 1.0, 'frase': 1.0, 'd_def_titulo': 2.0, 'd_def_comeco': 1.0, 'd_def_e_um': 1.0},
                            {'cob': 4.0, 'um': -2.0, 'd_def_titulo': 4.0, 'd_um': -2.0})
        self.b.guardar('aula 1', 'Cuidado com a falácia. Ela engana porque parece boa.', 'Um caso')
        self.b.guardar('aula 2', 'É um argumento que parece bom, mas não é.', 'falácia')
        self.b.guardar('aula 3', 'A raiz busca água no solo. A planta usa a luz.', 'Plantas')

    def test_o_titulo_decide_a_definicao(self):
        for p in ('O que é uma falácia?', 'o que são falácias?', 'defina falácia'):
            k, f, fonte, chance = self.b.responder(p, minimo=.6)
            self.assertEqual((k, f, fonte), (1, 0, 'aula 2'), p)

    def test_outra_pergunta_segue_o_jeito_da_v132(self):
        self.assertEqual(self.b.responder('O que a raiz busca no solo?')[:3], (2, 0, 'aula 3'))
        self.assertEqual(len(self.b.candidatos('O que a raiz busca no solo?')), 1)

    def test_nao_sei(self):
        self.assertIsNone(self.b.responder('O que é um vulcão?'))
        self.assertIsNone(self.b.responder(''))


if __name__ == '__main__':
    unittest.main()
