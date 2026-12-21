"""Q1 (12/12/2026): nenhuma chave ou token no código da ponte (achado M1 da revisão independente)."""

import unittest
from pathlib import Path

from ferramentas import verificar_vazamento as vazamento

RAIZ = Path(__file__).resolve().parent.parent
# Padrões de segredo de verdade (sem os de nome de variável, e-mail e endereço, que a ponte usa de propósito).
TIPOS = {"chave da Groq", "chave estilo OpenAI", "token do GitHub", "chave da AWS", "chave do Google",
         "token do Slack", "token da Cloudflare", "chave privada", "token da ponte", "chave da Tavily",
         "token JWT", "cabeçalho com token"}


class TestPonteSemSegredo(unittest.TestCase):
    def test_nenhum_segredo_nos_arquivos_da_ponte(self):
        arquivos = [p for p in (RAIZ / "ponte").rglob("*") if p.is_file() and "node_modules" not in p.parts]
        self.assertTrue(any(p.name == "worker.js" for p in arquivos))
        padroes = [(nome, padrao) for nome, padrao in vazamento.PADROES if nome in TIPOS]
        self.assertEqual(len(padroes), len(TIPOS))
        for arquivo in arquivos:
            texto = arquivo.read_text(encoding="utf-8")
            for nome, padrao in padroes:
                self.assertIsNone(padrao.search(texto), f"{arquivo.relative_to(RAIZ)}: {nome}")

    def test_configuracao_sem_segredo_e_sem_registros(self):
        toml = (RAIZ / "ponte" / "wrangler.toml").read_text(encoding="utf-8")
        self.assertNotIn("GROQ_API_KEY", toml.split("[vars]", 1)[1])
        self.assertNotIn("TOKENS_SHA256", toml.split("[vars]", 1)[1])
        self.assertIn("[observability]\nenabled = false", toml)
        self.assertIn("invocation_logs = false", toml)

    def test_ponte_nao_registra_nada(self):
        js = (RAIZ / "ponte" / "worker.js").read_text(encoding="utf-8")
        self.assertNotIn("console.", js)


if __name__ == "__main__":
    unittest.main()
