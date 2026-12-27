from pathlib import Path
import gzip
import tempfile
import unittest

from teia1230 import Aluna
from teia1240 import Escritora, ler_causas, partir, pessoas

AQUI = Path(__file__).resolve().parent


class TesteEscritora(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.aluna = Aluna.abrir(AQUI / 'auditoria123' / 'modelo.gz')
        cls.m = Escritora.abrir(cls.aluna, AQUI / 'auditoria124' / 'modelo.gz')

    def test_partir(self):
        self.assertEqual(partir('Veio aberto, acho que caiu. Custou 3,50'), ['Veio aberto', 'acho que caiu', 'Custou 3,50'])
        self.assertEqual(partir('O copo parece que caiu'), ['O copo parece que caiu'])
        self.assertEqual(partir('... !'), [])

    def test_pessoas(self):
        def linha(forma, pessoa):
            return f'1\t{forma}\tfazer\tVERB\t_\tMood=Ind|Number=Sing|Person={pessoa}|Tense=Past|VerbForm=Fin\t0\troot\t_\t_'
        self.assertEqual(pessoas([linha('fiz', 1), linha('fez', 3)]), {'fiz': 'fez'})

    def test_causas(self):
        self.assertEqual(ler_causas('# nota\nluz casa | falte energia | olhe a rua\n'), [(['luz', 'casa'], 'falte energia', 'olhe a rua')])

    def test_tres_partes(self):
        r = self.m.escrever('O chão da sala estava molhado. Acho que choveu.')
        self.assertIn('Você percebeu que o chão da sala estava molhado', r)
        self.assertIn('concluiu que choveu', r)
        self.assertIn('Também pode ser que', r)

    def test_passa_para_voce(self):
        self.assertEqual(self.m.para_voce('Eu fiz isso com meu cabo'), 'você fez isso com seu cabo')

    def test_nao_inventa_causa(self):
        r = self.m.escrever('O zíper da mochila sumiu, acho que foi mágica.')
        self.assertTrue('não sei dizer qual' in r or 'Também pode ser que' in r)
        self.assertIsNone(self.m.outra(['xyz'], 'abc'))

    def test_sem_conclusao_e_vazio(self):
        self.assertIn('não tira uma conclusão', self.m.escrever('Vi uma luz se movendo no céu.'))
        self.assertIn('Não achei', self.m.escrever(''))

    def test_salvar_igual(self):
        # Compara o conteúdo: os bytes do .gz mudam com o compactador (zlib no Linux, zlib-ng no Windows).
        with tempfile.TemporaryDirectory() as p:
            self.m.salvar(Path(p) / 'm.gz')
            self.assertEqual(gzip.decompress((Path(p) / 'm.gz').read_bytes()),
                             gzip.decompress((AQUI / 'auditoria124' / 'modelo.gz').read_bytes()))


if __name__ == '__main__':
    unittest.main()
