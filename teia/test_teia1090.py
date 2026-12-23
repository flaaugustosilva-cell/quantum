import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / 'auditoria109'))
from frases import Instancia  # noqa: E402
from teia1090 import Aprendiz  # noqa: E402


class TesteCoerencia(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = Aprendiz(Instancia(7).treino)

    def test_uma_pergunta_no_treino(self):
        self.assertEqual(self.m.perguntas_por_problema, [1])

    def test_frase_sem_dado_nao_vira_segunda_pergunta(self):
        base = ['Uma onda tem frequência de 5 Hz.', 'A velocidade inicial é 20 m/s.', 'A frequência dobra.',
                'A velocidade não muda.', 'O que acontece com o comprimento de onda?']
        self.assertEqual(self.m.responder(base), ('valor', 'λ', 2, ('v',)))
        # Uma frase sem conteúdo, mesmo parecida com pergunta, não muda a resposta.
        r = self.m.responder(['Faça a conta com calma.'] + base)
        self.assertIn(r, (('valor', 'λ', 2, ('v',)), None))

    def test_frase_estranha_sem_conteudo(self):
        base = ['Uma onda tem frequência de 5 Hz.', 'A velocidade inicial é 20 m/s.', 'A frequência dobra.',
                'A velocidade não muda.', 'O que acontece com o comprimento de onda?']
        self.assertEqual(self.m.responder(['Xyzzy plugh.'] + base), ('valor', 'λ', 2, ('v',)))
        # Um número desconhecido não é ignorado.
        self.assertIsNone(self.m.responder(['Xyzzy 3 plugh.'] + base))

    def test_sem_pergunta_nao_sei(self):
        self.assertIsNone(self.m.responder(['Uma onda tem frequência de 5 Hz.', 'A frequência dobra.']))

    def test_desenvolvimento(self):
        inst = Instancia(11)
        certos = sum(self.m.responder(p['frases']) == p['resposta'] for p in inst.teste())
        self.assertGreaterEqual(certos, 34)


if __name__ == '__main__':
    unittest.main()
