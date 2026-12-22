"""Controles separados de 47e2c70. Reprodução: PYTHONPATH=. python -B -S auditoria70/revisao_separada.py."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from itertools import repeat
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from threading import Event
import unittest

from teia670 import Arquivo, compactar
from teia680 import LoteRelacional
from teia690 import Apoio, RegistroContinuo
from teia700 import SessaoComposta


class RegistroComPausa(RegistroContinuo):
    def __init__(self, caminho):
        super().__init__(caminho)
        self.primeira_leitura = Event()
        self.escrita_confirmada = Event()

    def consultar(self, chave):
        apoio = super().consultar(chave)
        if not self.primeira_leitura.is_set():
            self.primeira_leitura.set()
            if not self.escrita_confirmada.wait(5):
                raise TimeoutError("Escritor não confirmou alteração durante o snapshot")
        return apoio


class SessaoControls(unittest.TestCase):
    def setUp(self):
        diretorio = self.enterContext(TemporaryDirectory())
        self.caminho = Path(diretorio, "apoio.db")
        self.arquivo = Arquivo(compactar([("a", "r", "b", 1, "fonte")]))
        self.grafo = LoteRelacional(3, [(0, 1, 1)])
        self.chave1 = ("ctx1", "a", "r", "b")
        self.chave2 = ("ctx2", "a", "r", "b")
        self.estado = self.grafo.estado({0: 3})

    def test_snapshot_com_commit_concorrente(self):
        registro = self.enterContext(closing(RegistroComPausa(self.caminho)))
        self.assertEqual(registro._db.execute("PRAGMA journal_mode=WAL").fetchone(), ("wal",))
        registro.observar("E1", self.chave1, 1, fonte="A")
        registro.observar("E2", self.chave2, 1, fonte="A")
        sessao = SessaoComposta(self.arquivo, self.grafo, registro)
        itens = [(self.chave1, self.estado), (self.chave2, self.estado)]

        def escrever():
            with closing(RegistroContinuo(self.caminho)) as outro:
                if not registro.primeira_leitura.wait(5):
                    raise TimeoutError("Leitor não abriu o snapshot")
                outro.observar("E3", self.chave2, -1, fonte="B")
                registro.escrita_confirmada.set()

        with ThreadPoolExecutor(1) as executor:
            futura = executor.submit(escrever)
            durante = sessao.consultar(itens)
            futura.result(timeout=5)
        self.assertEqual(tuple(x.apoio for x in durante), (Apoio(1, 0), Apoio(1, 0)))
        depois = sessao.consultar(itens)
        self.assertEqual(tuple(x.apoio for x in depois), (Apoio(1, 0), Apoio(1, 1)))
        self.assertFalse(registro._db.in_transaction)

    def test_limites_leitura_e_preservacao_de_transacao_externa(self):
        registro = self.enterContext(closing(RegistroContinuo(self.caminho)))
        registro.observar("E1", self.chave1, 1, fonte="A")
        sessao = SessaoComposta(self.arquivo, self.grafo, registro)
        item = (self.chave1, self.estado)
        antes = tuple(registro._db.iterdump())
        rastreio = []
        registro._db.set_trace_callback(rastreio.append)
        self.assertEqual(len(sessao.consultar(repeat(item, 64))), 64)
        consumidos = []

        def ilimitado():
            while True:
                consumidos.append(None)
                yield item

        with self.assertRaises(ValueError):
            sessao.consultar(ilimitado())
        self.assertEqual(len(consumidos), 65)
        with self.assertRaises(ValueError):
            sessao.consultar([(self.chave1, b"\xff")])
        self.assertFalse(registro._db.in_transaction)
        self.assertEqual({sql.strip().split()[0] for sql in rastreio},
                         {"BEGIN", "SELECT", "ROLLBACK"})
        self.assertEqual(antes, tuple(registro._db.iterdump()))
        registro._db.execute("BEGIN")
        with self.assertRaisesRegex(sqlite3.OperationalError, "transaction"):
            sessao.consultar([item])
        self.assertTrue(registro._db.in_transaction)
        registro._db.rollback()


if __name__ == "__main__":
    unittest.main()
