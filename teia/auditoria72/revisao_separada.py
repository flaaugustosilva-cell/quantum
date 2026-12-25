"""Revisão de 80de61d com oráculo plano.

Da raiz:
    mkdir -p build
    gcc -O3 -fopenmp -shared -fPIC paralelo260.c -o build/paralelo260.so
    PYTHONPATH=. python -B -S auditoria72/revisao_separada.py
"""
from itertools import repeat
from pathlib import Path
import unittest
from unittest.mock import patch

from teia710 import LoteTriado
from teia720 import LoteSensivelAoGrau


BIBLIOTECA = Path("build/paralelo260.so")


def estado_plano(nos, arestas, inicio, rodadas):
    estado = [inicio.get(no, 0) for no in range(nos)]
    for _ in range(rodadas):
        soma = [valor - 1 for valor in estado]
        for origem, destino, sinal in arestas:
            soma[destino] += sinal * estado[origem]
        estado = [max(0, min(3, valor)) for valor in soma]
    empacotado = bytearray((nos + 3) // 4)
    for i, valor in enumerate(estado):
        empacotado[i // 4] |= valor << (2 * (i % 4))
    return bytes(empacotado)


class ControleGrau(unittest.TestCase):
    def verificar_grafo(self, nos, pares_grau, mascaras, limiar):
        arestas = []
        for no, grau in pares_grau:
            # Inclui autoarestas e as duas polaridades para pares repetidos.
            arestas.extend((no, (no + i // 2) % nos, (-1, 1)[i % 2])
                           for i in range(grau))
        arestas += [(1, 2, 1)]
        arestas.reverse()
        self.assertEqual(max(64, (nos + len(arestas)) // 128), limiar)
        sementes = [{}] + [{no: v} for no in (0, 1, 2, 3, nos - 1) for v in (1, 2, 3)]
        for biblioteca in (None, BIBLIOTECA):
            lote = LoteSensivelAoGrau(nos, arestas, biblioteca=biblioteca)
            self.assertEqual(lote._mascaras_grau, mascaras if biblioteca else ())
            estados = tuple(lote.estado(dados) for dados in sementes)
            caminhos = []
            original = LoteTriado._propagar

            def observar(self, estado, rodadas, estrategia):
                caminhos.append(estrategia)
                return original(self, estado, rodadas, estrategia)

            for rodadas in (1, 4, 8):
                esperado = tuple(estado_plano(nos, arestas, dados, rodadas)
                                 for dados in sementes)
                with patch.object(LoteTriado, "_propagar", observar):
                    self.assertEqual(lote.propagar(estados, rodadas), esperado)
                hubs = {no for no, grau in pares_grau if grau >= limiar}
                self.assertEqual(caminhos, ["csr" if biblioteca and hubs & dados.keys()
                                           else "adaptativa" for dados in sementes])
                caminhos.clear()
                for estrategia in ("csr", "esparsa"):
                    self.assertEqual(lote.propagar(reversed(estados), rodadas,
                                                   estrategia=estrategia,
                                                   trabalhadores=4 if biblioteca else 1),
                                     esperado[::-1])

    def test_mascara_combinada_vizinho_e_byte_final(self):
        self.verificar_grafo(67, [(0, 64), (2, 65), (3, 63), (66, 64)],
                             ((0, 0b00110011), (16, 0b00110000)), 64)

    def test_limiar_escalado_com_grau_assinado(self):
        self.verificar_grafo(9001, [(0, 71), (2, 72), (3, 73), (9000, 73)],
                             ((0, 0b11110000), (2250, 0b00000011)), 72)

    def test_padding_e_lote_ilimitado(self):
        lote = LoteSensivelAoGrau(67, [(66, i, 1) for i in range(64)], biblioteca=BIBLIOTECA)
        estado = lote.estado({66: 3})
        with self.assertRaises(ValueError):
            lote.propagar([estado[:-1] + b"\xff"], 1)
        with self.assertRaises(ValueError):
            lote.propagar(repeat(estado), 1)
        self.assertEqual(len(lote.propagar(repeat(estado, 64), 1)), 64)


if __name__ == "__main__":
    unittest.main()
