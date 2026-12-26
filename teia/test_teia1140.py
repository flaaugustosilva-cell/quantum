"""Testes da v114: palavras gerais (cortesia) são aprendidas e ignoradas."""
import unittest

from teia1110 import CONVERSA
from teia1140 import Leitor

BASE = [
    ('Pesquisa na internet sobre grafeno.', 'pesquisar grafeno'),
    ('Pesquisa na internet sobre energia solar.', 'pesquisar energia solar'),
    ('Procura na Wikipédia sobre abelhas.', 'wikipedia abelhas'),
    ('O que a Wikipédia diz sobre fotossíntese?', 'wikipedia fotossíntese'),
    ('Cria uma nota chamada contas do mês.', 'criar nota contas do mês'),
    ('Cria uma nota chamada compras.', 'criar nota compras'),
    ('Qual é a sua versão?', 'versao'),
    ('Me diz a versão do QUANTUM.', 'versao'),
    ('Como está o meu computador?', 'sistema'),
    ('Mostra a memória do computador.', 'sistema'),
    ('Qual modelo você usa agora?', 'status'),
    ('Mostra o seu status.', 'status'),
    ('Me conta uma piada.', CONVERSA),
    ('Bom dia!', CONVERSA),
]
CORTESIA = [('Por favor, ' + f[0].lower() + f[1:], a) for f, a in BASE[::2]] + \
           [(f[:-1] + ', por favor' + f[-1], a) for f, a in BASE[1::2]]


class TestLeitor(unittest.TestCase):
    def setUp(self):
        self.m = Leitor(BASE + CORTESIA)

    def test_cortesia_vira_palavra_geral(self):
        self.assertIn('favor', self.m.gerais)
        self.assertIn('por', self.m.gerais)
        self.assertNotIn('wikipédia', self.m.gerais)

    def test_cortesia_em_lugar_novo_nao_atrapalha(self):
        self.assertEqual(self.m.interpretar('Pesquisa, por favor, na internet sobre vulcões.'), 'pesquisar vulcões')
        self.assertEqual(self.m.interpretar('Qual é a sua versão, por favor?'), 'versao')

    def test_palavra_geral_no_meio_do_argumento_fica(self):
        self.assertEqual(self.m.interpretar('Cria uma nota chamada metas do ano, por favor.'), 'criar nota metas do ano')

    def test_palavra_geral_na_ponta_do_argumento_sai(self):
        self.assertEqual(self.m.interpretar('Pesquisa na internet sobre, por favor, grafeno.'), 'pesquisar grafeno')

    def test_nao_sei_continua(self):
        self.assertIsNone(self.m.interpretar('Xyzw qwerty plimp, por favor.'))

    def test_bytes_modelo(self):
        self.assertLess(self.m.bytes_modelo(), 60000)


if __name__ == '__main__':
    unittest.main()
