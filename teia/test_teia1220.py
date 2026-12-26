import unittest

import teia1220 as T

TEXTO = ('O gato dorme no telhado quente da casa. O gato gosta de telhado quente e de sol. '
         'A chuva molha a rua e enche o rio. O rio cheio transborda quando a chuva continua. ')


class TestTeia1220(unittest.TestCase):
    def setUp(self):
        self.e = T.Estudante()
        self.e.ler(T.frases(TEXTO), atual=True)

    def test_frases_descarta_lixo(self):
        self.assertEqual(len(T.frases(TEXTO)), 4)
        self.assertEqual(T.frases('12 34 56 78 90. Curta demais.'), [])

    def test_raizes_sem_acento(self):
        self.assertEqual(T.raizes('Percepção, percepções'), ['percep', 'percep'])

    def test_responde_pelo_que_leu(self):
        i, p, _ = self.e.responder('O que faz o rio transbordar?', ['o telhado quente', 'a chuva que continua'])
        self.assertEqual(i, 1)
        self.assertGreater(p, .5)

    def test_ordem_das_alternativas_nao_muda(self):
        ops = ['o telhado quente', 'a chuva que continua']
        a = self.e.responder('Onde dorme o gato?', ops)[0]
        b = self.e.responder('Onde dorme o gato?', ops[::-1])[0]
        self.assertEqual(ops[a], ops[::-1][b])

    def test_sem_leitura_nao_quebra(self):
        self.assertEqual(T.Estudante().responder('?', ['', ''])[0], 0)

    def test_escreve_so_frases_lidas(self):
        fs = T.frases(TEXTO)
        self.assertIn(self.e.escrever('chuva e rio', fs, 1), fs)

    def test_autotreino_repete_igual(self):
        def treino():
            e = T.Estudante()
            e.ler([f'O item {a} fica perto do item {a + 1} na lista grande.' for a in range(90)])
            return e.treinar(n=20, voltas=3), e.pesos
        self.assertEqual(treino(), treino())


if __name__ == '__main__':
    unittest.main()
