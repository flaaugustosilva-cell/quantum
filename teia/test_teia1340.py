import json
import pathlib
import unittest

from teia1310 import Leitor
from teia1330 import Biblioteca
from teia1340 import Abertas, _parente

AQUI = pathlib.Path(__file__).resolve().parent
TEXTOS = (
    ('Observação', 'Ato de examinar um fenômeno com os sentidos.'),
    ('Interpretação', 'Significado que damos ao que percebemos.'),
    ('Empirismo', 'Corrente que vê a experiência e a observação como fontes do conhecimento.'),
    ('', 'O gelo flutua na água porque é menos denso do que ela.'),
    ('', 'A ponte caiu porque o vento forte balançou os cabos.'),
    ('Racionalismo', 'Corrente que dá à razão o papel central no conhecimento.'),
)


class TestAbertas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p3 = json.loads((AQUI / 'auditoria133' / 'pesos.json').read_text())
        p4 = json.loads((AQUI / 'auditoria134' / 'pesos.json').read_text())
        b = Biblioteca(Leitor.abrir(AQUI / 'auditoria131' / 'modelo.json.gz'), p3['pesos'], p3['certeza'], p3['moldura'])
        for k, (titulo, texto) in enumerate(TEXTOS):
            b.guardar(str(k), texto, titulo)
        cls.a = Abertas(b, p4['pesos'], p4['certeza'])

    def test_diferenca_mostra_os_dois_termos(self):
        self.assertEqual(self.a.responder('Qual a diferença entre observar e interpretar?'), [0, 1])
        self.assertEqual(self.a.responder('o que separa o empirismo do racionalismo?'), [2, 5])
        self.assertIsNone(self.a.responder('Qual a diferença entre observar e cozinhar?'))

    def test_como_se_chama(self):
        self.assertEqual(self.a.responder('Como chama a corrente que parte da experiência e da observação?'), [2])

    def test_pergunta_aberta(self):
        self.assertEqual(self.a.responder('Por que o gelo flutua na água?'), [3])
        self.assertEqual(self.a.responder('Por que a ponte caiu com o vento?'), [4])

    def test_cala(self):
        for q in ('Bom dia!', '', 'Quem ganhou o jogo ontem?', 'Por que o céu é azul?'):
            self.assertIsNone(self.a.responder(q), q)

    def test_parente(self):
        self.assertTrue(_parente('confirmar', 'confirmacao'))
        self.assertTrue(_parente('refutar', 'refutacao'))
        self.assertFalse(_parente('paradoxo', 'paradigma'))
        self.assertFalse(_parente('realismo', 'realidade'))


if __name__ == '__main__':
    unittest.main()
