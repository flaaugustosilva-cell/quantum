import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / 'auditoria108'))
from papeis import Instancia  # noqa: E402
from teia1080 import Aprendiz, desmarcar, marcar  # noqa: E402


class TesteMarcas(unittest.TestCase):
    def test_ida_e_volta(self):
        t = 'falta saber a velocidade final. Supondo que não mude, o período final será 2 s.'
        self.assertEqual(marcar(t), 'falta saber a velocidade final. ⇑supondo que não mude, o período final será 2 s.')
        self.assertEqual(desmarcar(marcar(t)), t)


class TesteEscrita(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = Aprendiz(Instancia(5).treino)

    def test_falta_com_papeis_novos(self):
        # No treino só o período falta; aqui falta o comprimento de onda e calcula-se a velocidade.
        self.assertEqual(self.m.escrever('falta(λ;cond(v;q(0,08;m/s)))'),
                         'Falta saber o comprimento de onda final. Supondo que não mude, a velocidade final será 0,08 m/s.')

    def test_premissa_nova(self):
        self.assertEqual(self.m.escrever('com(f;valor(λ;igual(div(q(20;m/s);q(10;Hz));q(2;m))))'),
                         'Com a frequência constante, o comprimento de onda final é 20 m/s ÷ 10 Hz = 2 m.')

    def test_nao_sei(self):
        self.assertIsNone(self.m.escrever('pergunta(λ)'))

    def test_deterministico_e_leve(self):
        self.assertEqual(Aprendiz(Instancia(5).treino).escritor.moldes, self.m.escritor.moldes)
        self.assertLess(self.m.bytes_modelo(), 65536)


if __name__ == '__main__':
    unittest.main()
