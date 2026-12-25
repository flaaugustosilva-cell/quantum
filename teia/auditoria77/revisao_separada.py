"""Controles de 67657ea. Reprodução: PYTHONPATH=. python -B -S auditoria77/revisao_separada.py."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import replace
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
import unittest

from teia740 import RegraDeComposicao
from teia750 import ModeloDeExcecao
from teia760 import RegistroComAlternativas
from teia770 import RegistroConservador


MODELO = ModeloDeExcecao(RegraDeComposicao("R", "S", "T"), "tipo", "restrito", ())


def eventos(c, x, sinais=()):
    return [
        (f"{c}-{x}-R", (c, "a", "R", x), 1, "F"),
        (f"{c}-{x}-S", (c, x, "S", "b"), 1, "G"),
        *((f"{c}-{x}-{s}", (c, x, "tipo", "restrito"), s, "M") for s in sinais),
    ]


class RegistroComPausa(RegistroConservador):
    def __init__(self, arquivo):
        super().__init__(arquivo)
        self.prova = Event()
        self.escrita = Event()

    def _buscar_alternativas_snapshot(self, chave, modelo, *, exigir_negativa=False):
        resultado = super()._buscar_alternativas_snapshot(chave, modelo,
                                                          exigir_negativa=exigir_negativa)
        if exigir_negativa and resultado.estado == "derivada":
            self.prova.set()
            if not self.escrita.wait(5):
                raise TimeoutError("Escritor não confirmou durante a leitura")
        return resultado


class ControlesConservadores(unittest.TestCase):
    def test_matriz_de_marcadores_e_politica_herdada(self):
        sinais_possiveis = [set(), {-1}, {1}, {-1, 1}]
        with closing(RegistroConservador()) as reg:
            for i, estados in enumerate(product(sinais_possiveis, repeat=2)):
                c = f"C{i}"
                k = (c, "a", "T", "b")
                reg.observar_lote([*eventos(c, "x", estados[0]), *eventos(c, "y", estados[1])])
                for conservadora in (False, True):
                    aceitar = (lambda s: s == {-1}) if conservadora else (lambda s: 1 not in s)
                    caminhos = [x for x, s in zip(("x", "y"), estados) if aceitar(s)]
                    consulta = reg.consultar_conservador if conservadora else reg.consultar_alternativas
                    leitura = consulta(k, MODELO)
                    if caminhos:
                        x = caminhos[0]
                        self.assertEqual(leitura.estado, "derivada")
                        self.assertEqual([p.identificador for p in leitura.prova.premissas],
                                         [f"{c}-{x}-R", f"{c}-{x}-S"])
                        if conservadora:
                            self.assertEqual(leitura.marcador.identificador, f"{c}-{x}--1")
                        else:
                            self.assertIsNone(leitura.marcador)
                    else:
                        self.assertEqual(leitura.estado, {
                            frozenset(): "abstencao_marcador_ausente",
                            frozenset({1}): "abstencao_excecao",
                            frozenset({1, -1}): "marcador_contraditorio",
                        }[frozenset(estados[0])])
                self.assertEqual(reg.consultar(k).estado, "desconhecida")

    def test_snapshot_cobre_contraprova_de_alternativa(self):
        pasta = self.enterContext(TemporaryDirectory())
        arquivo = Path(pasta, "base.db")
        reg = self.enterContext(closing(RegistroComPausa(arquivo)))
        self.assertEqual(reg._db.execute("PRAGMA journal_mode=WAL").fetchone(), ("wal",))
        k = ("local", "a", "T", "b")
        reg.observar_lote([*eventos("local", "x"), *eventos("local", "y", {-1}),
                          *eventos("vizinho", "x", {-1})])

        def escritor():
            with closing(RegistroComAlternativas(arquivo)) as outro:
                if not reg.prova.wait(5):
                    raise TimeoutError("Leitor não produziu prova")
                outro.revisar("OFF", "local-y--1", ativa=False, autor="A", motivo="revisão")
                outro.observar("V", ("local", "y", "tipo", "restrito"), 1, fonte="Nova")
                reg.escrita.set()

        with ThreadPoolExecutor(1) as pool:
            tarefa = pool.submit(escritor)
            antes = reg.consultar_conservador(k, MODELO)
            tarefa.result(timeout=5)
        self.assertEqual(antes.marcador.identificador, "local-y--1")
        self.assertEqual(antes.marcador.fonte, "M")
        self.assertEqual(reg.consultar_conservador(k, MODELO).estado, "abstencao_marcador_ausente")
        self.assertEqual(reg.consultar_alternativas(k, MODELO).prova.premissas[0].identificador,
                         "local-x-R")
        self.assertFalse(reg._db.in_transaction)

    def test_busca_limitada_e_precedencia_sem_modelo(self):
        with closing(RegistroConservador()) as reg:
            c = "local"
            k = (c, "a", "T", "b")
            dados = [evt for i in range(257)
                     for evt in eventos(c, f"{i:03}", {-1} if i == 256 else ())]
            for i in range(0, len(dados), 128):
                reg.observar_lote(dados[i:i + 128])
            self.assertEqual(reg.consultar_conservador(k, MODELO).estado, "limite")
            self.assertEqual(reg.consultar_alternativas(k, MODELO).estado, "derivada")
            sem_modelo = replace(MODELO, valor=None)
            self.assertEqual(reg.consultar_conservador(k, sem_modelo).estado, "abstencao_sem_modelo")
            reg.observar("nega", k, -1, fonte="direta")
            self.assertEqual(reg.consultar_conservador(k, sem_modelo).estado, "refutada")


if __name__ == "__main__":
    unittest.main()
