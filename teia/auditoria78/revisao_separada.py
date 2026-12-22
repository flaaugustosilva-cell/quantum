"""Controles de e263666. Reprodução: PYTHONPATH=. python -B -S auditoria78/revisao_separada.py."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
import unittest

from teia740 import RegraDeComposicao
from teia750 import ModeloDeExcecao, RegistroComExcecao
from teia780 import ModeloMultimarcador, RegistroMultimarcador


REGRA = RegraDeComposicao("R", "S", "T")
ATRIBUTO = "tipo"


def inserir(reg, contexto, a, x, b, valores=(), sinal=1):
    prefixo = f"{contexto}-{a}-{x}-{b}"
    reg.observar_lote([
        (f"{prefixo}-R", (contexto, a, "R", x), 1, "F"),
        (f"{prefixo}-S", (contexto, x, "S", b), 1, "G"),
        *((f"{prefixo}-{valor}", (contexto, x, ATRIBUTO, valor), sinal, "M")
          for valor in valores),
    ])
    return contexto, a, "T", b


class RegistroComPausa(RegistroMultimarcador):
    def __init__(self, arquivo):
        super().__init__(arquivo)
        self.prova = Event()
        self.escrita = Event()
        self.pode_pausar = True

    def _testemunha(self, chave):
        if self.pode_pausar and chave == ("C", "z", "S", "b"):
            self.prova.set()
            if not self.escrita.wait(5):
                raise TimeoutError("Escritor não confirmou durante a leitura")
        return super()._testemunha(chave)


class ControlesMarginais(unittest.TestCase):
    def test_cobertura_marginal_aliases_e_ajuste_unitario(self):
        with closing(RegistroMultimarcador()) as reg:
            exemplos = []
            dados = {}
            for i in range(14):
                valores = {"contaminado"}
                if i < 6:
                    valores.update({"alfa", "alias-alfa"})
                if i in (0, 7, 8, 9):
                    valores.add("beta")
                if i in (0, 1, 2, 10):
                    valores.add("margem-um")
                if i in (0, 1, 11, 12):
                    valores.add("margem-dois")
                k = inserir(reg, str(i % 2), f"a{i}", f"x{i}", f"b{i}", sorted(valores))
                exemplos.append((k, False))
                dados[i] = k
            for i in range(3):
                k = inserir(reg, str(i % 2), f"p{i}", f"xp{i}", f"bp{i}", ["contaminado"])
                exemplos.append((k, True))
            # Repetir um intermediário em outro contexto não eleva sua cobertura.
            repetido = inserir(reg, "outro", "a-replica", "x0", "b-replica",
                                ["alfa", "alias-alfa", "beta"])
            exemplos.append((repetido, False))
            modelo = reg.ajustar_marcadores(REGRA, ATRIBUTO, reversed(exemplos))
            self.assertEqual(modelo.valores, ("alfa", "beta", "margem-dois"))
            suportes = (
                tuple(sorted([*(dados[i] for i in range(6)), repetido])),
                tuple(sorted([*(dados[i] for i in (0, 7, 8, 9)), repetido])),
                tuple(sorted(dados[i] for i in (0, 1, 11, 12))),
            )
            self.assertEqual(modelo.suportes, suportes)
            esperado_v75 = ModeloDeExcecao(REGRA, ATRIBUTO, "alfa", suportes[0])
            self.assertEqual(reg.ajustar_excecao(REGRA, ATRIBUTO, exemplos), esperado_v75)
            for i in (0, 7, 10):
                leitura = reg.consultar_com_excecao(dados[i], esperado_v75)
                self.assertEqual(leitura.estado, "abstencao_excecao" if i == 0 else "derivada")

    def test_snapshot_de_alternativa_e_marcador_contraditorio(self):
        pasta = self.enterContext(TemporaryDirectory())
        arquivo = Path(pasta, "base.db")
        reg = self.enterContext(closing(RegistroComPausa(arquivo)))
        self.assertEqual(reg._db.execute("PRAGMA journal_mode=WAL").fetchone(), ("wal",))
        k = inserir(reg, "C", "a", "x", "b", ["alfa"])
        inserir(reg, "C", "a", "y", "b", ["beta"])
        inserir(reg, "C", "a", "z", "b", ["alfa"], sinal=-1)
        inserir(reg, "vizinho", "a", "z", "b", ["alfa"])
        reg.observar("X-neg", ("C", "x", ATRIBUTO, "alfa"), -1, fonte="N")
        modelo = ModeloMultimarcador(REGRA, ATRIBUTO, ("alfa", "beta"), ())

        def escritor():
            with closing(RegistroComExcecao(arquivo)) as outro:
                if not reg.prova.wait(5):
                    raise TimeoutError("Leitor não chegou à testemunha alternativa")
                outro.observar("Z-pos", ("C", "z", ATRIBUTO, "alfa"), 1, fonte="Nova")
                outro.revisar("Z-off", "C-a-z-b-S", ativa=False, autor="A", motivo="revisão")
                reg.escrita.set()

        with ThreadPoolExecutor(1) as pool:
            tarefa = pool.submit(escritor)
            durante = reg.consultar_marcadores(k, modelo)
            tarefa.result(timeout=5)
        reg.pode_pausar = False
        self.assertEqual(durante.estado, "derivada")
        self.assertEqual(durante.prova.premissas[1].identificador, "C-a-z-b-S")
        depois = reg.consultar_marcadores(k, modelo)
        self.assertEqual(depois.estado, "marcador_contraditorio")
        self.assertEqual(depois.marcador.identificador, "C-a-x-b-alfa")
        self.assertEqual(reg.consultar(k).estado, "desconhecida")
        self.assertEqual(reg.consultar_marcadores(k, replace(modelo, valores=())).estado,
                         "derivada")
        with self.assertRaises(ValueError):
            reg.consultar_marcadores(k, replace(modelo, valores=("x",) * 5))
        self.assertFalse(reg._db.in_transaction)


if __name__ == "__main__":
    unittest.main()
