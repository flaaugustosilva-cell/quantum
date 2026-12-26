import unittest

from teia1210 import Cuidadoso, Fundo, raiz

PARES = [('Meu firewall está ligado?', 'seguranca'), ('O antivírus está ligado?', 'seguranca'),
         ('Mostra o seu status agora.', 'status'), ('Qual é o status agora?', 'status'),
         ('Busca artigos sobre grafeno.', 'artigos grafeno'), ('Procura artigos sobre vulcões.', 'artigos vulcões'),
         ('Bom dia!', 'conversa'), ('Tudo bem?', 'conversa')]
COMUM = ['agora ficou muito bom', 'quero uma foto agora', 'o texto está bom', 'qual é o tempo agora',
         'busca o carro', 'mostra a foto sobre a mesa'] * 40


class TesteCuidadoso(unittest.TestCase):
    def setUp(self):
        self.fundo = Fundo.ler(COMUM)
        self.m = Cuidadoso(PARES, self.fundo, limite=8.0)

    def test_raiz_sem_acento(self):
        self.assertEqual(raiz('Propõem'), raiz('propõe'))

    def test_palavra_rara_prova_mais(self):
        self.assertGreater(self.fundo.raridade('firew'), self.fundo.raridade('agora'))

    def test_aceita_pedido_e_recusa_conversa(self):
        self.assertEqual(self.m.interpretar('Meu antivírus está ligado?'), 'seguranca')
        self.assertIsNone(self.m.interpretar('Agora uma foto'))

    def test_palavra_estranha_desconta(self):
        limpa = self.m.nota('Mostra o seu status', 'status', '')
        self.assertLess(self.m.nota('Mostra o seu status da galáxia', 'status', ''), limpa)

    def test_argumento_nao_desconta(self):
        a = self.m.nota('Busca artigos sobre grafeno', 'artigos', 'grafeno')
        self.assertEqual(a, self.m.nota('Busca artigos sobre ornitorrinco', 'artigos', 'ornitorrinco'))

    def test_so_recusa_nunca_troca(self):
        for f, _ in PARES + [(c, 0) for c in COMUM[:6]]:
            r = self.m.interpretar(f)
            self.assertIn(r, (None, self.m.leitor.interpretar(f)))

    def test_vazio(self):
        self.assertIsNone(self.m.interpretar(''))


if __name__ == '__main__':
    unittest.main()
