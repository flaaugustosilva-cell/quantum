"""Controles de c10b7fd. Executar: PYTHONPATH=. python -B -S auditoria75/revisao_separada.py."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from itertools import repeat
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
import unittest

from teia740 import RegraDeComposicao, RegistroComDerivacao
from teia750 import RegistroComExcecao


REGRA = RegraDeComposicao("R", "S", "T")


def exemplo(reg, nome, contexto, valores=(), intermediario=None):
    x = intermediario or f"{nome}-x"
    chave = (contexto, f"{nome}-a", "T", f"{nome}-b")
    reg.observar_lote([
        (f"{nome}-R", (contexto, chave[1], "R", x), 1, "F"),
        (f"{nome}-S", (contexto, x, "S", chave[3]), 1, "G"),
        *((f"{nome}-{v}", (contexto, x, "atributo", v), 1, "A") for v in valores),
    ])
    return chave


def dados_treino(reg):
    positivos = [exemplo(reg, f"pos{i}", str(i % 2), ["contamina"]) for i in range(3)]
    negativos = [
        exemplo(reg, f"neg{i}", str(i % 2), ["alfa", "beta", "contamina"]
                + (["incidental"] if i < 2 else []))
        for i in range(3)
    ]
    return [(k, True) for k in positivos] + [(k, False) for k in negativos]


class RegistroComPausa(RegistroComExcecao):
    def __init__(self, caminho):
        super().__init__(caminho)
        self.prova_pronta = Event()
        self.escrita_pronta = Event()
        self.pausar = False

    def _derivar_snapshot(self, chave, regras):
        resultado = super()._derivar_snapshot(chave, regras)
        if self.pausar:
            self.prova_pronta.set()
            if not self.escrita_pronta.wait(5):
                raise TimeoutError("Revisão não confirmou durante a leitura")
        return resultado


class ControlesExcecao(unittest.TestCase):
    def test_escolha_lexical_e_perda_de_suporte(self):
        with closing(RegistroComExcecao()) as reg:
            treino = dados_treino(reg)
            modelo = reg.ajustar_excecao(REGRA, "atributo", reversed(treino))
            self.assertEqual(modelo.valor, "alfa")
            self.assertEqual(modelo.suporte, tuple(sorted(k for k, label in treino if not label)))
            tres_chaves_um_intermediario = [
                (exemplo(reg, f"reuso{i}", str(i % 2), ["alfa"], intermediario="um"), False)
                for i in range(3)
            ]
            modelo_sem_evidencia = reg.ajustar_excecao(
                REGRA, "atributo", [item for item in treino if item[1]] + tres_chaves_um_intermediario)
            self.assertIsNone(modelo_sem_evidencia.valor)
            reg.revisar("remove_alfa", "neg2-alfa", ativa=False, autor="A", motivo="revisão")
            self.assertEqual(reg.ajustar_excecao(REGRA, "atributo", treino).valor, "beta")

    def test_snapshot_entre_prova_e_marcador_com_v74_preservada(self):
        pasta = self.enterContext(TemporaryDirectory())
        caminho = Path(pasta, "base.db")
        reg = self.enterContext(closing(RegistroComPausa(caminho)))
        self.assertEqual(reg._db.execute("PRAGMA journal_mode=WAL").fetchone(), ("wal",))
        modelo = reg.ajustar_excecao(REGRA, "atributo", dados_treino(reg))
        teste = exemplo(reg, "teste", "retido", ["alfa"])
        reg.observar("alfa-negado", ("retido", "teste-x", "atributo", "alfa"), -1, fonte="Checagem")
        with closing(RegistroComDerivacao(caminho)) as v74:
            base = v74.consultar_derivacao(teste, [REGRA])
            self.assertEqual(base.estado, "derivada")

        def escritor():
            with closing(RegistroComDerivacao(caminho)) as registro:
                if not reg.prova_pronta.wait(5):
                    raise TimeoutError("Leitor não produziu prova")
                registro.revisar("desativa", "teste-alfa", ativa=False, autor="A", motivo="revisão")
                reg.escrita_pronta.set()

        reg.pausar = True
        with ThreadPoolExecutor(1) as executor:
            tarefa = executor.submit(escritor)
            anterior = reg.consultar_com_excecao(teste, modelo)
            tarefa.result(timeout=5)
        reg.pausar = False
        self.assertEqual(anterior.estado, "marcador_contraditorio")
        self.assertEqual(anterior.marcador.identificador, "teste-alfa")
        self.assertEqual(anterior.prova, base.prova)
        self.assertEqual(reg.consultar_com_excecao(teste, modelo).estado, "derivada")
        self.assertEqual(reg.consultar_derivacao(teste, [REGRA]), base)
        self.assertEqual(reg.consultar(teste).estado, "desconhecida")

    def test_limites_e_validacao_na_fotografia(self):
        with closing(RegistroComExcecao()) as reg:
            treino = dados_treino(reg)
            entrada = treino[0]
            with self.assertRaises(ValueError):
                reg.ajustar_excecao(REGRA, "atributo", repeat(entrada))
            with self.assertRaises(ValueError):
                reg.ajustar_excecao(REGRA, "atributo", [entrada, entrada])
            bloq = exemplo(reg, "excesso", "outro", [f"{i:02}" for i in range(32)])
            reg.ajustar_excecao(REGRA, "atributo", [*treino, (bloq, True)])
            reg.observar("33", ("outro", "excesso-x", "atributo", "33"), 1, fonte="M")
            with self.assertRaisesRegex(ValueError, "Limite de atributos"):
                reg.ajustar_excecao(REGRA, "atributo", [*treino, (bloq, True)])
            self.assertFalse(reg._db.in_transaction)
            reg.observar("positivo-direto", entrada[0], 1, fonte="A")
            with self.assertRaisesRegex(ValueError, "sem prova"):
                reg.ajustar_excecao(REGRA, "atributo", treino)
            self.assertFalse(reg._db.in_transaction)


if __name__ == "__main__":
    unittest.main()
