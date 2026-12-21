"""T31 Leva 3 (D11 e D12): dependências fixas e guia de higiene.

Testes só de leitura de texto: sem rede, sem pip, sem Windows real.
"""

import os
import re
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINHA_FIXA = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*==[0-9][A-Za-z0-9._+!-]*$")


def _ler(*partes):
    with open(os.path.join(RAIZ, *partes), encoding="utf-8") as f:
        return f.read()


def _pacotes(nome_arquivo):
    """Linhas não vazias e não comentadas, já conferidas como `nome==versão`."""
    saida = {}
    for numero, linha in enumerate(_ler(nome_arquivo).splitlines(), 1):
        linha = linha.strip()
        if not linha or linha.startswith("#"):
            continue
        if not LINHA_FIXA.match(linha):
            raise AssertionError(f"{nome_arquivo}:{numero}: linha fora de nome==versão: {linha!r}")
        nome, versao = linha.split("==")
        chave = re.sub(r"[-_.]+", "-", nome).lower()
        if chave in saida:
            raise AssertionError(f"{nome_arquivo}:{numero}: pacote repetido: {nome}")
        saida[chave] = versao
    return saida


class TestDependenciasFixas(unittest.TestCase):
    def test_requirements_so_tem_nome_igual_versao(self):
        self.assertTrue(_pacotes("requirements.txt"))

    def test_lock_so_tem_nome_igual_versao(self):
        self.assertTrue(_pacotes("requirements-lock.txt"))

    def test_lock_contem_as_diretas_com_as_mesmas_versoes(self):
        diretas = _pacotes("requirements.txt")
        lock = _pacotes("requirements-lock.txt")
        for nome, versao in diretas.items():
            self.assertEqual(lock.get(nome), versao, f"{nome} diferente ou ausente no lock")

    def test_requirements_tem_as_tres_diretas_conhecidas(self):
        self.assertEqual(set(_pacotes("requirements.txt")), {"ollama", "httpx", "psutil", "cryptography", "pillow"})  # cryptography: P6, 20/12/2026

    def test_lock_tem_exatamente_o_fecho_esperado(self):
        # Lista fixa: pacote novo no lock (ex.: openai, google-auth) só entra se alguém mudar este teste de propósito.
        esperado = {
            "ollama", "httpx", "psutil", "anyio", "certifi", "httpcore", "h11", "idna", "pydantic",
            "pydantic-core", "annotated-types", "typing-extensions", "typing-inspection",
            "pillow",  # P10: captura da tela (só sob pedido, só em memória)
            "cryptography", "cffi", "pycparser",  # P6 (20/12/2026, cartão do Flavio): conta_pc.py
        }
        self.assertEqual(set(_pacotes("requirements-lock.txt")), esperado)

    def test_lock_sem_caminho_pessoal_url_ou_editavel(self):
        texto = _ler("requirements-lock.txt")
        for proibido in (" @ ", "file:", "://", "-e ", "--index-url", "--extra-index-url", "\\", "C:", "Users"):
            self.assertNotIn(proibido, texto, f"requirements-lock.txt não pode ter {proibido!r}")
        self.assertNotRegex(texto, r"(?i)(api[_-]?key|token|senha|password|secret)")
        self.assertNotRegex(texto, r"(sk-[A-Za-z0-9]{8,}|gh[pousr]_[A-Za-z0-9]{8,}|AKIA[0-9A-Z]{8,}|AIza[0-9A-Za-z_-]{10,})")

    def test_lock_tem_instrucoes_em_comentario_no_topo(self):
        linhas = _ler("requirements-lock.txt").splitlines()
        self.assertTrue(linhas[0].startswith("#"))
        self.assertIn("pip freeze", "\n".join(linhas[:10]))


class TestGuiaDeHigiene(unittest.TestCase):
    def setUp(self):
        self.texto = _ler("docs", "guia_seguranca_navegacao.md")

    def test_cabe_em_uma_pagina(self):
        self.assertLessEqual(len(self.texto.splitlines()), 60)

    def test_cobre_os_itens_da_d12(self):
        minusculo = self.texto.lower()
        for trecho in (
            "atualizado", "extensões", "oficial", "patrocinado", "encurtador", "baixe agora",
            "conferir arquivo", "microsoft defender", "macro", "senha", "duas etapas",
            "desconecte", "compactado", "verificação completa", "outro aparelho", "dependabot", "hash",
        ):
            self.assertIn(trecho, minusculo, f"guia sem o item: {trecho}")

    def test_nao_promete_seguranca_total(self):
        minusculo = self.texto.lower()
        self.assertIn("nenhum programa protege contra", minusculo)
        for proibido in ("100% seguro", "totalmente seguro", "garante que é seguro"):
            self.assertNotIn(proibido, minusculo)

    def test_sem_chave_ou_caminho_pessoal(self):
        self.assertNotRegex(self.texto, r"(?i)(sk-[a-z0-9]{8,}|C:\\Users|api_key\s*=)")


if __name__ == "__main__":
    unittest.main()
