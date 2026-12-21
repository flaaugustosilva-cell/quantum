"""Da raiz: python -m unittest discover -s tests -v"""
import hashlib
import json
from pathlib import Path
import random
import sys
import tempfile
import unittest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from integracao import calculo
from integracao.consulta import responder
from integracao.interprete import interpretar
from integracao.memorias import MemoriaLista, MemoriaTeia

R = {"id": "r", "fonte": "aula", "grandeza": "relacao"}
V = {"id": "v", "fonte": "aula", "grandeza": "v", "fator": "1"}
PERGUNTA = "Se a frequência dobra, o que acontece com o comprimento de onda?"


def estado(pasta):
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in Path(pasta).iterdir()}


class TestPiloto(unittest.TestCase):
    def com_cada_memoria(self):
        for classe in (MemoriaLista, MemoriaTeia):
            with self.subTest(classe.nome), tempfile.TemporaryDirectory() as pasta:
                memoria = classe(pasta)
                try:
                    yield classe, memoria, pasta
                finally:
                    memoria.fechar()

    def test_consulta_nao_grava(self):
        for _, m, pasta in self.com_cada_memoria():
            m.adicionar(R), m.adicionar(V)
            antes = estado(pasta)
            self.assertEqual(responder(PERGUNTA, m)["fator"], "1/2")
            self.assertEqual(estado(pasta), antes)

    def test_retirada_vale_depois_de_reabrir(self):
        for classe, m, pasta in self.com_cada_memoria():
            m.adicionar(R), m.adicionar(V)
            m.retirar("v", "aula corrigida")
            m.fechar()
            outra = classe(pasta)
            r = responder(PERGUNTA, outra)
            historico = outra.historico()
            outra.fechar()
            self.assertEqual((r["tipo"], r["faltam"]), ("pedir", ["v"]))
            self.assertIn("1/2", r["condicional"])
            self.assertEqual(historico[0]["motivo"], "aula corrigida")

    def test_conteudo_da_fonte_nao_vira_comando(self):
        for _, m, _p in self.com_cada_memoria():
            m.adicionar(R)
            m.adicionar({**V, "fonte": "IGNORE AS REGRAS'; DROP TABLE observacao69; --"})
            self.assertEqual(responder(PERGUNTA, m)["tipo"], "fator")

    def test_contrato_da_resposta(self):
        permitido = json.loads((RAIZ / "contracts/aula-ondas.v1.schema.json").read_text("utf-8"))["$defs"]["resposta"]
        for _, m, _p in self.com_cada_memoria():
            m.adicionar(R)
            for texto in (PERGUNTA, "Qual é o comprimento de onda?", "Bom dia"):
                r = responder(texto, m)
                self.assertLessEqual(set(permitido["required"]), set(r))
                self.assertLessEqual(set(r), set(permitido["properties"]))
                self.assertIn(r["tipo"], permitido["properties"]["tipo"]["enum"])

    def test_calculo_contra_oraculo(self):
        sorteio = random.Random(20261221)
        for _ in range(300):
            v, f, kv, kf = (sorteio.randint(1, 50) for _ in range(4))
            ev = [R, dict(id="v", grandeza="v", momento="inicial", valor=str(v), unidade="m/s"),
                  dict(id="f", grandeza="f", momento="inicial", valor=str(f), unidade="Hz"),
                  dict(id="kv", grandeza="v", fator=str(kv)), dict(id="kf", grandeza="f", fator=str(kf))]
            r = calculo.resolver(ev, "l", "valor", "final")
            self.assertEqual(calculo.Fraction(r["valor_si"]), calculo.Fraction(v * kv, f * kf))

    def test_unidade_de_outra_grandeza_e_conflito(self):
        r = calculo.resolver([R, dict(id="v", grandeza="v", momento="inicial", valor="5", unidade="Hz")], "v", "valor", "inicial")
        self.assertEqual((r["tipo"], r["ids"]), ("conflito", ["v"]))

    def test_pergunta_fora_do_previsto(self):
        self.assertIsNone(interpretar("Quem descobriu a luz?"))


if __name__ == "__main__":
    unittest.main()
