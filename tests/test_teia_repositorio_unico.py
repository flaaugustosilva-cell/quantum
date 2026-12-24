"""Repositório único (21/12/2026): a auditoria lê a TEIA e o QUANTUM não importa a TEIA."""

import os
import tempfile
import unittest

import auditoria_codigo
from auditoria_codigo import auditar

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _projeto(pasta, arquivos):
    for nome, texto in arquivos.items():
        caminho = os.path.join(pasta, *nome.split("/"))
        os.makedirs(os.path.dirname(caminho), exist_ok=True)
        with open(caminho, "w", encoding="utf-8", newline="\n") as arquivo:
            arquivo.write(texto)


class TestTeiaNaAuditoria(unittest.TestCase):
    def _auditar(self, arquivos):
        with tempfile.TemporaryDirectory() as pasta:
            _projeto(pasta, arquivos)
            return auditar(pasta)

    def test_projeto_real_le_a_teia_inteira(self):
        relatorio = auditar(RAIZ)
        self.assertEqual([n for n in relatorio["nao_verificado"] if n.startswith("teia")], [])
        self.assertFalse(relatorio["incompleto"]["R1"])
        self.assertGreater(relatorio["teia"]["usos"], 0)
        texto = "\n".join(auditoria_codigo.linhas_do_relatorio(relatorio))
        self.assertIn(f"à parte, não contados: {relatorio['teia']['usos']} uso(s)", texto)
        self.assertIn("os .json de resultados de teia/ não são lidos", texto)

    def test_uso_na_teia_conta_a_parte_e_fora_dela_continua_achado(self):
        codigo = "import subprocess\n"
        dentro = self._auditar({"main.py": "x = 1\n", "teia/a.py": codigo})
        self.assertEqual((dentro["contagem"]["R1"], dentro["teia"]), (0, {"lidos": 1, "usos": 1, "arquivos": ["teia/a.py"]}))
        for nome in ("main.py", "teia2.py", "ferramentas/teia.py", "universidade/teia/a.py", "tests/teia/a.py"):
            with self.subTest(arquivo=nome):
                fora = self._auditar({nome: codigo})
                self.assertEqual((fora["contagem"]["R1"], fora["teia"]["usos"]), (1, 0))

    def test_quantum_que_importa_a_teia_e_achado(self):
        teia = {"teia/motor.py": "x = 1\n", "teia/experimental/v1/nucleo_v1.py": "x = 1\n"}
        for linha in ("import teia", "import teia.motor as m", "from teia import motor", "from teia.motor import x",
                      "import motor", "from motor import x", "from . import motor",
                      "import experimental.v1.nucleo_v1", "import nucleo_v1", "def f():\n    import motor"):
            for nome in ("main.py", "guardiao/servidor.py", "ferramentas/a.py"):
                with self.subTest(linha=linha, arquivo=nome):
                    achados = self._auditar({**teia, nome: linha + "\n"})["achados"]
                    self.assertTrue(any(a["arquivo"] == nome and "importa código da TEIA" in a["descricao"]
                                        for a in achados))

    def test_nome_igual_em_outra_pasta_nao_esconde_o_import(self):
        base = {"teia/nativo.py": "x = 1\n", "main.py": "import nativo\n"}
        for outro in ("tests/x/nativo.py", "universidade/fonte/nativo.py", "ferramentas/nativo.py"):
            with self.subTest(outro=outro):
                self.assertEqual(self._auditar({**base, outro: "x = 1\n"})["contagem"]["R1"], 1)
        # Na mesma pasta de quem importa, o nome é do próprio QUANTUM.
        self.assertEqual(self._auditar({"teia/nativo.py": "x = 1\n", "ferramentas/nativo.py": "x = 1\n",
                                        "ferramentas/a.py": "import nativo\n"})["contagem"]["R1"], 0)

    def test_nenhum_nome_da_teia_coincide_com_os_da_raiz(self):
        arquivos, _ = auditoria_codigo._coletar(RAIZ, os.path.realpath(RAIZ), {"atalho": 0}, lambda *_: None)
        comuns = auditoria_codigo._modulos_da_teia(arquivos) & auditoria_codigo._modulos_proprios("main.py", arquivos)
        self.assertEqual(comuns, set())

    def test_teia_nao_importa_o_quantum(self):
        arquivos, _ = auditoria_codigo._coletar(RAIZ, os.path.realpath(RAIZ), {"atalho": 0}, lambda *_: None)
        quantum = frozenset(auditoria_codigo._modulos_proprios("main.py", arquivos))
        for relativo in arquivos:
            if relativo.startswith("teia/") and relativo.endswith(".py"):
                with open(os.path.join(RAIZ, *relativo.split("/")), encoding="utf-8") as arquivo:
                    achados = auditoria_codigo._achados_importa_teia(arquivo.read(), quantum, set)
                self.assertEqual(achados, [], relativo)

    def test_modulo_do_quantum_com_o_mesmo_nome_nao_e_achado(self):
        relatorio = self._auditar({"teia/motor.py": "x = 1\n", "motor.py": "x = 1\n", "main.py": "import motor\n"})
        self.assertEqual(relatorio["contagem"]["R1"], 0)

    def test_chave_dentro_da_teia_continua_achado(self):
        chave = "tvly-" + "aB3dE5fG7hJ9kL1mN3pQ5rS7tU9vW1x"
        for nome in ("teia/a.py", "teia/x/b.md", "teia/c.c"):
            with self.subTest(arquivo=nome):
                self.assertEqual(self._auditar({nome: f"// {chave}\n" if nome.endswith(".c")
                                                else f"# {chave}\n"})["contagem"]["R2"], 1)

    def test_teia_ilegivel_deixa_a_r1_incompleta(self):
        relatorio = self._auditar({"teia/a.py": "def (\nimport subprocess\n"})
        self.assertTrue(relatorio["incompleto"]["R1"])
        self.assertTrue(any(n.startswith("teia/a.py: não consegui montar") for n in relatorio["nao_verificado"]))


if __name__ == "__main__":
    unittest.main()
