import hashlib
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import gerar_audit_bundle as bundle


class TestGerarAuditBundle(unittest.TestCase):
    def setUp(self):
        self.diretorio = tempfile.TemporaryDirectory()
        self.addCleanup(self.diretorio.cleanup)
        self.root = Path(self.diretorio.name)
        self.output = self.root / "QUANTUM_AUDIT_BUNDLE.md"

    def escrever(self, relativo, conteudo):
        caminho = self.root / relativo
        caminho.parent.mkdir(parents=True, exist_ok=True)
        with caminho.open("w", encoding="utf-8", newline="") as arquivo:
            arquivo.write(conteudo)
        return caminho

    def gerar(self):
        with (
            patch.object(bundle, "ROOT", self.root),
            patch.object(bundle, "OUTPUT", self.output),
            patch.object(bundle, "obter_git_commit", return_value="test"),
            patch.object(bundle, "obter_git_status", return_value="limpo"),
            patch("builtins.print"),
        ):
            bundle.gerar_bundle()
        return self.output.read_text(encoding="utf-8")

    def test_preserva_getenv_e_codigo_python_com_api_key(self):
        codigo = (
            'import os\n'
            'api_key = os.getenv("GEMINI_API_KEY")\n'
            'def criar_cliente(api_key):\n'
            '    return api_key\n'
        )
        caminho = self.escrever("engine.py", codigo)

        texto, _, erro = bundle.ler_arquivo_seguro(caminho)

        self.assertIsNone(erro)
        self.assertEqual(texto, codigo)
        compile(texto, str(caminho), "exec")

    def test_nao_inclui_venvs_caches_env_ou_dados_privados(self):
        self.escrever("app.py", 'import os\nkey = os.getenv("GEMINI_API_KEY")\n')
        caminhos_excluidos = (
            ".venv/lib/python.py",
            ".venv-1/lib/python.py",
            ".venv-2/lib/python.py",
            "venv/lib/python.py",
            "env/lib/python.py",
            "__pycache__/cache.py",
            ".env",
        )
        for caminho in caminhos_excluidos:
            self.escrever(caminho, "não deve ser incluído")

        resultado = self.gerar()

        incluidos = re.findall(r"^# FILE: `([^`]+)`$", resultado, re.MULTILINE)
        for caminho in caminhos_excluidos:
            self.assertNotIn(caminho.replace("\\", "/"), incluidos)
        self.assertIn("app.py", resultado)

    def test_arquivo_com_credencial_e_excluido_por_inteiro_e_reportado(self):
        self.escrever("safe.py", "VALUE = 3\n")
        segredo_falso = "GEMINI_API_KEY=TEST_ONLY_NOT_A_REAL_KEY_1234567890"
        self.escrever("config.py", segredo_falso + "\n")

        resultado = self.gerar()

        self.assertNotIn(segredo_falso, resultado)
        self.assertNotIn("# FILE: `config.py`", resultado)
        self.assertIn("## Arquivos excluídos por segurança", resultado)
        self.assertIn("- `config.py`", resultado)
        self.assertIn("não foi reescrito nem parcialmente mascarado", resultado)

    def test_todos_os_python_incluidos_compilam_e_nao_sao_corrompidos(self):
        codigo_1 = 'import os\napi_key = os.getenv("GEMINI_API_KEY")\n'
        codigo_2 = "def calcular(api_key):\n    return api_key\n"
        self.escrever("engine.py", codigo_1)
        self.escrever("helpers.py", codigo_2)
        resultado = self.gerar()

        arquivos_python = re.findall(
            r"# FILE: `([^`]+\.py)`\n"
            r"\nSHA-256 do conteúdo UTF-8 lido e incluído: `[0-9a-f]+`\n"
            r"\n```python\n(.*?)\n```",
            resultado,
            re.DOTALL,
        )
        self.assertEqual(
            dict(arquivos_python),
            {"engine.py": codigo_1.rstrip(), "helpers.py": codigo_2.rstrip()},
        )
        for nome, codigo in arquivos_python:
            compile(codigo, nome, "exec")

    def test_hash_e_identificado_como_conteudo_incluido(self):
        codigo = 'api_key = os.getenv("GEMINI_API_KEY")\n'
        self.escrever("app.py", codigo)

        resultado = self.gerar()
        digest = hashlib.sha256(codigo.encode("utf-8")).hexdigest()

        self.assertIn(
            f"SHA-256 do conteúdo UTF-8 lido e incluído: `{digest}`",
            resultado,
        )
        self.assertIn(
            "Os hashes SHA-256 identificam o conteúdo exato incluído no bundle",
            resultado,
        )
        self.assertNotIn("hash do arquivo original", resultado.lower())


if __name__ == "__main__":
    unittest.main()
