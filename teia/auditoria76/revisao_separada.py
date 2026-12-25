"""Controles de 432aa2b. Reprodução: PYTHONPATH=. python -B -S auditoria76/revisao_separada.py."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
import unittest

from teia740 import RegraDeComposicao
from teia750 import ModeloDeExcecao
from teia760 import RegistroComAlternativas


MODELO = ModeloDeExcecao(RegraDeComposicao("R", "S", "T"), "tipo", "restrito", ())
CHAVE = ("local", "a", "T", "b")


def caminho(x, bloqueado=False, contexto="local"):
    prefixo = f"{contexto}-{x}"
    itens = [
        (f"{prefixo}-R", (contexto, "a", "R", x), 1, "origem"),
        (f"{prefixo}-S", (contexto, x, "S", "b"), 1, "destino"),
    ]
    if bloqueado:
        itens.append((f"{prefixo}-M", (contexto, x, "tipo", "restrito"), 1, "revisor"))
    return itens


class RegistroComPausa(RegistroComAlternativas):
    def __init__(self, arquivo):
        super().__init__(arquivo)
        self.alternativa_selecionada = Event()
        self.escrita_confirmada = Event()

    def _testemunha(self, chave):
        if chave == ("local", "um", "S", "b"):
            self.alternativa_selecionada.set()
            if not self.escrita_confirmada.wait(5):
                raise TimeoutError("Escritor não confirmou durante a fotografia")
        return super()._testemunha(chave)


class ControlesAlternativas(unittest.TestCase):
    def test_revisao_concorrente_entre_escolha_e_testemunha_da_alternativa(self):
        pasta = self.enterContext(TemporaryDirectory())
        arquivo = Path(pasta, "base.db")
        registro = self.enterContext(closing(RegistroComPausa(arquivo)))
        self.assertEqual(registro._db.execute("PRAGMA journal_mode=WAL").fetchone(), ("wal",))
        registro.observar_lote([*caminho("primeiro", True), *caminho("um")])

        def revisar():
            with closing(RegistroComAlternativas(arquivo)) as escritor:
                if not registro.alternativa_selecionada.wait(5):
                    raise TimeoutError("Leitor não escolheu alternativa")
                escritor.revisar("off", "local-um-S", ativa=False, autor="A", motivo="revisão")
                self.assertEqual(escritor.consultar(CHAVE).estado, "desconhecida")
                escritor.observar("direta-negativa", CHAVE, -1, fonte="perito")
                registro.escrita_confirmada.set()

        sql = []
        registro._db.set_trace_callback(sql.append)
        with ThreadPoolExecutor(1) as executor:
            tarefa = executor.submit(revisar)
            antes = registro.consultar_alternativas(CHAVE, MODELO)
            tarefa.result(timeout=5)
        self.assertEqual(antes.estado, "derivada")
        self.assertEqual(tuple((p.identificador, p.fonte) for p in antes.prova.premissas),
                         (("local-um-R", "origem"), ("local-um-S", "destino")))
        depois = registro.consultar_alternativas(CHAVE, MODELO)
        self.assertEqual(depois.estado, "refutada")
        self.assertIsNone(depois.prova)
        self.assertEqual({stmt.strip().split()[0] for stmt in sql}, {"BEGIN", "SELECT", "WITH", "ROLLBACK"})
        self.assertFalse(registro._db.in_transaction)

    def test_primeiro_prefixo_lexical_e_precedencia(self):
        with closing(RegistroComAlternativas()) as reg:
            dados = [item for i in range(257) for item in caminho(f"{i:03}", i < 256)]
            dados += caminho("002-alheio", contexto="alheio")
            for i in range(0, len(dados), 128):
                reg.observar_lote(dados[i:i + 128])
            self.assertEqual(reg.consultar_alternativas(CHAVE, MODELO).estado, "limite")
            reg.revisar("off", "local-255-M", ativa=False, autor="A", motivo="revisão")
            permitido = reg.consultar_alternativas(CHAVE, MODELO)
            self.assertEqual(permitido.prova.premissas[0].identificador, "local-255-R")
            reg.observar("negativo", ("local", "254", "tipo", "restrito"), -1, fonte="contraprova")
            self.assertEqual(reg.consultar_alternativas(CHAVE, MODELO), permitido)
            reg.revisar("volta", "local-255-M", ativa=True, autor="A", motivo="nova revisão")
            self.assertEqual(reg.consultar_alternativas(CHAVE, MODELO).estado, "limite")
            self.assertEqual(reg.consultar(CHAVE).estado, "desconhecida")
            reg.observar_lote([("mais", CHAVE, 1, "direta"), ("menos", CHAVE, -1, "direta")])
            direto = reg.consultar_alternativas(CHAVE, MODELO)
            self.assertEqual(direto.estado, "contraditória")
            self.assertIsNone(direto.prova)

    def test_preserva_primeira_abstencao_e_bloqueia_marcador_contraditorio(self):
        with closing(RegistroComAlternativas()) as reg:
            reg.observar_lote([*caminho("a", True), *caminho("b", True),
                              *caminho("c", contexto="alheio")])
            reg.observar("revisao-oposta", ("local", "a", "tipo", "restrito"), -1, fonte="A")
            bloqueio = reg.consultar_alternativas(CHAVE, MODELO)
            self.assertEqual(bloqueio, reg.consultar_com_excecao(CHAVE, MODELO))
            self.assertEqual(bloqueio.estado, "marcador_contraditorio")
            self.assertEqual(bloqueio.marcador.identificador, "local-a-M")
            self.assertEqual(reg.consultar(CHAVE).estado, "desconhecida")


if __name__ == "__main__":
    unittest.main()
