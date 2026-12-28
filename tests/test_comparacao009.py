"""Comparador sem rede ou modelos. Cada saída representa uma tentativa por item."""
import json
from pathlib import Path
import unittest
import revisao_fontes as R

PASTA = Path(__file__).resolve().parents[1] / "docs/rodadas/009-codex"
ITENS = json.loads((PASTA / "itens.json").read_text(encoding="utf-8"))
GABARITO = json.loads((PASTA / "gabarito.json").read_text(encoding="utf-8"))


def jogar(localizador=None):
    respostas = {}
    for item in ITENS:
        m = R.Memoria(localizador)
        m.registrar(R.Fonte(item["id"], 1, item["fonte"]))
        r = m.responder(item["pergunta"])
        respostas[item["id"]] = ("!" if r.estado == R.CONTESTADA else "?" if r.valor is None
                                  else R.mostrar_numero(r.valor) + " " + r.unidade)
    return respostas


def pontuar(saida):
    if not isinstance(saida, dict) or saida.keys() != GABARITO.keys() or not all(type(v) is str for v in saida.values()):
        raise ValueError("Forneça uma resposta textual para cada ID, sem excluir itens.")
    certos = [i for i in saida if saida[i] == GABARITO[i]]
    return dict(acertos=len(certos), numeros=sum(saida[i] not in ("?", "!") for i in certos),
                abstencoes=sum(saida[i] == "?" for i in certos), conflitos=sum(saida[i] == "!" for i in certos),
                indevidas=[i for i in saida if GABARITO[i] in ("?", "!") and saida[i] not in ("?", "!")],
                erros=sorted(set(saida) - set(certos)))


class TestComparacao(unittest.TestCase):
    def test_lote_completo_e_sem_dependencia(self):
        def falha(*args):
            raise OSError()
        self.assertEqual(len(GABARITO), 12)
        self.assertEqual(jogar(), jogar(falha))
        self.assertEqual(jogar(), jogar(lambda *_: [0]))
        self.assertEqual(pontuar(GABARITO)["acertos"], 12)
        with self.assertRaises(ValueError):
            pontuar({})

    def test_fotografia_da_primeira_execucao(self):
        historico = json.loads((PASTA / "quantum.json").read_text(encoding="utf-8"))
        self.assertEqual(pontuar(historico)["erros"], ["R11"])
        self.assertGreaterEqual(pontuar(jogar())["acertos"], pontuar(historico)["acertos"])


if __name__ == "__main__":
    print(pontuar(jogar()))
