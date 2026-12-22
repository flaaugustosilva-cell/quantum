"""Controles de 0662df0. Executar: PYTHONPATH=. python -B -S auditoria81/revisao_separada.py."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from itertools import repeat
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
import unittest

from teia740 import RegraDeComposicao
from teia800 import RegistroIntegrado
from teia810 import RegistroIndexado


R1 = RegraDeComposicao("R", "S", "T")
R2 = RegraDeComposicao("U", "V", "T")
K = ("C", "a", "T", "b")


class RegistroComPausa(RegistroIndexado):
    def __init__(self, arquivo):
        super().__init__(arquivo)
        self.escolhido = Event()
        self.revisado = Event()

    def _testemunha(self, chave):
        self.escolhido.set()
        if not self.revisado.wait(5):
            raise TimeoutError("Revisão não confirmou durante a leitura")
        return super()._testemunha(chave)


class ControlesIndice(unittest.TestCase):
    def test_indice_opt_in_e_equivalencia_lexical(self):
        pasta = self.enterContext(TemporaryDirectory())
        arquivo = Path(pasta, "db")
        dados = [(f"n{i}", ("C", "a", "R", f"0-{i:03}"), -1, "N") for i in range(300)]
        dados.extend((f"p{i}", ("C", "a", "R", f"1-{i:03}"), 1, "P") for i in range(257))
        dados.extend([
            ("S256", ("C", "1-256", "S", "b"), 1, "S"),
            ("U", ("C", "a", "U", "k"), 1, "U"),
            ("V", ("C", "k", "V", "b"), 1, "V"),
            ("alienigena", ("D", "1-255", "S", "b"), 1, "D"),
        ])
        with closing(RegistroIntegrado(arquivo)) as base:
            for inicio in range(0, len(dados), 128):
                base.observar_lote(dados[inicio:inicio + 128])
            self.assertIsNone(base._db.execute(
                "SELECT sql FROM sqlite_schema WHERE name='premissas_elegiveis81'").fetchone())
            sem_indice = tuple(base.consultar_derivacao(K, regras)
                               for regras in ([R1], [R1, R2], [R2, R1]))
            self.assertEqual(sem_indice[0].estado, "limite")
            self.assertEqual(sem_indice[1].prova.regra, R2)

        with closing(RegistroIndexado(arquivo)) as reg:
            esquema, = reg._db.execute(
                "SELECT sql FROM sqlite_schema WHERE name='premissas_elegiveis81'").fetchone()
            self.assertIn("WHERE pos>0 AND neg=0", esquema)
            sql = []
            reg._db.set_trace_callback(sql.append)
            resultados = tuple(reg.consultar_derivacao_indexada(K, regras)
                               for regras in ([R1], [R1, R2], [R2, R1]))
            self.assertEqual(resultados, sem_indice)
            procura = next(stmt for stmt in sql if "INDEXED BY premissas_elegiveis81" in stmt)
            self.assertTrue(any("USING INDEX premissas_elegiveis81" in linha[3]
                                for linha in reg._db.execute("EXPLAIN QUERY PLAN " + procura)))
            with self.assertRaises(ValueError):
                reg.consultar_derivacao_indexada(K, repeat(R1))
            reg.observar("S255", ("C", "1-255", "S", "b"), 1, fonte="S")
            elegivel = reg.consultar_derivacao_indexada(K, [R1])
            self.assertEqual(elegivel.prova.premissas[0].identificador, "p255")
            self.assertEqual(elegivel, reg.consultar_derivacao(K, [R1]))
            reg.observar("X", ("C", "a", "R", "1-255"), -1, fonte="N")
            # Ao sair do índice, o registro contraditório libera a última vaga.
            proximo = reg.consultar_derivacao_indexada(K, [R1])
            self.assertEqual(proximo.prova.premissas[0].identificador, "p256")
            self.assertEqual(proximo, reg.consultar_derivacao(K, [R1]))
            reg.revisar("off", "X", ativa=False, autor="A", motivo="revisão")
            self.assertEqual(reg.consultar_derivacao_indexada(K, [R1]), elegivel)

        with closing(RegistroIntegrado(arquivo)) as base:
            self.assertEqual(base.consultar_derivacao(K, [R1]), elegivel)

    def test_revisao_concorrente_muda_indice_apos_fotografia(self):
        pasta = self.enterContext(TemporaryDirectory())
        arquivo = Path(pasta, "db")
        reg = self.enterContext(closing(RegistroComPausa(arquivo)))
        self.assertEqual(reg._db.execute("PRAGMA journal_mode=WAL").fetchone(), ("wal",))
        reg.observar_lote([
            ("R", ("C", "a", "R", "x"), 1, "F"),
            ("S", ("C", "x", "S", "b"), 1, "G"),
        ])

        def escritor():
            with closing(RegistroIntegrado(arquivo)) as base:
                if not reg.escolhido.wait(5):
                    raise TimeoutError("Leitura não chegou à prova")
                base.revisar("desativa", "R", ativa=False, autor="A", motivo="revisão")
                reg.revisado.set()

        with ThreadPoolExecutor(1) as pool:
            tarefa = pool.submit(escritor)
            original = reg.consultar_derivacao_indexada(K, [R1])
            tarefa.result(timeout=5)
        self.assertEqual(tuple((p.identificador, p.fonte) for p in original.prova.premissas),
                         (("R", "F"), ("S", "G")))
        self.assertEqual(reg.consultar_derivacao_indexada(K, [R1]).estado, "desconhecida")
        reg.revisar("reativa", "R", ativa=True, autor="A", motivo="revisão")
        self.assertEqual(reg.consultar_derivacao_indexada(K, [R1]), original)
        self.assertFalse(reg._db.in_transaction)


if __name__ == "__main__":
    unittest.main()
