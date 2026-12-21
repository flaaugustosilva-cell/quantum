from itertools import repeat
from unittest import TestCase

from teia740 import RegraDeComposicao, Teia


class DerivacaoContextualTest(TestCase):
    def setUp(self):
        self.db = Teia.abrir_registro_com_derivacao()
        self.addCleanup(self.db.close)
        self.regra = RegraDeComposicao('R', 'S', 'T')
        self.chave = ('local', 'a', 'T', 'b')

    def consultar(self):
        return self.db.consultar_derivacao(self.chave, [self.regra])

    def test_revisao_e_prova_sem_escrita(self):
        self.db.observar_lote([
            ('R', ('local', 'a', 'R', 'x'), 1, 'F'),
            ('S', ('vizinho', 'x', 'S', 'b'), 1, 'G'),
        ])
        self.assertEqual(self.consultar().estado, 'desconhecida')
        self.db.observar_lote([('S2', ('local', 'x', 'S', 'b'), 1, 'G')])
        resultado = self.consultar()
        self.assertEqual(resultado.estado, 'derivada')
        self.assertEqual([(p.identificador, p.fonte) for p in resultado.prova.premissas],
                         [('R', 'F'), ('S2', 'G')])
        self.assertEqual(self.db.consultar(self.chave).estado, 'desconhecida')
        self.db.revisar('V', 'S2', ativa=False, autor='A', motivo='M')
        self.assertEqual(self.consultar().estado, 'desconhecida')
        self.db.revisar('W', 'S2', ativa=True, autor='A', motivo='M')
        self.assertEqual(self.consultar(), resultado)
        self.db.observar('N', self.chave, -1, fonte='G')
        self.assertIsNone(self.consultar().prova)
        self.assertEqual(self.consultar().estado, 'refutada')

    def test_limite_explicito_e_iteravel_de_regras_limitado(self):
        lote = [('E'+str(i), ('local', 'a', 'R', f'{i:03}'), 1, 'F') for i in range(257)]
        for i in range(0, len(lote), 128):
            self.db.observar_lote(lote[i:i+128])
        self.db.observar('S', ('local', '256', 'S', 'b'), 1, fonte='G')
        self.assertEqual(self.consultar().estado, 'limite')
        self.db.observar('S2', ('local', '000', 'S', 'b'), 1, fonte='G')
        self.assertEqual(self.consultar().estado, 'derivada')
        with self.assertRaises(ValueError):
            self.db.consultar_derivacao(self.chave, repeat(self.regra))
