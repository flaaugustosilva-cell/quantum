"""Controles de 3b390b8. Executar: PYTHONPATH=. python -B -S auditoria82/revisao_separada.py."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from itertools import repeat
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
import unittest

from teia740 import RegraDeComposicao
from teia810 import RegistroIndexado
from teia820 import RegistroComFotografia


R = RegraDeComposicao("R", "S", "T")
OUTRA = RegraDeComposicao("U", "V", "T")
K = ("C", "a", "T", "b")


def observar(reg, eventos):
    for i in range(0, len(eventos), 128):
        reg.observar_lote(eventos[i:i + 128])


class ControlesFotografia(unittest.TestCase):
    def test_fotografia_read_snapshot_com_commit_entre_linhas(self):
        pasta = self.enterContext(TemporaryDirectory())
        arquivo = Path(pasta, "base.db")
        reg = self.enterContext(closing(RegistroComFotografia(arquivo)))
        self.assertEqual(reg._db.execute("PRAGMA journal_mode=WAL").fetchone(), ("wal",))
        reg.observar_lote([
            ("a-r", ("C", "a", "R", "x"), 1, "F"),
            ("a-s", ("C", "x", "S", "b"), 1, "G"),
            ("b-s", ("C", "x", "S", "b"), 1, "reserva"),
        ])
        leitura = Event()
        escrita = Event()

        def linha(_cursor, valores):
            if not leitura.is_set():
                leitura.set()
                if not escrita.wait(5):
                    raise TimeoutError("Revisão não confirmou durante a fotografia")
            return valores

        def escritor():
            with closing(RegistroIndexado(arquivo)) as outro:
                if not leitura.wait(5):
                    raise TimeoutError("Nenhuma linha da fotografia foi lida")
                outro.revisar("off", "a-s", ativa=False, autor="A", motivo="revisão")
                escrita.set()

        reg._db.row_factory = linha
        with ThreadPoolExecutor(1) as pool:
            tarefa = pool.submit(escritor)
            antiga = reg.fotografar_contexto("C")
            tarefa.result(timeout=5)
        reg._db.row_factory = None
        nova = reg.fotografar_contexto("C")
        self.assertFalse(reg._db.in_transaction)
        reg.close()
        anterior, = antiga.consultar_lote([K], [R])
        posterior, = nova.consultar_lote([K], [R])
        self.assertEqual((anterior.prova.premissas[1].identificador, anterior.prova.premissas[1].fonte),
                         ("a-s", "G"))
        self.assertEqual((posterior.prova.premissas[1].identificador, posterior.prova.premissas[1].fonte),
                         ("b-s", "reserva"))
        with self.assertRaises(TypeError):
            antiga._estados[("a", "T", "b")] = (1, None)

    def test_equivalencia_com_256_e_257_regras_e_controles(self):
        with closing(RegistroComFotografia()) as reg:
            observar(reg, [
                *((f"R{i}", ("C", "a", "R", f"{i:03}"), 1, "F") for i in range(257)),
                ("S-fora", ("C", "256", "S", "b"), 1, "G"),
                ("S-alheio", ("D", "255", "S", "b"), 1, "G"),
                ("U", ("C", "a", "U", "x"), 1, "G"),
                ("V", ("C", "x", "V", "b"), 1, "G"),
                ("P", ("C", "p", "T", "b"), 1, "F"),
                ("N", ("C", "n", "T", "b"), -1, "F"),
                ("C1", ("C", "conf", "T", "b"), 1, "F"),
                ("C2", ("C", "conf", "T", "b"), -1, "F"),
            ])
            foto = reg.fotografar_contexto("C")
            self.assertEqual(foto.consultar_lote([K], [R])[0].estado, "limite")
            self.assertEqual(foto.consultar_lote([K], [R, OUTRA])[0].prova.regra, OUTRA)
            reg.observar("S-dentro", ("C", "255", "S", "b"), 1, fonte="G")
            nova = reg.fotografar_contexto("C")
            chaves = [K, ("C", "p", "T", "b"), ("C", "n", "T", "b"),
                      ("C", "conf", "T", "b"), ("C", "?", "T", "b")]
            for regras in ([R], [R, OUTRA], [OUTRA, R], []):
                esperado = tuple(reg.consultar_derivacao_indexada(k, regras) for k in chaves)
                self.assertEqual(nova.consultar_lote(chaves, regras), esperado)
            self.assertEqual(nova.consultar_lote([K], [R])[0].prova.premissas[0].identificador,
                             "R255")
            self.assertEqual(foto.consultar_lote([K], [R])[0].estado, "limite")
            self.assertEqual(len(nova.consultar_lote(repeat(K, 128), repeat(R, 32))), 128)
            for consultas, regras in ((repeat(K), [R]), ([K], repeat(R)), ([("D", *K[1:])], [R])):
                with self.assertRaises(ValueError):
                    nova.consultar_lote(consultas, regras)

    def test_limite_de_chaves_em_65536(self):
        with closing(RegistroComFotografia()) as reg:
            observar(reg, [(str(i), ("C", "a", "R", str(i)), -1, "F") for i in range(65536)])
            reg.observar("outro", ("D", "a", "R", "65536"), -1, fonte="F")
            self.assertEqual(len(reg.fotografar_contexto("C")._estados), 65536)
            reg.observar("extra", ("C", "a", "R", "65536"), 1, fonte="F")
            with self.assertRaisesRegex(ValueError, "Limite de chaves"):
                reg.fotografar_contexto("C")
            self.assertFalse(reg._db.in_transaction)
            reg.revisar("off-extra", "extra", ativa=False, autor="A", motivo="revisão")
            self.assertEqual(len(reg.fotografar_contexto("C")._estados), 65536)


if __name__ == "__main__":
    unittest.main()
