import os
import unittest
from unittest.mock import patch

from teia710 import LoteTriado
from teia720 import Teia


class TriagemDeGrauTest(unittest.TestCase):
    def test_mascara_respeita_campos_e_preserva_os_caminhos(self):
        arestas = [(a, b, (-1 if b % 3 == 0 else 1))
                   for a in (0, 2) for b in range(4, 70)]
        biblioteca = os.environ.get('TEIA_NATIVE')
        lote = Teia.preparar_lote_sensivel_ao_grau(70, arestas, biblioteca=biblioteca)
        estados = tuple(lote.estado({i: 3}) for i in range(4))
        esperado = lote.propagar(estados, 4, estrategia='csr')
        self.assertEqual(lote.propagar(estados, 4), esperado)
        self.assertEqual(lote.propagar(reversed(estados), 4), esperado[::-1])
        self.assertEqual(lote.propagar(estados, 4, estrategia='esparsa'), esperado)
        with patch.object(LoteTriado, '_propagar', return_value=b'') as propagar:
            lote.propagar(estados, 1)
            estrategias = [c.args[-1] for c in propagar.call_args_list]
            self.assertEqual(estrategias, ['csr', 'adaptativa', 'csr', 'adaptativa']
                             if biblioteca else ['adaptativa'] * 4)
        with self.assertRaises(ValueError):
            lote.propagar([b'\xff' * 18], 1)
