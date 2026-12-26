import os
import tempfile
import unittest

from teia1310 import Leitor, classe, frases, pistas, Trecho


class TestLeitor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exemplos = []
        for k, (nome, cidade) in enumerate([('Ana', 'Santos'), ('Bruno', 'Recife'), ('Carla', 'Natal'), ('Davi', 'Belém')] * 5):
            texto = f'{nome} gosta muito de ler. Essa pessoa nasceu em {1950 + k}. Hoje mora em {cidade} com a família.'
            cls.exemplos += [(f'Quando {nome} nasceu?', texto, 1), (f'Onde {nome} mora hoje?', texto, 2)]
        cls.m = Leitor()
        cls.m.contar(cls.exemplos, minimo=1)
        cls.m.treinar(cls.exemplos, minimo=1)

    def test_acha_a_frase(self):
        texto = 'O museu abre cedo. Ele nasceu em 1980 na serra. A praia fica longe daqui.'
        self.assertEqual(self.m.responder('Quando ele nasceu?', texto), 1)

    def test_nao_sei_quando_nada_cobre_a_pergunta(self):
        m = Leitor()
        m.__dict__.update(self.m.__dict__)
        m.corte = .2
        self.assertIsNone(m.responder('Quantos planetas existem?', 'O gato dormiu bem. A chuva parou cedo.'))

    def test_guardar_e_abrir_da_o_mesmo(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = os.path.join(pasta, 'm.gz')
            self.m.salvar(caminho)
            outro = Leitor.abrir(caminho)
        for p, t, _ in self.exemplos:
            self.assertEqual(outro.responder(p, t), self.m.responder(p, t))

    def test_textos_estranhos_nao_derrubam(self):
        for p, t in (('', ''), ('?', '...'), ('Que?', 'Uma frase só.'), ('Quem?', '\n\n\n')):
            self.assertIn(self.m.responder(p, t), range(len(frases(t))))

    def test_classe_e_pistas(self):
        self.assertEqual(classe(Trecho('Por que o céu é azul?'))[0], 'porque')
        self.assertEqual(classe(Trecho('Em que ano foi?'))[0], 'que')
        self.assertIn('ano', pistas(Trecho('Quando foi?'), Trecho('Foi em 1998.')))


if __name__ == '__main__':
    unittest.main()
