"""Testes da v115: palavras neutras, forma do argumento, marca do comando e argumento novo."""
import unittest

from teia1110 import CONVERSA
from teia1150 import Leitor, acrescimo, sinais

BASE = [
    ('Pesquisa na internet sobre grafeno.', 'pesquisar grafeno'),
    ('Pesquisa na internet sobre energia solar.', 'pesquisar energia solar'),
    ('Procura na internet notícias do Brasil.', 'pesquisar notícias do Brasil'),
    ('Procura na Wikipédia sobre abelhas.', 'wikipedia abelhas'),
    ('O que a Wikipédia diz sobre fotossíntese?', 'wikipedia fotossíntese'),
    ('Abre a Wikipédia sobre vulcões.', 'wikipedia vulcões'),
    ('Cria uma nota chamada contas do mês.', 'criar nota contas do mês'),
    ('Cria uma nota chamada compras.', 'criar nota compras'),
    ('Anota numa nota com o nome viagem.', 'criar nota viagem'),
    ('Lê esta página: https://exemplo.com/a1', 'ler https://exemplo.com/a1'),
    ('Lê o conteúdo da página https://teste.org/b2', 'ler https://teste.org/b2'),
    ('Qual é a sua versão?', 'versao'),
    ('Me diz a versão do QUANTUM.', 'versao'),
    ('Como está o meu computador?', 'sistema'),
    ('Mostra a memória do computador.', 'sistema'),
    ('Qual modelo você usa agora?', 'status'),
    ('Mostra o seu status.', 'status'),
    ('Me conta uma piada.', CONVERSA),
    ('Bom dia!', CONVERSA),
]
CONTRASTE = [
    ('QUANTUM, como está o meu computador?', 'sistema'),
    ('Mostra o seu status de novo.', 'status'),
    ('Pesquisa na internet sobre grafeno hoje.', 'pesquisar grafeno'),
    ('Mostra a memória do computador, valeu.', 'sistema'),
]


class TestLeitor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = Leitor(BASE + CONTRASTE)

    def test_acrescimo(self):
        self.assertEqual(acrescimo(('a', 'b'), ('a', 'x', 'y', 'b')), ('x', 'y'))
        self.assertIsNone(acrescimo(('a', 'b'), ('a', 'x', 'c')))
        self.assertIsNone(acrescimo(('a', 'b'), ('a', 'b')))

    def test_sinais(self):
        self.assertEqual(sinais('CVE-2024'), {'a', '9', '-'})

    def test_trecho_neutro_aprendido_do_contraste(self):
        self.assertIn(('de', 'novo'), self.m.neutras)
        self.assertEqual(self.m.interpretar('Pesquisa na internet sobre abelhas de novo.'), 'pesquisar abelhas')
        self.assertEqual(self.m.interpretar('Cria uma nota chamada receitas hoje.'), 'criar nota receitas')

    def test_neutra_so_do_comeco_fica_no_argumento(self):
        self.assertEqual(self.m.interpretar('Cria uma nota chamada projeto quantum.'), 'criar nota projeto quantum')

    def test_neutra_depois_de_ligacao_fica(self):
        m = Leitor(BASE + CONTRASTE)
        m.ligacoes = {'de'}
        ps = [('notícias', False), ('de', False), ('hoje', True)]
        self.assertEqual(m._sem_neutras(ps), ps)

    def test_wikipedia_com_dois_lugares(self):
        self.assertEqual(self.m.interpretar('Abre a Wikipédia sobre grafeno.'), 'wikipedia grafeno')

    def test_marca_impede_outro_comando(self):
        self.assertEqual(self.m.marcas.get('wikipédia'), 'wikipedia')
        self.assertIn(self.m.interpretar('Pesquisa na Wikipédia sobre grafeno.'), ('wikipedia grafeno', None))

    def test_link_achado_pela_forma(self):
        self.assertEqual(self.m.interpretar('Lê esta página inteirinha https://novo.net/c3'), 'ler https://novo.net/c3')

    def test_numeros_estranhos_nao_quebram(self):
        self.assertIsNone(self.m.interpretar('Compara 1,2,3 e 4,5,6.'))
        self.assertIsNone(self.m.interpretar(''))
        self.assertIsNone(self.m.interpretar('...'))

    def test_nao_sei_continua(self):
        self.assertIsNone(self.m.interpretar('Xyzw qwerty plimp.'))

    def test_bytes_modelo(self):
        self.assertLess(self.m.bytes_modelo(), 60000)


if __name__ == '__main__':
    unittest.main()
