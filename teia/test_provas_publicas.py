import pathlib
import random
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / 'provas_publicas'))
import montar


class TestMontar(unittest.TestCase):
    TEXTO = 'O navio saiu de Santos em maio. Ele levava café para a Europa. A viagem durou vinte dias.'

    def test_frase_certa(self):
        q = montar.questao('x', 'O que o navio levava?', self.TEXTO, self.TEXTO.index('café'), 'café')
        self.assertEqual(q['certa'], 1)

    def test_resposta_fora_do_lugar_e_texto_de_uma_frase_saem(self):
        self.assertIsNone(montar.questao('x', '?', self.TEXTO, 0, 'café'))
        self.assertIsNone(montar.questao('x', '?', 'Só uma frase aqui com café.', 23, 'café'))

    def test_sem_resposta_nao_traz_a_resposta(self):
        qs = [montar.questao('x', 'O que levava?', self.TEXTO, self.TEXTO.index('café'), 'café'),
              montar.questao('x', 'Quem?', 'A aula começou cedo. Maria abriu a porta.', 21, 'Maria')]
        saida = montar.sem_resposta(qs, random.Random(1))
        self.assertEqual(len(saida), 2)
        for q in saida:
            self.assertIsNone(q['certa'])
            self.assertNotIn(q['resposta'].lower(), q['texto'].lower())


if __name__ == '__main__':
    unittest.main()
