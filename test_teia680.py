import os
import unittest

from teia680 import LoteRelacional, Teia


class LoteRelacionalTest(unittest.TestCase):
    def test_sinais_simultaneos_e_contextos(self):
        lote = Teia.preparar_lote_relacional(5, [(0, 4, 1), (1, 4, -1), (4, 4, 1)])
        inicio = (lote.estado({0: 3}), lote.estado({0: 3, 1: 3}), lote.estado({}))
        esperado = (lote.estado({0: 2, 4: 2}), lote.estado({0: 2, 1: 2}), lote.estado({}))
        for estrategia in ('esparsa', 'csr', 'adaptativa'):
            with self.subTest(estrategia=estrategia):
                self.assertEqual(lote.propagar(inicio, 1, estrategia=estrategia), esperado)
                self.assertEqual(lote.propagar(inicio[::-1], 1, estrategia=estrategia),
                                 esperado[::-1])

    def test_entrada_invalida_preserva_reuso(self):
        lote = LoteRelacional(1, [])
        with self.assertRaises(ValueError):
            lote.propagar([b'\x04'], 1)
        with self.assertRaises(ValueError):
            lote.propagar([b'\x03'] * 65, 1)
        self.assertEqual(lote.propagar([b'\x03'], 1), (b'\x02',))

    def test_equivalencia_com_biblioteca_quando_configurada(self):
        biblioteca = os.environ.get('TEIA_NATIVE')
        if biblioteca:
            lote = LoteRelacional(9, [(0, i, 1) for i in range(1, 9)], biblioteca=biblioteca)
            estados = [lote.estado({0: i}) for i in range(4)]
            esperado = lote.propagar(estados, 2, estrategia='esparsa')
            self.assertEqual(lote.propagar(estados, 2, trabalhadores=4), esperado)
