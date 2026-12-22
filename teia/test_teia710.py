import os
import unittest
from unittest.mock import patch

from teia680 import LoteRelacional
from teia710 import Teia


class TriagemTest(unittest.TestCase):
    def test_python_e_nativo_preservam_resultado_e_ordem(self):
        arestas = [(i, (i + 1) % 35, 1) for i in range(35)]
        for biblioteca in (None, os.environ.get('TEIA_NATIVE')):
            lote = Teia.preparar_lote_triado(35, arestas, biblioteca=biblioteca)
            estados = [lote.estado({0: 3}), lote.estado(dict.fromkeys(range(35), 3))]
            esperado = lote.propagar(estados, 4, estrategia='csr')
            self.assertEqual(lote.propagar(estados, 4), esperado)
            self.assertEqual(lote.propagar(reversed(estados), 4), esperado[::-1])
        with self.assertRaises(ValueError):
            lote.propagar([b'\xff' * 9], 1)

    def test_desvio_so_com_csr_nativo_e_atividade_acima_do_limiar(self):
        lote = Teia.preparar_lote_triado(35, [])
        estados = [lote.estado(dict.fromkeys(range(n), 3)) for n in (32, 33)]
        with patch.object(LoteRelacional, '_propagar', return_value=b'') as base:
            lote.propagar(estados, 1)
            self.assertEqual([c.args[-1] for c in base.call_args_list], ['adaptativa'] * 2)
            base.reset_mock()
            lote._nativo = True
            lote.propagar(estados, 1)
            self.assertEqual([c.args[-1] for c in base.call_args_list], ['adaptativa', 'csr'])
