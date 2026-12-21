import re
import unittest
from pathlib import Path


RAIZ = Path(__file__).resolve().parent.parent
PASTA_FERRAMENTAS = RAIZ / "ferramentas"


class TestScriptsApoio(unittest.TestCase):
    def ler_script(self, nome):
        caminho = PASTA_FERRAMENTAS / nome
        self.assertTrue(caminho.is_file(), f"Script ausente: {caminho}")
        return caminho.read_text(encoding="utf-8-sig")

    def test_scripts_existentes_e_sem_comandos_proibidos(self):
        proibidos = ("branch -D", "--force", "reset --hard", "clean -", "rm -rf")
        for nome in ("testar-ramo.ps1", "limpar-ramos.ps1", "atualizar-clones.ps1"):
            with self.subTest(script=nome):
                texto = self.ler_script(nome)
                for comando in proibidos:
                    self.assertNotIn(comando, texto)

    def test_scripts_powershell_tem_bom_utf8(self):
        for nome in ("testar-ramo.ps1", "limpar-ramos.ps1", "atualizar-clones.ps1"):
            with self.subTest(script=nome):
                conteudo = (PASTA_FERRAMENTAS / nome).read_bytes()
                self.assertTrue(conteudo.startswith(b"\xef\xbb\xbf"))

    def test_script_de_teste_nao_publica_ramos(self):
        texto = self.ler_script("testar-ramo.ps1")
        self.assertNotIn("push", texto.lower())

    def test_script_de_limpeza_exclui_com_seguranca_e_limita_modelos(self):
        texto = self.ler_script("limpar-ramos.ps1")
        self.assertIn("branch -d", texto)
        self.assertIn("--merged main", texto)
        self.assertIn("rev-parse", texto)
        self.assertIn("ls-remote", texto)

        lista = re.search(
            r"\$modelosParaRemover\s*=\s*@\(([^)]*)\)",
            texto,
        )
        self.assertIsNotNone(lista)
        modelos = lista.group(1)
        for descartado in (
            "qwen3:4b",
            "phi4-mini:latest",
            "qwen3:0.6b",
            "qwen3:1.7b",
            "llama3.2:3b",
            "gemma4:e4b",
            "minicpm5:2b",
            "qwen3.5:2b",
        ):
            self.assertIn(descartado, modelos)
        self.assertNotIn("gemma4:e2b", modelos)
        self.assertNotIn("gemma3:1b", modelos)

    def test_limpeza_do_pip_usa_python_m_pip_e_nao_o_pip_exe(self):
        # O pip.exe do .venv guarda o caminho de onde o ambiente foi criado e
        # quebra se a pasta foi copiada (falha vista em 24/10/2026).
        texto = self.ler_script("limpar-ramos.ps1")
        self.assertIn("-m pip cache purge", texto)
        self.assertIsNone(re.search(r"^\s*pip\s+cache", texto, re.MULTILINE))

    def test_remocao_com_remove_item_e_apenas_para_pycache(self):
        texto = self.ler_script("limpar-ramos.ps1")
        linhas_remocao = [
            linha for linha in texto.splitlines() if "Remove-Item" in linha
        ]
        self.assertTrue(linhas_remocao)
        self.assertTrue(
            all("__pycache__" in linha for linha in linhas_remocao),
            linhas_remocao,
        )

    def test_ambos_checam_codigo_de_saida_dos_comandos(self):
        for nome in ("testar-ramo.ps1", "limpar-ramos.ps1", "atualizar-clones.ps1"):
            with self.subTest(script=nome):
                self.assertIn("$LASTEXITCODE", self.ler_script(nome))
    def test_atualizar_clones_so_avanca_main_e_nao_mexe_em_dados(self):
        texto = self.ler_script("atualizar-clones.ps1")
        self.assertIn("fetch --prune", texto)
        self.assertIn("pull --ff-only", texto)
        self.assertIn("log -1 --oneline", texto)
        self.assertIn("branch --show-current", texto)
        self.assertIn("quantum-gemini", texto)
        for proibido in ("checkout", "reset", "clean", "dados", "Remove-Item", "stash"):
            self.assertNotIn(proibido, texto)


if __name__ == "__main__":
    unittest.main()
