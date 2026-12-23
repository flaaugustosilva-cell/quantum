"""Testes da v111: pedidos em português para comandos do QUANTUM."""
import unittest

from teia1110 import CONVERSA, Interprete, forma, palavras

TREINO = [
    ('Pesquisa na internet sobre grafeno.', 'pesquisar grafeno'),
    ('Pesquisa na internet sobre energia solar.', 'pesquisar energia solar'),
    ('Busca na web sobre vulcões ativos.', 'pesquisar vulcões ativos'),
    ('Procura na Wikipédia sobre abelhas.', 'wikipedia abelhas'),
    ('Procura na Wikipédia sobre buracos negros.', 'wikipedia buracos negros'),
    ('O que a Wikipédia diz sobre fotossíntese?', 'wikipedia fotossíntese'),
    ('Cria uma nota chamada compras.', 'criar nota compras'),
    ('Cria uma nota chamada metas do ano.', 'criar nota metas do ano'),
    ('Confere o arquivo foto3.jpg da pasta Downloads.', 'conferir arquivo foto3.jpg'),
    ('Confere o arquivo setup12.exe da pasta Downloads.', 'conferir arquivo setup12.exe'),
    ('Qual é a sua versão?', 'versao'),
    ('Me diz a versão do QUANTUM.', 'versao'),
    ('Como está o meu computador?', 'sistema'),
    ('Quanto de memória o computador está usando?', 'sistema'),
    ('Me conta uma piada.', CONVERSA),
    ('Bom dia!', CONVERSA),
]


class TestPalavras(unittest.TestCase):
    def test_pontuacao_de_borda_sai_e_marca_fim(self):
        self.assertEqual(palavras('Lê isto: https://a.b/c1 agora!'),
                         [('Lê', False), ('isto', True), ('https://a.b/c1', False), ('agora', True)])

    def test_forma(self):
        self.assertEqual(forma('células-tronco'), 'a')
        self.assertEqual(forma('foto3.jpg'), '9a')
        self.assertEqual(forma('2021'), '9')


class TestInterprete(unittest.TestCase):
    def setUp(self):
        self.m = Interprete(TREINO)

    def test_nomes_de_comando_com_duas_palavras(self):
        self.assertEqual(self.m._separar('criar nota metas do ano', self.m._nomes(TREINO)), ('criar nota', 'metas do ano'))
        self.assertIn('criar nota', self.m.com_argumento)
        self.assertNotIn('versao', self.m.com_argumento)

    def test_argumento_novo_e_copiado(self):
        self.assertEqual(self.m.interpretar('Pesquisa na internet sobre placas tectônicas.'), 'pesquisar placas tectônicas')
        self.assertEqual(self.m.interpretar('Cria uma nota chamada viagem.'), 'criar nota viagem')
        self.assertEqual(self.m.interpretar('Confere o arquivo contrato7.pdf da pasta Downloads.'),
                         'conferir arquivo contrato7.pdf')

    def test_tema_do_treino_nao_vira_pista(self):
        # "grafeno" só apareceu como argumento de pesquisar: na Wikipédia continua sendo argumento.
        self.assertEqual(self.m.interpretar('Procura na Wikipédia sobre grafeno.'), 'wikipedia grafeno')

    def test_comando_sem_argumento_e_conversa(self):
        self.assertEqual(self.m.interpretar('Qual é a sua versão?'), 'versao')
        self.assertEqual(self.m.interpretar('Bom dia!'), CONVERSA)

    def test_nao_sei_quando_nada_apoia(self):
        self.assertIsNone(self.m.interpretar('Xyzw qwerty plimp.'))

    def test_argumento_em_lugar_nao_aprendido_e_nao_sei(self):
        self.assertIsNone(self.m.interpretar('Cria uma nota.'))

    def test_dois_lugares_possiveis_e_nao_sei(self):
        # "de" é palavra da moldura e também vem antes de argumento: o trecho fica partido em dois.
        m = Interprete(TREINO + [('Procura na Wikipédia algo de fotossíntese.', 'wikipedia fotossíntese'),
                                 ('Procura na Wikipédia sobre história do Brasil.', 'wikipedia história do Brasil')])
        self.assertIsNone(m.interpretar('Procura na Wikipédia sobre reciclagem de plástico.'))

    def test_argumento_maior_que_o_do_treino_e_nao_sei(self):
        self.assertIsNone(self.m.interpretar('Procura na Wikipédia sobre reciclagem de plástico.'))

    def test_palavra_repartida_vale_menos(self):
        # "computador" está em duas frases de sistema; "agora" numa só de status: vence sistema.
        m = Interprete(TREINO + [('Qual modelo você usa agora?', 'status'), ('Mostra o seu status.', 'status')])
        self.assertEqual(m._pelas_palavras('Me mostra o computador agora.'), 'sistema')

    def test_palavras_e_pedacos_discordando_e_nao_sei(self):
        self.m._pelas_palavras = lambda frase: 'versao'
        self.m._pelos_pedacos = lambda frase: 'sistema'
        self.assertIsNone(self.m._decidir('qualquer coisa'))

    def test_bytes_modelo_pequeno(self):
        self.assertLess(self.m.bytes_modelo(), 20000)


if __name__ == '__main__':
    unittest.main()
