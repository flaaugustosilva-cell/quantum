"""Controles de 32b2b9a. Executar: PYTHONPATH=. python -B -S auditoria86/revisao_separada.py."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from threading import Barrier, Event
import unittest

from teia690 import Apoio, RegistroContinuo
from teia860 import RegistroComSubstituicao


K = ("C", "a", "r", "b")


class ControlesSubstituicao(unittest.TestCase):
    def setUp(self):
        pasta = self.enterContext(TemporaryDirectory())
        self.arquivo = Path(pasta, "base.db")
        self.reg = self.enterContext(closing(RegistroComSubstituicao(self.arquivo)))
        self.reg.observar_lote([("antiga", K, 1, "F"), ("outra", K, 1, "G")])

    def test_leitor_wal_durante_janela_entre_desativacao_e_insert(self):
        self.assertEqual(self.reg._db.execute("PRAGMA journal_mode=WAL").fetchone(), ("wal",))
        em_escrita = Event()
        pode_confirmar = Event()

        def durante_escrita():
            em_escrita.set()
            if not pode_confirmar.wait(5):
                raise TimeoutError("Leitor não confirmou verificação")
            return 0

        def escrever():
            with closing(RegistroComSubstituicao(self.arquivo)) as outro:
                outro._db.create_function("pausa_evidencia", 0, durante_escrita)
                outro._db.execute("""CREATE TEMP TRIGGER pausa BEFORE INSERT ON observacao69
                                     WHEN NEW.id='nova' BEGIN SELECT pausa_evidencia(); END""")
                return outro.substituir("operacao", "antiga", "nova", -1, autor="A", motivo="M")

        with ThreadPoolExecutor(1) as pool:
            tarefa = pool.submit(escrever)
            try:
                self.assertTrue(em_escrita.wait(5))
                self.reg._db.execute("BEGIN")
                self.assertEqual(self.reg.consultar(K), Apoio(2, 0))
                observacoes = self.reg._db.execute(
                    "SELECT id,ativa FROM observacao69 ORDER BY id").fetchall()
                self.assertEqual(observacoes, [("antiga", 1), ("outra", 1)])
                self.assertEqual(self.reg._db.execute("SELECT count(*) FROM revisao69").fetchone(),
                                 (0,))
                pode_confirmar.set()
                self.assertTrue(tarefa.result(timeout=5))
                self.assertEqual(self.reg.consultar(K), Apoio(2, 0))
            finally:
                pode_confirmar.set()
                self.reg._db.rollback()
        self.assertEqual(self.reg.consultar(K), Apoio(1, 1))

    def test_sucessoras_concorrentes_e_operacao_idempotente(self):
        inicio = Barrier(2)

        def escrever(i):
            with closing(RegistroComSubstituicao(self.arquivo)) as outro:
                inicio.wait(timeout=5)
                try:
                    confirmou = outro.substituir(f"op{i}", "antiga", f"nova{i}", -1,
                                                 autor="A", motivo="M")
                except ValueError as erro:
                    self.assertEqual(str(erro), "Antecessora ausente ou inativa")
                    return None
                self.assertTrue(confirmou)
                return i

        with ThreadPoolExecutor(2) as pool:
            resultados = tuple(pool.map(escrever, (1, 2)))
        vencedores = [x for x in resultados if x is not None]
        self.assertEqual(len(vencedores), 1)
        i, = vencedores
        self.assertEqual(self.reg.consultar(K), Apoio(1, 1))
        self.assertEqual(self.reg._db.execute(
            "SELECT id,anterior,nova FROM substituicao86").fetchall(),
            [(f"op{i}", "antiga", f"nova{i}")])
        with closing(RegistroContinuo(self.arquivo)) as anterior:
            self.assertFalse(anterior.revisar(f"op{i}", "antiga", ativa=False, autor="A", motivo="M"))
            anterior.revisar("reativa", "antiga", ativa=True, autor="A", motivo="retorno")
            anterior.revisar("retira", f"nova{i}", ativa=False, autor="A", motivo="retorno")
            self.assertFalse(anterior.revisar(f"op{i}", "antiga", ativa=False, autor="A", motivo="M"))
        with closing(RegistroComSubstituicao(self.arquivo)) as reaberto:
            self.assertFalse(reaberto.substituir(f"op{i}", "antiga", f"nova{i}", -1,
                                                autor="A", motivo="M"))
            self.assertEqual(reaberto.consultar(K), Apoio(2, 0))

    def test_falha_apos_todo_historico_reverte_e_permite_retry(self):
        self.reg._db.execute("""CREATE TEMP TRIGGER falha BEFORE UPDATE ON apoio69
                                BEGIN SELECT RAISE(ABORT,'falha controlada'); END""")
        antes = tuple(x for x in self.reg._db.iterdump() if "falha controlada" not in x)
        with self.assertRaises(sqlite3.IntegrityError):
            self.reg.substituir("op", "antiga", "nova", -1, autor="A", motivo="M")
        depois = tuple(x for x in self.reg._db.iterdump() if "falha controlada" not in x)
        self.assertEqual(antes, depois)
        self.assertFalse(self.reg._db.in_transaction)
        self.reg._db.execute("DROP TRIGGER falha")
        self.assertTrue(self.reg.substituir("op", "antiga", "nova", -1, autor="A", motivo="M"))
        self.assertEqual(self.reg._db.execute(
            "SELECT c,a,r,b,fonte,sinal,ativa FROM observacao69 WHERE id='nova'").fetchone(),
            (*K, "F", -1, 1))
        self.assertEqual(self.reg.consultar(K), Apoio(1, 1))


if __name__ == "__main__":
    unittest.main()
