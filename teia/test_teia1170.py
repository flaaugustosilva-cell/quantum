"""Testes da v117: anotação, trechos, marcação dos detalhes e modelo salvo."""
from pathlib import Path
import tempfile
import unittest

from teia1170 import Leitor, forma, ler_anotados, tracos, trechos

EXEMPLOS = []
for hora in ('oito', 'nove', 'dez', 'sete'):
    EXEMPLOS += [(['acorda-me', 'às', hora, 'horas'], ['O', 'O', 'B-time', 'I-time'], 'alarme'),
                 (['alarme', 'para', 'as', hora, 'horas'], ['O', 'O', 'O', 'B-time', 'I-time'], 'alarme')]
for nome in ('ana', 'rui', 'maria', 'joão'):
    EXEMPLOS += [(['liga', 'para', 'a', nome], ['O', 'O', 'O', 'B-person'], 'ligar'),
                 (['telefona', 'ao', nome], ['O', 'O', 'B-person'], 'ligar')]


class TestLeitor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = Leitor(EXEMPLOS)

    def test_trechos(self):
        self.assertEqual(trechos(['O', 'B-a', 'I-a', 'B-a', 'O']), {(1, 3, 'a'), (3, 4, 'a')})
        self.assertEqual(trechos([]), set())

    def test_forma(self):
        self.assertEqual([forma(p) for p in ('2025', 'CVE-20', 'maçã')], ['9', 'a-9', 'a'])

    def test_tracos_sem_intencao(self):
        self.assertFalse(any(t[0] in 'ijk' for t in tracos(['oi'], 0, None)))

    def test_detalhe_nunca_visto(self):
        r = self.m.ler('acorda-me às onze horas')
        self.assertEqual((r['intencao'], r['detalhes']), ('alarme', [('time', 'onze horas')]))
        self.assertEqual(self.m.ler('telefona ao pedro')['detalhes'], [('person', 'pedro')])

    def test_frase_vazia(self):
        self.assertEqual(self.m.ler('  '), {'intencao': None, 'detalhes': [], 'certeza': False})

    def test_calibrar_sem_erro_permitido(self):
        self.m.calibrar(EXEMPLOS, 0)
        self.assertFalse(self.m.ler('xyzw plimp')['certeza'])

    def test_salvar_e_abrir(self):
        with tempfile.TemporaryDirectory() as p:
            self.m.salvar(Path(p) / 'm.gz')
            n = Leitor.abrir(Path(p) / 'm.gz')
        for ps, _, _ in EXEMPLOS:
            self.assertEqual(n.ler(' '.join(ps)), self.m.ler(' '.join(ps)))

    def test_anotacao_oficial(self):
        dev = ler_anotados('dev')
        self.assertEqual(len(dev), 2033)
        self.assertTrue(all(len(ps) == len(ms) for ps, ms, _ in dev))


if __name__ == '__main__':
    unittest.main()
