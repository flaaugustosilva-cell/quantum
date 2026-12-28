"""Rodada 008: o mesmo roteiro só com as regras, com os ponteiros da TEIA e com o localizador quebrado.

O QUANTUM não importa `teia/`: lê os índices que `teia/test_ensaio_fontes.py` confere contra o leitor v134.
É uma conferência com textos fictícios de desenvolvimento, não uma medição de qualidade.
"""
import json
import pathlib
import unittest

import revisao_fontes as R

ENSAIO = pathlib.Path(__file__).resolve().parent.parent / "docs" / "rodadas" / "008-claude" / "comparacao_teia.json"


class TestComparacao(unittest.TestCase):
    def test_o_que_a_teia_acrescentou(self):
        dados = json.loads(ENSAIO.read_text(encoding="utf-8"))
        perguntas = list(dados["perguntas"])

        def respostas(localizador):
            memoria = R.Memoria(localizador)
            for i, texto in enumerate(dados["textos"], 1):
                memoria.registrar(R.Fonte(f"F{i}", 1, texto))
            return [memoria.responder(p) for p in perguntas]

        def quebrado(pergunta, textos):
            raise OSError("leitor indisponível")

        regras = respostas(None)
        com_teia = respostas(lambda pergunta, textos: dados["perguntas"][pergunta])
        for outro in (com_teia, respostas(quebrado)):
            self.assertEqual([(r.estado, r.valor, r.fontes, r.texto) for r in outro],
                             [(r.estado, r.valor, r.fontes, r.texto) for r in regras])
        sugeriu = {p: " ".join(r.limitacoes) for p, r in zip(perguntas, com_teia)
                   if any("sugestão" in item for item in r.limitacoes)}
        # Um caso em que as regras não acham nada e a TEIA aponta o trecho; nos outros ela não ajuda.
        self.assertEqual(list(sugeriu), ["Qual foi a velocidade do automóvel na rampa?"])
        self.assertIn("F3 v1", sugeriu["Qual foi a velocidade do automóvel na rampa?"])


if __name__ == "__main__":
    unittest.main()
