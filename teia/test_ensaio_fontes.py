"""Rodada 008: o que o leitor v134 aponta num roteiro fictício. Lê os pesos congelados, sem treinar nada.

A TEIA e o QUANTUM não se importam: este lado confere os índices gravados em `comparacao_teia.json`, e o outro
(`tests/test_rodada008_teia.py`) confere o que o QUANTUM faz com eles.
"""
import json
import pathlib
import unittest

from teia1310 import Leitor
from teia1330 import Biblioteca
from teia1340 import Abertas

TEIA = pathlib.Path(__file__).resolve().parent
ENSAIO = TEIA.parent / "docs" / "rodadas" / "008-claude" / "comparacao_teia.json"


class TestLocalizador(unittest.TestCase):
    def test_indices_gravados_sao_os_do_leitor(self):
        dados = json.loads(ENSAIO.read_text(encoding="utf-8"))
        p3 = json.loads((TEIA / "auditoria133" / "pesos.json").read_text(encoding="utf-8"))
        p4 = json.loads((TEIA / "auditoria134" / "pesos.json").read_text(encoding="utf-8"))
        leitor = Leitor.abrir(TEIA / "auditoria131" / "modelo.json.gz")
        for pergunta, esperado in dados["perguntas"].items():
            with self.subTest(pergunta):
                biblioteca = Biblioteca(leitor, p3["pesos"], p3["certeza"], p3["moldura"])
                for k, texto in enumerate(dados["textos"]):
                    biblioteca.guardar(str(k), texto, "")
                achado = Abertas(biblioteca, p4["pesos"], p4["certeza"]).responder(pergunta) or ()
                self.assertEqual([int(k) for k in achado], esperado)


if __name__ == "__main__":
    unittest.main()
