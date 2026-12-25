"""docs/dependencias.md acompanha as versões reais do projeto. Só lê texto: sem rede e sem pip."""

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def _ler(relativo):
    return (RAIZ / relativo).read_text(encoding="utf-8")


def _tabela(texto, titulo):
    """{nome: colunas} das linhas de tabela da seção `## titulo`."""
    secao = texto.split(f"\n## {titulo}", 1)[1].split("\n## ", 1)[0]
    linhas = [[c.strip() for c in l.strip("|").split("|")] for l in secao.splitlines() if l.startswith("|")]
    return {colunas[0]: colunas[1:] for colunas in linhas[2:]}


class TestDependenciasDoc(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        texto = _ler("docs/dependencias.md")
        cls.python = _tabela(texto, "Pacotes Python")
        cls.app = _tabela(texto, "Universidade (App) e ponte")
        cls.ferramentas = _tabela(texto, "Ferramentas e modelos")

    def _fixados(self, arquivo):
        return dict(l.split("==") for l in _ler(arquivo).splitlines() if l and not l.startswith("#"))

    def test_pacotes_python_iguais_ao_lock(self):
        self.assertEqual({n: c[0] for n, c in self.python.items()}, self._fixados("requirements-lock.txt"))

    def test_diretas_iguais_ao_requirements(self):
        diretas = {n for n, c in self.python.items() if c[2] == "direta"}
        self.assertEqual(diretas, set(self._fixados("requirements.txt")))

    def test_todo_pacote_tem_licenca_origem_e_resultado(self):
        for nome, colunas in self.python.items():
            self.assertEqual(len(colunas), 6, nome)
            self.assertTrue(all(colunas), nome)
            self.assertTrue(colunas[4].startswith("https://"), nome)

    def test_playwright_na_versao_do_package_json(self):
        versao = re.search(r'"playwright": "([^"]+)"', _ler("universidade/package.json")).group(1)
        self.assertEqual(self.app["playwright"][0], versao)

    def test_ponte_continua_sem_dependencias(self):
        self.assertNotRegex(_ler("ponte/package.json"), r'(?i)"\w*dependencies"')

    def test_tailwind_na_versao_do_css(self):
        versao = re.search(r"tailwindcss v([0-9.]+)", _ler("universidade/fonte/idiomas-base.html")).group(1)
        self.assertEqual(self.app["Tailwind CSS"][0], versao)

    def test_ollama_na_versao_do_codespace(self):
        versao = re.search(r"ollama/ollama:([0-9.]+)", _ler(".devcontainer/Dockerfile")).group(1)
        self.assertIn(versao, self.ferramentas["Ollama"][0])

    def test_acoes_do_ci_na_versao_usada(self):
        usadas = set()
        for arquivo in (".github/workflows/ci.yml", ".github/workflows/teia.yml", "universidade/.github/workflows/testes.yml"):
            usadas |= set(re.findall(r"uses: ([\w./-]+)@(\S+)", _ler(arquivo)))
        escritas = {(n, c[0]) for n, c in self.ferramentas.items() if n.startswith("actions/")}
        self.assertEqual(escritas, usadas)

    def test_licencas_do_app_existem_e_estao_no_leia_me(self):
        leia_me = _ler("universidade/vendor/LEIA-ME.md")
        citadas = set(re.findall(r"`(LICENCA-[^`]+)`", leia_me))
        existentes = {p.name for p in (RAIZ / "universidade" / "vendor").glob("LICENCA-*")}
        self.assertEqual(citadas, existentes)
        for nome in ("Lucide", "Tailwind", "Hanzi Writer", "hanzi-writer-data"):
            self.assertIn(nome, leia_me)


if __name__ == "__main__":
    unittest.main()
