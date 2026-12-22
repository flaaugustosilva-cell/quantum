"""O checkpoint único (docs/estado/) precisa ser válido e bater com o resumo e o backlog."""

import json
import os
import re
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAMPOS = (
    "atualizado_em", "codigo_avaliado", "main", "unificacao", "plano", "marcos",
    "testes", "em_andamento", "so_com_o_flavio", "limites", "proxima_acao",
)


def _ler(caminho):
    with open(os.path.join(RAIZ, *caminho.split("/")), encoding="utf-8") as arquivo:
        return arquivo.read()


def _commits(valor):
    """Todos os valores guardados sob a chave "commit", em qualquer nível."""
    if isinstance(valor, dict):
        for chave, item in valor.items():
            if chave == "commit":
                yield item
            else:
                yield from _commits(item)


class TestEstadoAtual(unittest.TestCase):
    def setUp(self):
        self.estado = json.loads(_ler("docs/estado/ESTADO_ATUAL.json"))
        self.contexto = _ler("docs/estado/CONTEXTO_ATIVO.md")

    def test_campos_da_retomada_estao_preenchidos(self):
        for campo in CAMPOS:
            self.assertTrue(self.estado.get(campo), campo)

    def test_commits_estao_inteiros(self):
        commits = list(_commits(self.estado))
        self.assertGreaterEqual(len(commits), 2)
        for commit in commits:
            self.assertRegex(commit, r"^[0-9a-f]{40}$")

    def test_resumo_acompanha_o_estado(self):
        self.assertIn(self.estado["atualizado_em"], self.contexto)
        self.assertIn(self.estado["codigo_avaliado"]["commit"][:7], self.contexto)
        self.assertIn(self.estado["main"]["commit"][:7], self.contexto)

    def test_plano_e_o_mesmo_do_indice(self):
        indice = json.loads(_ler(self.estado["plano"]["indice"]))
        self.assertEqual(self.estado["plano"]["sha256"], indice["sha256"])

    def test_backlog_aponta_para_o_estado_e_nao_reabre_o_guardiao(self):
        backlog = _ler("BACKLOG.md")
        self.assertIn("docs/estado/ESTADO_ATUAL.json", backlog)
        for pacote in ("02.2", "02.3", "02.4"):
            linha = re.search(rf"^\| {re.escape(pacote)} \|.*$", backlog, re.M)
            self.assertIsNotNone(linha, pacote)
            self.assertIn("**feito**", linha.group(0))


if __name__ == "__main__":
    unittest.main()
