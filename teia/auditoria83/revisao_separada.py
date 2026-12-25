"""Controles de 1ca151b. Executar: PYTHONPATH=. python -B -S auditoria83/revisao_separada.py."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
import unittest

from teia740 import RegraDeComposicao
from teia820 import RegistroComFotografia
from teia830 import RegistroComCache


REGRA = RegraDeComposicao("R", "S", "T")
CHAVE = ("C", "a", "T", "b")


class ControlesCache(unittest.TestCase):
    def test_commit_wal_durante_captura_nao_instala_fotografia(self):
        pasta = self.enterContext(TemporaryDirectory())
        arquivo = Path(pasta, "db")
        reg = self.enterContext(closing(RegistroComCache(arquivo)))
        self.assertEqual(reg._db.execute("PRAGMA journal_mode=WAL").fetchone(), ("wal",))
        reg.observar_lote([
            ("R", ("C", "a", "R", "x"), 1, "F"),
            ("S", ("C", "x", "S", "b"), 1, "G"),
        ])
        leitura = Event()
        confirmada = Event()

        def linha(cursor, valores):
            if len(cursor.description) == 7 and not leitura.is_set():
                leitura.set()
                if not confirmada.wait(5):
                    raise TimeoutError("Não houve commit durante a captura")
            return valores

        def escritor():
            with closing(RegistroComFotografia(arquivo)) as outro:
                if not leitura.wait(5):
                    raise TimeoutError("Nenhuma linha da fotografia foi lida")
                outro.revisar("off", "S", ativa=False, autor="A", motivo="revisão")
                confirmada.set()

        reg._db.row_factory = linha
        with ThreadPoolExecutor(1) as pool:
            tarefa = pool.submit(escritor)
            original, = reg.consultar_lote_atual("C", [CHAVE], [REGRA])
            tarefa.result(timeout=5)
        self.assertEqual(original.estado, "derivada")
        self.assertNotIn("C", reg._cache_fotos)
        novo, = reg.consultar_lote_atual("C", [CHAVE], [REGRA])
        self.assertEqual(novo.estado, "desconhecida")
        self.assertIn("C", reg._cache_fotos)
        with closing(RegistroComFotografia(arquivo)) as outro:
            outro.revisar("on", "S", ativa=True, autor="A", motivo="revisão")
        self.assertEqual(reg.consultar_lote_atual("C", [CHAVE], [REGRA]), (original,))

    def test_lru_transacao_geracao_local_e_fotografia_historica(self):
        with closing(RegistroComCache()) as reg:
            for c in "ABCD":
                reg.consultar_lote_atual(c, [(c, *CHAVE[1:])], [REGRA])
            primeira = reg._cache_fotos["A"]
            reg.consultar_lote_atual("A", [("A", *CHAVE[1:])], [REGRA])
            self.assertEqual(tuple(reg._cache_fotos), ("B", "C", "D", "A"))
            reg.consultar_lote_atual("E", [("E", *CHAVE[1:])], [REGRA])
            self.assertEqual(tuple(reg._cache_fotos), ("C", "D", "A", "E"))
            self.assertIs(reg._cache_fotos["A"], primeira)
            reg._db.execute("BEGIN")
            with self.assertRaisesRegex(ValueError, "Transação aberta"):
                reg.consultar_lote_atual("A", [("A", *CHAVE[1:])], [REGRA])
            self.assertTrue(reg._db.in_transaction)
            reg._db.rollback()
            reg.observar("nova", ("A", *CHAVE[1:]), 1, fonte="F")
            self.assertEqual(reg.consultar_lote_atual("A", [("A", *CHAVE[1:])], [REGRA])[0].estado,
                             "sustentada")
            self.assertEqual(tuple(reg._cache_fotos), ("A",))
            self.assertEqual(primeira.consultar_lote([("A", *CHAVE[1:])], [REGRA])[0].estado,
                             "desconhecida")
            reg.close()
            self.assertFalse(reg._cache_fotos)


if __name__ == "__main__":
    unittest.main()
