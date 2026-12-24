"""Controles da v71 351473a.

Da raiz, compile e execute:
    mkdir -p build
    gcc -O3 -fopenmp -shared -fPIC paralelo260.c -o build/paralelo260.so
    PYTHONPATH=. python -B -S auditoria71/revisao_separada.py
"""
from functools import wraps
from itertools import repeat
from pathlib import Path
import unittest
from unittest.mock import patch

from teia680 import LoteRelacional
from teia710 import LoteTriado


BIBLIOTECA = Path("build/paralelo260.so")


def oraculo(nos, arestas, ativacoes, rodadas):
    valores = [ativacoes.get(i, 0) for i in range(nos)]
    for _ in range(rodadas):
        soma = [v - 1 for v in valores]
        for origem, destino, sinal in arestas:
            soma[destino] += sinal * valores[origem]
        valores = [max(0, min(3, v)) for v in soma]
    resultado = bytearray((nos + 3) // 4)
    for i, valor in enumerate(valores):
        resultado[i // 4] |= valor << (2 * (i % 4))
    return bytes(resultado)


class TriagemSeparada(unittest.TestCase):
    def test_fronteira_byte_ocupado_e_grau_alto(self):
        for nos in (37, 1153):
            limiar = max(8, nos // 128)
            ultimo = nos - 1
            arestas = [(0, i, 1 if i % 3 else -1) for i in range(1, nos)]
            arestas.extend([(ultimo, ultimo, 1), (ultimo, 0, -1), (0, ultimo, -1)])
            arestas = sorted(set(arestas), reverse=True)
            inicios = [
                {},
                {0: 3},
                dict.fromkeys(range(limiar * 4), 3),
                dict.fromkeys(range(0, limiar * 4, 4), 2),
                {**dict.fromkeys(range(0, limiar * 4, 4), 2), ultimo: 3},
            ]
            esperado = tuple(oraculo(nos, arestas, dados, 4) for dados in inicios)
            for biblioteca in (None, BIBLIOTECA):
                lote = LoteTriado(nos, arestas, biblioteca=biblioteca)
                estados = tuple(lote.estado(valores) for valores in inicios)
                caminhos = []
                original = LoteRelacional._propagar

                @wraps(original)
                def registrar(self, estado, rodadas, estrategia):
                    caminhos.append(estrategia)
                    return original(self, estado, rodadas, estrategia)

                with patch.object(LoteRelacional, "_propagar", registrar):
                    self.assertEqual(lote.propagar(estados, 4), esperado)
                self.assertEqual(caminhos, ["adaptativa"] * 4
                                 + ["csr" if biblioteca else "adaptativa"])
                for estrategia in ("esparsa", "csr", "adaptativa"):
                    cpus = 4 if biblioteca else 1
                    self.assertEqual(lote.propagar(reversed(estados), 4,
                                                   estrategia=estrategia,
                                                   trabalhadores=cpus), esperado[::-1])

    def test_limites_preservados(self):
        lote = LoteTriado(37, [], biblioteca=BIBLIOTECA)
        estado = lote.estado({36: 3})
        with self.assertRaises(ValueError):
            lote.propagar([estado[:-1] + b"\xfc"], 1)
        with self.assertRaises(ValueError):
            lote.propagar(repeat(estado), 1)
        self.assertEqual(lote.propagar([estado], 1), (lote.estado({36: 2}),))


if __name__ == "__main__":
    unittest.main()
