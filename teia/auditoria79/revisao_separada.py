"""Controles de 134f5f5. Executar: PYTHONPATH=. python -B -S auditoria79/revisao_separada.py."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
import unittest

from teia740 import RegraDeComposicao
from teia790 import PlanoTransferencia, RegistroComTransferencia


REGRA = RegraDeComposicao("R", "S", "T")
ALVO = ("alvo", "a", "T", "b")
SONDAS = (("s", "sonda", "1"), ("s", "sonda", "2"))
REFS = ("ref1", "ref2")


def inserir_caminho(registro):
    registro.observar_lote([
        ("premissa1", (ALVO[0], "a", "R", "x"), 1, "F"),
        ("premissa2", (ALVO[0], "x", "S", "b"), 1, "G"),
    ])


class RegistroComPausa(RegistroComTransferencia):
    def __init__(self, arquivo):
        super().__init__(arquivo)
        self.ancora_lida = Event()
        self.escrita_confirmada = Event()

    def consultar(self, chave):
        apoio = super().consultar(chave)
        if chave == (REFS[0], *SONDAS[0]):
            self.ancora_lida.set()
            if not self.escrita_confirmada.wait(5):
                raise TimeoutError("Escritor não confirmou durante a verificação")
        return apoio


class ControlesTransferencia(unittest.TestCase):
    def test_limites_distincao_e_precedencia(self):
        refs = tuple(f"ref{i}" for i in range(8))
        sondas = tuple(("s", "sonda", str(i)) for i in range(8))
        plano = PlanoTransferencia(REGRA, refs, sondas)
        for rs, ss in (
            (refs[:1], sondas), ((*refs, "r8"), sondas),
            ((refs[0], refs[0]), sondas), (refs, ()),
            (refs, (*sondas, ("s", "sonda", "8"))),
            (refs, (sondas[0], sondas[0])), (refs, (("s", "r"),)),
        ):
            with self.assertRaises(ValueError):
                PlanoTransferencia(REGRA, rs, ss)
        with closing(RegistroComTransferencia()) as reg:
            inserir_caminho(reg)
            self.assertEqual(reg.consultar_transferencia(ALVO, plano).falha,
                             (refs[0], *sondas[0]))
            dados = [(f"{c}-{i}", (c, *s), -1 if i % 2 else 1, "M")
                     for c in (*refs, ALVO[0]) for i, s in enumerate(sondas)]
            reg.observar_lote(dados)
            self.assertEqual(reg.consultar_transferencia(ALVO, plano).estado, "derivada")
            self.assertEqual(reg.consultar(ALVO).estado, "desconhecida")
            with self.assertRaises(ValueError):
                reg.consultar_transferencia((refs[0], *ALVO[1:]), plano)
            with self.assertRaises(ValueError):
                reg.consultar_transferencia((ALVO[0], *sondas[0]), plano)
            reg.observar("contra-ultima", (ALVO[0], *sondas[-1]), 1, fonte="A")
            self.assertEqual(reg.consultar_transferencia(ALVO, plano).estado, "alvo_indeterminado")
            reg.observar_lote([("nega", ALVO, -1, "D"), ("firma", ALVO, 1, "D")])
            direto = reg.consultar_transferencia(ALVO, plano)
            self.assertEqual(direto.estado, "contraditória")
            self.assertIsNone(direto.prova)
            self.assertIsNone(direto.falha)

    def test_primeira_falha_e_negativo_unilateral(self):
        plano = PlanoTransferencia(REGRA, REFS, SONDAS)
        with closing(RegistroComTransferencia()) as reg:
            inserir_caminho(reg)
            reg.observar("r1", (REFS[0], *SONDAS[0]), -1, fonte="F")
            reg.observar("r2", (REFS[1], *SONDAS[0]), -1, fonte="F")
            reg.observar("alvo-oposto", (ALVO[0], *SONDAS[0]), 1, fonte="A")
            falha = reg.consultar_transferencia(ALVO, plano)
            self.assertEqual((falha.estado, falha.falha),
                             ("alvo_divergente", (ALVO[0], *SONDAS[0])))
            reg.observar("ref-oposta", (REFS[1], *SONDAS[0]), 1, fonte="G")
            falha = reg.consultar_transferencia(ALVO, plano)
            self.assertEqual((falha.estado, falha.falha),
                             ("referencia_divergente", (REFS[1], *SONDAS[0])))
            reg.observar("ancora-oposta", (REFS[0], *SONDAS[0]), 1, fonte="G")
            falha = reg.consultar_transferencia(ALVO, plano)
            self.assertEqual((falha.estado, falha.falha),
                             ("referencia_indeterminada", (REFS[0], *SONDAS[0])))

    def test_snapshot_entre_sondas_de_referencia_e_alvo(self):
        pasta = self.enterContext(TemporaryDirectory())
        arquivo = Path(pasta, "base.db")
        reg = self.enterContext(closing(RegistroComPausa(arquivo)))
        self.assertEqual(reg._db.execute("PRAGMA journal_mode=WAL").fetchone(), ("wal",))
        inserir_caminho(reg)
        reg.observar_lote([(f"{c}-{i}", (c, *s), -1 if i == 0 else 1, "M")
                           for c in (*REFS, ALVO[0]) for i, s in enumerate(SONDAS)])
        plano = PlanoTransferencia(REGRA, REFS, SONDAS)

        def revisar():
            with closing(RegistroComTransferencia(arquivo)) as outro:
                if not reg.ancora_lida.wait(5):
                    raise TimeoutError("Leitor não chegou à âncora")
                outro.revisar("OFF", "ref2-0", ativa=False, autor="A", motivo="revisão")
                outro.observar("contraria-destino", (ALVO[0], *SONDAS[0]), 1, fonte="G")
                reg.escrita_confirmada.set()

        with ThreadPoolExecutor(1) as pool:
            tarefa = pool.submit(revisar)
            original = reg.consultar_transferencia(ALVO, plano)
            tarefa.result(timeout=5)
        self.assertEqual(original.estado, "derivada")
        self.assertEqual(tuple(p.identificador for p in original.prova.premissas),
                         ("premissa1", "premissa2"))
        nova = reg.consultar_transferencia(ALVO, plano)
        self.assertEqual((nova.estado, nova.falha), ("referencia_divergente", ("ref2", *SONDAS[0])))
        reg.revisar("ON", "ref2-0", ativa=True, autor="A", motivo="revisão")
        nova = reg.consultar_transferencia(ALVO, plano)
        self.assertEqual((nova.estado, nova.falha),
                         ("alvo_indeterminado", (ALVO[0], *SONDAS[0])))
        self.assertFalse(reg._db.in_transaction)


if __name__ == "__main__":
    unittest.main()
