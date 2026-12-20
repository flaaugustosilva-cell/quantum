"""Controles de 8129997. Executar: PYTHONPATH=. python -B -S auditoria73/revisao_separada.py."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from itertools import repeat
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest

from teia690 import Apoio, RegistroContinuo
from teia730 import RegistroEmLotes


class ControlesLote(unittest.TestCase):
    def setUp(self):
        pasta = self.enterContext(TemporaryDirectory())
        self.caminho = Path(pasta, "registro.db")
        self.reg = self.enterContext(closing(RegistroEmLotes(self.caminho)))
        self.k1 = ("primeira", "a", "r", "b")
        self.k2 = ("segunda", "a", "r", "b")

    def test_rollback_apos_primeira_contagem_e_colisao_intralote(self):
        reg = self.reg
        lote = [("p", self.k1, 1, "origem"), ("q", self.k2, -1, "origem")]
        with closing(sqlite3.connect(self.caminho)) as db:
            db.execute("""CREATE TRIGGER falhar_segunda BEFORE INSERT ON apoio69
                          WHEN NEW.c='segunda'
                          BEGIN SELECT RAISE(ABORT, 'falha injetada'); END""")
            antes = tuple(db.iterdump())
            with self.assertRaises(sqlite3.IntegrityError):
                reg.observar_lote(lote)
            self.assertEqual(tuple(db.iterdump()), antes)
            db.execute("DROP TRIGGER falhar_segunda")
            antes = tuple(db.iterdump())
            with self.assertRaisesRegex(ValueError, "reutilizado"):
                reg.observar_lote([*lote, ("p", self.k1, -1, "origem")])
            self.assertEqual(tuple(db.iterdump()), antes)
            self.assertEqual(reg.observar_lote([*lote, lote[0]]), (True, True, False))
        self.assertEqual(reg.consultar(self.k1), Apoio(1, 0))
        self.assertEqual(reg.consultar(self.k2), Apoio(0, 1))
        with self.assertRaises(ValueError):
            reg.observar_lote(repeat(lote[0]))

    def test_dois_escritores_com_id_e_origem_compartilhados(self):
        barreira = Barrier(2)

        def escrever(sinal):
            lote = [(f"unico{sinal}", self.k2, sinal, "origem"),
                    ("compartilhado", self.k1, 1, "origem")]
            with closing(RegistroEmLotes(self.caminho)) as reg:
                barreira.wait(timeout=10)
                return reg.observar_lote(lote)

        with ThreadPoolExecutor(2) as pool:
            resultados = tuple(pool.map(escrever, (1, -1)))
        self.assertCountEqual(resultados, [(True, True), (True, False)])
        self.assertEqual(self.reg.consultar(self.k1), Apoio(1, 0))
        self.assertEqual(self.reg.consultar(self.k2), Apoio(1, 1))

        barreira = Barrier(2)

        def colidir(sinal):
            with closing(RegistroEmLotes(self.caminho)) as reg:
                barreira.wait(timeout=10)
                try:
                    reg.observar_lote([(f"prefixo{sinal}", self.k2, sinal, "origem"),
                                       ("conflito", self.k1, sinal, "origem")])
                except ValueError:
                    return False
                return True

        with ThreadPoolExecutor(2) as pool:
            vencedores = tuple(pool.map(colidir, (1, -1)))
        self.assertEqual(sum(vencedores), 1)
        reconstrucao = Apoio(2, 1) if vencedores[0] else Apoio(1, 2)
        self.assertEqual(self.reg.consultar(self.k2), reconstrucao)
        with closing(sqlite3.connect(self.caminho)) as db:
            ids = db.execute("SELECT id FROM observacao69 WHERE id LIKE 'prefixo%'").fetchall()
        vencedor = 1 if vencedores[0] else -1
        self.assertEqual(ids, [(f"prefixo{vencedor}",)])

    def test_reabertura_v69_e_revisao_antiga_idempotente(self):
        dados = ("id", self.k1, 1, "origem")
        with closing(RegistroContinuo(self.caminho)) as anterior:
            self.assertTrue(anterior.observar(*dados[:3], fonte=dados[3]))
            anterior.revisar("R1", "id", ativa=False, autor="A", motivo="análise")
        with closing(RegistroEmLotes(self.caminho)) as lote:
            self.assertEqual(lote.observar_lote([dados]), (False,))
            self.assertEqual(lote.consultar(self.k1), Apoio(0, 0))
            lote.revisar("R2", "id", ativa=True, autor="A", motivo="revalidação")
            self.assertEqual(lote.observar_lote([("id2", self.k1, -1, "origem")]), (True,))
        with closing(RegistroContinuo(self.caminho)) as anterior:
            self.assertFalse(anterior.revisar("R1", "id", ativa=False, autor="A", motivo="análise"))
            self.assertEqual(anterior.consultar(self.k1), Apoio(1, 1))


if __name__ == "__main__":
    unittest.main()
