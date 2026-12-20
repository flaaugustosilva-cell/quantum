"""Controles separados de f056d41. Reprodução: PYTHONPATH=. python -B -S auditoria74/revisao_separada.py."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from itertools import repeat
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
import unittest

from teia730 import RegistroEmLotes
from teia740 import RegraDeComposicao, RegistroComDerivacao


class RegistroComPausa(RegistroComDerivacao):
    def __init__(self, caminho):
        super().__init__(caminho)
        self.prova_iniciada = Event()
        self.escrita_confirmada = Event()

    def _testemunha(self, chave):
        self.prova_iniciada.set()
        if not self.escrita_confirmada.wait(5):
            raise TimeoutError("A revisão concorrente não confirmou durante a prova")
        return super()._testemunha(chave)


class ProvasControls(unittest.TestCase):
    def setUp(self):
        self.k = ("c", "a", "T", "b")
        self.r1 = RegraDeComposicao("R", "S", "T")
        self.r2 = RegraDeComposicao("U", "V", "T")

    def test_snapshot_cobre_selecao_e_fonte_da_prova(self):
        pasta = self.enterContext(TemporaryDirectory())
        arquivo = Path(pasta, "base.db")
        registro = self.enterContext(closing(RegistroComPausa(arquivo)))
        self.assertEqual(registro._db.execute("PRAGMA journal_mode=WAL").fetchone(), ("wal",))
        registro.observar_lote([
            ("10", ("c", "a", "R", "x"), 1, "fonte inicial"),
            ("20", ("c", "a", "R", "x"), 1, "fonte reserva"),
            ("30", ("c", "x", "S", "b"), 1, "fonte final"),
        ])

        def revisar():
            with closing(RegistroEmLotes(arquivo)) as escritor:
                if not registro.prova_iniciada.wait(5):
                    raise TimeoutError("A leitura não chegou à produção da prova")
                escritor.revisar("V1", "10", ativa=False, autor="A", motivo="rechecagem")
                registro.escrita_confirmada.set()

        consultas = []
        registro._db.set_trace_callback(consultas.append)
        with ThreadPoolExecutor(1) as pool:
            tarefa = pool.submit(revisar)
            durante = registro.consultar_derivacao(self.k, [self.r1])
            tarefa.result(timeout=5)
        depois = registro.consultar_derivacao(self.k, [self.r1])
        self.assertEqual(durante.estado, "derivada")
        self.assertEqual(depois.estado, "derivada")
        self.assertEqual(tuple((p.identificador, p.fonte) for p in durante.prova.premissas),
                         (("10", "fonte inicial"), ("30", "fonte final")))
        self.assertEqual(tuple((p.identificador, p.fonte) for p in depois.prova.premissas),
                         (("20", "fonte reserva"), ("30", "fonte final")))
        self.assertEqual(registro.consultar(self.k).estado, "desconhecida")
        self.assertEqual({stmt.strip().split()[0] for stmt in consultas},
                         {"BEGIN", "SELECT", "ROLLBACK"})
        self.assertFalse(registro._db.in_transaction)

    def test_limite_por_regra_e_precedencia(self):
        registro = self.enterContext(closing(RegistroComDerivacao()))
        aquisicoes = [(f"E{i}", ("c", "a", "R", f"{i:03d}"), 1, "A") for i in range(258)]
        for inicio in range(0, len(aquisicoes), 128):
            registro.observar_lote(aquisicoes[inicio:inicio + 128])
        registro.observar_lote([
            ("fora", ("c", "256", "S", "b"), 1, "Mesa"),
            ("outro1", ("c", "a", "U", "sol"), 1, "Leste"),
            ("outro2", ("c", "sol", "V", "b"), 1, "Oeste"),
            ("negativo", ("c", "256", "S", "b"), -1, "Checagem"),
        ])
        self.assertEqual(registro.consultar_derivacao(self.k, [self.r1]).estado, "limite")
        outra = registro.consultar_derivacao(self.k, [self.r1, self.r2])
        self.assertEqual(outra.prova.regra, self.r2)
        registro.observar("dentro", ("c", "255", "S", "b"), 1, fonte="Mesa")
        primeira = registro.consultar_derivacao(self.k, [self.r1, self.r2])
        self.assertEqual(primeira.prova.regra, self.r1)
        self.assertEqual(primeira.prova.premissas[0].identificador, "E255")
        self.assertEqual(registro.consultar_derivacao(self.k, [self.r2, self.r1]), outra)
        # Uma conclusão derivada ainda não pode servir como premissa de outra consulta.
        regra_encadeada = RegraDeComposicao("T", "Z", "W")
        registro.observar("Z", ("c", "b", "Z", "d"), 1, fonte="A")
        self.assertEqual(registro.consultar_derivacao(("c", "a", "W", "d"),
                                                      [self.r1, regra_encadeada]).estado,
                         "desconhecida")
        registro.observar("refuta", self.k, -1, fonte="Exceção")
        resultado = registro.consultar_derivacao(self.k, [self.r2, self.r1])
        self.assertEqual(resultado.estado, "refutada")
        self.assertIsNone(resultado.prova)
        self.assertEqual(registro.consultar_derivacao(self.k, repeat(self.r1, 32)), resultado)
        with self.assertRaises(ValueError):
            registro.consultar_derivacao(self.k, repeat(self.r1))


if __name__ == "__main__":
    unittest.main()
