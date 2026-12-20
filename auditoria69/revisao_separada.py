"""Revisão separada de ffd30e7. Da raiz: PYTHONPATH=. python -B -S auditoria69/revisao_separada.py."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest

from teia690 import Apoio, RegistroContinuo


class RegistroControls(unittest.TestCase):
    def setUp(self):
        diretorio = self.enterContext(TemporaryDirectory())
        self.caminho = Path(diretorio, "registro.db")
        self.chave = ("ala", "a", "relaciona", "b")
        self.registro = self.enterContext(closing(RegistroContinuo(self.caminho)))

    def test_dois_escritores_e_reabertura(self):
        inicio = Barrier(2)

        def escrever(escritor):
            with closing(RegistroContinuo(self.caminho)) as reg:
                inicio.wait(timeout=10)
                comum = reg.observar("comum", self.chave, 1, fonte="sonda")
                for i in range(64):
                    assert reg.observar(f"{escritor}-{i}", self.chave, escritor, fonte="sonda")
                return comum

        with ThreadPoolExecutor(2) as pool:
            self.assertEqual(sum(pool.map(escrever, (1, -1))), 1)
        with closing(RegistroContinuo(self.caminho)) as reaberto:
            self.assertEqual(reaberto.consultar(self.chave), Apoio(65, 64))
            with self.assertRaises(ValueError):
                reaberto.observar("comum", self.chave, -1, fonte="sonda")
        self.assertEqual(self.registro.consultar(self.chave), Apoio(65, 64))

    def test_revisao_antiga_repetida_depois_de_reabertura(self):
        r = self.registro
        r.observar("o", self.chave, 1, fonte="sonda")
        r.revisar("desativa", "o", ativa=False, autor="operador", motivo="checagem")
        r.revisar("reativa", "o", ativa=True, autor="operador", motivo="confirmação")
        with closing(RegistroContinuo(self.caminho)) as reaberto:
            self.assertFalse(reaberto.revisar("desativa", "o", ativa=False,
                                           autor="operador", motivo="checagem"))
            self.assertFalse(reaberto.observar("o", self.chave, 1, fonte="sonda"))
            self.assertEqual(reaberto.consultar(self.chave), Apoio(1, 0))

    def test_reverte_escrita_parcial_apos_falha_injetada(self):
        with closing(sqlite3.connect(self.caminho)) as db:
            db.execute("""CREATE TRIGGER falha_insert BEFORE INSERT ON apoio69
                          BEGIN SELECT RAISE(ABORT, 'falha controlada'); END""")
            with self.assertRaises(sqlite3.IntegrityError):
                self.registro.observar("o", self.chave, 1, fonte="sonda")
            self.assertEqual(db.execute("SELECT count(*) FROM observacao69").fetchone(), (0,))
            db.execute("DROP TRIGGER falha_insert")
            self.assertTrue(self.registro.observar("o", self.chave, 1, fonte="sonda"))
            db.execute("""CREATE TRIGGER falha_update BEFORE UPDATE ON apoio69
                          BEGIN SELECT RAISE(ABORT, 'falha controlada'); END""")
            with self.assertRaises(sqlite3.IntegrityError):
                self.registro.revisar("r", "o", ativa=False, autor="a", motivo="m")
            self.assertEqual(db.execute("SELECT count(*) FROM revisao69").fetchone(), (0,))
            self.assertEqual(db.execute("SELECT ativa FROM observacao69").fetchone(), (1,))
            db.execute("DROP TRIGGER falha_update")
            self.assertTrue(self.registro.revisar("r", "o", ativa=False, autor="a", motivo="m"))
        self.assertEqual(self.registro.consultar(self.chave), Apoio(0, 0))


if __name__ == "__main__":
    unittest.main()
