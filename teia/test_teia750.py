from itertools import repeat
from unittest import TestCase

from teia740 import RegraDeComposicao
from teia750 import RegistroComExcecao


class ExcecaoAprendidaTest(TestCase):
    def setUp(self):
        self.db = RegistroComExcecao()
        self.addCleanup(self.db.close)
        self.regra = RegraDeComposicao('R', 'S', 'T')

    def exemplo(self, nome, contexto, marca=False):
        a, x, b = (nome + sufixo for sufixo in 'axb')
        self.db.observar_lote([
            (nome+'R', (contexto, a, 'R', x), 1, 'F'),
            (nome+'S', (contexto, x, 'S', b), 1, 'G'),
        ])
        if marca:
            self.db.observar(nome+'M', (contexto, x, 'tipo', 'excecao'), 1, fonte='M')
        return contexto, a, 'T', b

    def test_aprende_e_reavalia_a_excecao(self):
        exemplos = [(self.exemplo(str(i), str(i % 2), i >= 3), i < 3) for i in range(6)]
        modelo = self.db.ajustar_excecao(self.regra, 'tipo', exemplos)
        self.assertEqual(modelo.valor, 'excecao')
        chave = self.exemplo('nova', 'novo', True)
        leitura = self.db.consultar_com_excecao(chave, modelo)
        self.assertEqual(leitura.estado, 'abstencao_excecao')
        self.assertEqual(leitura.marcador.identificador, 'novaM')
        self.db.revisar('off', 'novaM', ativa=False, autor='A', motivo='M')
        self.assertEqual(self.db.consultar_com_excecao(chave, modelo).estado, 'derivada')
        self.assertEqual(self.db.consultar(chave).estado, 'desconhecida')

    def test_falta_de_suporte_e_limite(self):
        exemplo = (self.exemplo('a', 'unico', True), False)
        modelo = self.db.ajustar_excecao(self.regra, 'tipo', [exemplo])
        self.assertIsNone(modelo.valor)
        with self.assertRaises(ValueError):
            self.db.ajustar_excecao(self.regra, 'tipo', repeat(exemplo))
