from pathlib import Path
import unittest

from teia1230 import Aluna
from teia1240 import Escritora
from teia1250 import Escritora2, ler_causas, partir, sinais_do_texto, sinal

AQUI = Path(__file__).resolve().parent


class TesteEscritora2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        a = Escritora.abrir(Aluna.abrir(AQUI / 'auditoria123' / 'modelo.gz'), AQUI / 'auditoria124' / 'modelo.gz')
        cls.m = Escritora2(a.aluna, a.verbos, ler_causas((AQUI / 'auditoria125' / 'causas.txt').read_text(encoding='utf-8')))
        cls.m.tipo = a.tipo

    def test_sinal_com_nao(self):
        self.assertEqual(sinal('não_recebi'), ('n', 'recebi'))
        self.assertIn(('n', 'recebi'), sinais_do_texto(['ainda não o recebi']))
        self.assertNotIn(('n', 'recebi'), sinais_do_texto(['recebi hoje']))

    def test_palavra_fraca_nao_puxa_causa(self):
        r = self.m.escrever('O livro chegou na data prevista mas veio com a capa amassada, acho que foi no transporte.')
        self.assertIn('loja ou da fábrica', r)
        self.assertNotIn('demorado', r)

    def test_nao_repete_a_conclusao(self):
        r = self.m.escrever('O quintal está molhado. Acho que choveu.')
        self.assertIn('lavado', r)

    def test_sem_sinal_diz_que_nao_sabe(self):
        self.assertIn('não sei dizer qual', self.m.escrever('O zíper da mochila sumido virou assunto. Acho que foi mágica.'))

    def test_verbo_novo_pelo_final(self):
        self.assertEqual(self.m.verbo_voce('testei'), 'testou')

    def test_junta_continuacao(self):
        self.assertEqual(partir('Veio um pó branco, que não sei o que é'), ['Veio um pó branco que não sei o que é'])

    def test_causas_bem_formadas(self):
        for fortes, _, causa, teste in self.m.causas:
            self.assertTrue(fortes and causa and teste)


if __name__ == '__main__':
    unittest.main()
