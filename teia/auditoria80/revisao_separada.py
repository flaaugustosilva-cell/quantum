"""Controles de 61d5c52. Reprodução: PYTHONPATH=. python -B -S auditoria80/revisao_separada.py."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
import unittest

from teia740 import RegraDeComposicao
from teia780 import ModeloMultimarcador
from teia790 import PlanoTransferencia, RegistroComTransferencia
from teia800 import RegistroIntegrado


REGRA = RegraDeComposicao("R", "S", "T")
MODELO = ModeloMultimarcador(REGRA, "tipo", ("restrito", "negado"), ())
SONDA = ("s", "sonda", "v")
PLANO = PlanoTransferencia(REGRA, ("r1", "r2"), (SONDA,))
CHAVE = ("alvo", "a", "T", "b")


def povoar(reg):
    reg.observar_lote([
        ("R-x", ("alvo", "a", "R", "x"), 1, "F"),
        ("S-x", ("alvo", "x", "S", "b"), 1, "G"),
        ("R-y", ("alvo", "a", "R", "y"), 1, "F2"),
        ("S-y", ("alvo", "y", "S", "b"), 1, "G2"),
        ("Mx", ("alvo", "x", "tipo", "negado"), 1, "M"),
        *((f"sonda-{c}", (c, *SONDA), -1, "S") for c in ("r1", "r2", "alvo")),
    ])


class RegistroComPausa(RegistroIntegrado):
    def __init__(self, arquivo):
        super().__init__(arquivo)
        self.prova = Event()
        self.escrita = Event()
        self.pausa = True

    def _falha_sondas_snapshot(self, contexto, plano):
        if self.pausa:
            self.prova.set()
            if not self.escrita.wait(5):
                raise TimeoutError("Escritor não confirmou durante a composição")
        return super()._falha_sondas_snapshot(contexto, plano)


class ControlesIntegrados(unittest.TestCase):
    def test_snapshot_entre_prova_alternativa_e_sondas(self):
        pasta = self.enterContext(TemporaryDirectory())
        arquivo = Path(pasta, "base.db")
        reg = self.enterContext(closing(RegistroComPausa(arquivo)))
        self.assertEqual(reg._db.execute("PRAGMA journal_mode=WAL").fetchone(), ("wal",))
        povoar(reg)

        def revisar():
            with closing(RegistroComTransferencia(arquivo)) as outro:
                if not reg.prova.wait(5):
                    raise TimeoutError("Consulta não chegou ao fim da derivação")
                outro.revisar("off", "sonda-r2", ativa=False, autor="A", motivo="revisão")
                outro.observar("My", ("alvo", "y", "tipo", "restrito"), 1, fonte="M")
                reg.escrita.set()

        sql = []
        reg._db.set_trace_callback(sql.append)
        with ThreadPoolExecutor(1) as pool:
            tarefa = pool.submit(revisar)
            antes = reg.consultar_integrado(CHAVE, MODELO, PLANO)
            tarefa.result(timeout=5)
        reg.pausa = False
        self.assertEqual(antes.estado, "derivada")
        self.assertEqual(tuple((p.identificador, p.fonte) for p in antes.prova.premissas),
                         (("R-y", "F2"), ("S-y", "G2")))
        depois = reg.consultar_integrado(CHAVE, MODELO, PLANO)
        self.assertEqual(depois.estado, "abstencao_excecao")
        self.assertEqual(depois.marcador.identificador, "Mx")
        self.assertIsNone(depois.sonda)
        legado = reg.consultar_transferencia(CHAVE, PLANO)
        self.assertEqual((legado.estado, legado.falha), ("referencia_divergente", ("r2", *SONDA)))
        self.assertEqual(reg.consultar(CHAVE).estado, "desconhecida")
        self.assertEqual({stmt.strip().split()[0] for stmt in sql},
                         {"BEGIN", "SELECT", "WITH", "ROLLBACK"})
        self.assertFalse(reg._db.in_transaction)

    def test_precedencia_bloqueios_diagnosticos_e_validacao(self):
        with closing(RegistroIntegrado()) as reg:
            povoar(reg)
            vazio = replace(MODELO, valores=())
            direta_v79 = reg.consultar_transferencia(CHAVE, PLANO)
            sem_marcadores = reg.consultar_integrado(CHAVE, vazio, PLANO)
            self.assertEqual((sem_marcadores.estado, sem_marcadores.prova),
                             (direta_v79.estado, direta_v79.prova))
            reg.revisar("off-destino", "sonda-alvo", ativa=False, autor="A", motivo="revisão")
            falha = reg.consultar_integrado(CHAVE, MODELO, PLANO)
            self.assertEqual((falha.estado, falha.sonda), ("alvo_indeterminado", ("alvo", *SONDA)))
            self.assertIsNone(falha.prova)
            self.assertEqual(reg.consultar_transferencia(CHAVE, PLANO).falha, falha.sonda)
            sem_prova = ("alvo", "outro", "T", "b")
            self.assertEqual(reg.consultar_integrado(sem_prova, MODELO, PLANO).estado, "desconhecida")
            reg.observar("direta", CHAVE, -1, fonte="D")
            direta = reg.consultar_integrado(CHAVE, MODELO, PLANO)
            self.assertEqual(direta.estado, "refutada")
            self.assertIsNone(direta.sonda)
            self.assertIsNone(direta.prova)
            for chave, modelo in (
                (CHAVE, replace(MODELO, regra=RegraDeComposicao("R", "Z", "T"))),
                (CHAVE, replace(MODELO, valores=("x",) * 5)),
                (("r1", *CHAVE[1:]), MODELO),
                (("alvo", *SONDA), MODELO),
            ):
                with self.assertRaises(ValueError):
                    reg.consultar_integrado(chave, modelo, PLANO)


if __name__ == "__main__":
    unittest.main()
