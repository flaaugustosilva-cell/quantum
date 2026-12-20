"""Controles de 85d9ec5 e reteste do fallback em f55a097. Reprodução: PYTHONPATH=. python -B -S auditoria84/revisao_separada.py."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
import unittest
from unittest.mock import patch

from teia740 import RegraDeComposicao
from teia810 import RegistroIndexado
from teia840 import RegistroAdaptativo


R = RegraDeComposicao("R", "S", "T")
CHAVE = ("C", "a", "T", "b")


class RegistroComPausa(RegistroAdaptativo):
    def __init__(self, arquivo):
        super().__init__(arquivo)
        self.leu = Event()
        self.confirmou = Event()

    def _derivar_indexada_snapshot(self, chave, regras):
        leitura = super()._derivar_indexada_snapshot(chave, regras)
        if chave == CHAVE and not self.leu.is_set():
            self.leu.set()
            if not self.confirmou.wait(5):
                raise TimeoutError("Escritor não confirmou durante lote SQL")
        return leitura


class ControlesAdaptativo(unittest.TestCase):
    def test_transicao_apos_256_e_lru(self):
        with closing(RegistroAdaptativo()) as reg:
            reg.observar_lote([
                ("R", ("C", "a", "R", "x"), 1, "F"),
                ("S", ("C", "x", "S", "b"), 1, "G"),
            ])
            prova = reg.consultar_derivacao_indexada(CHAVE, [R])
            self.assertEqual(reg.consultar_lote_adaptativo("C", [CHAVE] * 128, [R]), (prova,) * 128)
            reg.consultar_lote_adaptativo("C", [CHAVE] * 127, [R])
            self.assertEqual(reg._demanda["C"], 255)
            self.assertEqual(reg.consultar_lote_adaptativo("C", [CHAVE], [R]), (prova,))
            self.assertEqual(reg._demanda["C"], 256)
            self.assertNotIn("C", reg._cache_fotos)
            self.assertEqual(reg.consultar_lote_adaptativo("C", [CHAVE], [R]), (prova,))
            self.assertIn("C", reg._cache_fotos)
            for c in "1234567":
                reg.consultar_lote_adaptativo(c, [(c, *CHAVE[1:])], [R])
            self.assertEqual(len(reg._demanda), 8)
            reg.consultar_lote_adaptativo("C", [CHAVE], [R])
            reg.consultar_lote_adaptativo("8", [("8", *CHAVE[1:])], [R])
            self.assertEqual(tuple(reg._demanda), tuple("234567C8"))
            reg.revisar("off", "S", ativa=False, autor="A", motivo="revisão")
            nova, = reg.consultar_lote_adaptativo("C", [CHAVE], [R])
            self.assertEqual(nova.estado, "desconhecida")
            self.assertEqual(dict(reg._demanda), {"C": 1})

    def test_snapshot_sql_wal_e_reinicio_de_geracao(self):
        pasta = self.enterContext(TemporaryDirectory())
        arquivo = Path(pasta, "base.db")
        reg = self.enterContext(closing(RegistroComPausa(arquivo)))
        self.assertEqual(reg._db.execute("PRAGMA journal_mode=WAL").fetchone(), ("wal",))
        reg.observar_lote([
            ("R", ("C", "a", "R", "x"), 1, "F"),
            ("S", ("C", "x", "S", "b"), 1, "G"),
        ])

        def revisar():
            with closing(RegistroIndexado(arquivo)) as outro:
                if not reg.leu.wait(5):
                    raise TimeoutError("Leitor não concluiu primeira consulta no lote")
                outro.revisar("off", "S", ativa=False, autor="A", motivo="revisão")
                reg.confirmou.set()

        with ThreadPoolExecutor(1) as executor:
            tarefa = executor.submit(revisar)
            antes = reg.consultar_lote_adaptativo("C", [CHAVE, CHAVE], [R])
            tarefa.result(timeout=5)
        self.assertEqual(antes[0], antes[1])
        self.assertEqual(antes[0].prova.premissas[1].identificador, "S")
        self.assertEqual(reg._demanda["C"], 2)
        depois, = reg.consultar_lote_adaptativo("C", [CHAVE], [R])
        self.assertEqual(depois.estado, "desconhecida")
        self.assertEqual(reg._demanda["C"], 1)
        self.assertEqual(reg.consultar_derivacao_indexada(CHAVE, [R]), depois)
        self.assertFalse(reg._db.in_transaction)

    def test_fallback_apos_transicao_e_retentativa_na_nova_geracao(self):
        with closing(RegistroAdaptativo()) as reg:
            for inicio in range(0, 65537, 128):
                reg.observar_lote((str(i), ("C", "a", "x", str(i)), -1, "F")
                                 for i in range(inicio, min(inicio + 128, 65537)))
            chave = ("C", "a", "x", "0")
            esperado = reg.consultar_lote_sql("C", [chave], ())
            with patch.object(reg, "fotografar_contexto", wraps=reg.fotografar_contexto) as captura:
                for _ in range(2):
                    self.assertEqual(reg.consultar_lote_adaptativo("C", [chave] * 128, ()),
                                     esperado * 128)
                captura.assert_not_called()

                # A primeira tentativa falha internamente e usa SQL. O limite é
                # lembrado durante esta geração para evitar recapturas caras.
                for _ in range(3):
                    self.assertEqual(reg.consultar_lote_adaptativo("C", [chave], ()), esperado)
                captura.assert_called_once_with("C")
                self.assertNotIn("C", reg._cache_fotos)
                self.assertIsNone(reg._demanda["C"])

                # Remover a última chave de apoio deixa exatamente 65.536
                # chaves ativas, e uma nova geração admite fotografia.
                reg.revisar("off", "65536", ativa=False, autor="A", motivo="revisão")
                for _ in range(2):
                    self.assertEqual(reg.consultar_lote_adaptativo("C", [chave] * 128, ()),
                                     esperado * 128)
                self.assertEqual(captura.call_count, 1)
                with patch.object(reg, "fotografar_contexto", side_effect=ValueError("outro erro")):
                    with self.assertRaisesRegex(ValueError, "outro erro"):
                        reg.consultar_lote_adaptativo("C", [chave], ())
                self.assertEqual(reg.consultar_lote_adaptativo("C", [chave], ()), esperado)
                self.assertEqual(captura.call_count, 2)
                self.assertEqual(len(reg._cache_fotos["C"]._estados), 65536)
                self.assertEqual(reg.consultar_lote_adaptativo("C", [chave], ()), esperado)
                self.assertEqual(captura.call_count, 2)

    def test_limite_lexical_do_lote_equivale_a_v81(self):
        with closing(RegistroAdaptativo()) as reg:
            dados = [(f"R{i}", ("C", "a", "R", f"{i:03}"), 1, "F") for i in range(257)]
            dados.append(("S", ("C", "256", "S", "b"), 1, "G"))
            for i in range(0, len(dados), 128):
                reg.observar_lote(dados[i:i + 128])
            esperado = reg.consultar_derivacao_indexada(CHAVE, [R])
            self.assertEqual(esperado.estado, "limite")
            self.assertEqual(reg.consultar_lote_sql("C", [CHAVE], [R]), (esperado,))
            reg.observar("S2", ("C", "255", "S", "b"), 1, fonte="G")
            esperado = reg.consultar_derivacao_indexada(CHAVE, [R])
            self.assertEqual(esperado.prova.premissas[0].identificador, "R255")
            self.assertEqual(reg.consultar_lote_sql("C", [CHAVE], [R]), (esperado,))


if __name__ == "__main__":
    unittest.main()
