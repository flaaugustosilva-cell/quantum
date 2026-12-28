"""A passagem só está completa com os dois arquivos e o próximo agente certo."""

import json
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
RODADAS = RAIZ / "docs" / "rodadas"


def ler(arquivo):
    return arquivo.read_text(encoding="utf-8")


class TestRodadas(unittest.TestCase):
    def setUp(self):
        self.atual = json.loads(ler(RAIZ / "docs/estado/ESTADO_ATUAL.json"))["rodada"]

    def test_historico_sem_lacunas_e_com_alternancia(self):
        pastas = sorted(p for p in RODADAS.iterdir() if p.is_dir() and p.name[0].isdigit())
        self.assertGreater(len(pastas), 0)
        self.assertEqual(self.atual["numero"], len(pastas))
        for numero in range(1, len(pastas) + 1):
            autor, destino = ("Codex", "Claude") if numero % 2 else ("Claude", "Codex")
            pasta = RODADAS / f"{numero:03d}-{autor.lower()}"
            self.assertIn(pasta, pastas)
            relatorio = ler(pasta / "RELATORIO.md")
            prompt = ler(pasta / f"PROMPT-{destino.upper()}.md")
            with self.subTest(rodada=numero):
                self.assertIn(autor, relatorio)
                self.assertIn("auditoria", relatorio.lower())
                self.assertIn("testes", relatorio.lower())
                self.assertIn(destino, prompt)
                self.assertIn(f"{numero + 1:03d}", prompt)
                termos = ["auditoria das atualizações", "grande atualização", "relatório", "prompt", autor.lower()]
                if numero < 10:
                    termos.append("esforço máximo")
                else:  # decisão do Flavio de 28/12/2026: o modelo e o esforço necessários, logo no começo do prompt
                    self.assertIn("**modelo e esforço:**", prompt[:400].lower())
                for termo in termos:
                    self.assertIn(termo, prompt.lower())
        self.assertEqual((self.atual["autor"], self.atual["proximo"]), (autor, destino))
        self.assertEqual(self.atual["relatorio"], (pasta / "RELATORIO.md").relative_to(RAIZ).as_posix())
        self.assertEqual(self.atual["prompt"], (pasta / f"PROMPT-{destino.upper()}.md").relative_to(RAIZ).as_posix())

    def test_passagem_preserva_pedido_de_prompt_curto_no_chat(self):
        # Confere a instrução escrita. A entrega no chat é verificada no encerramento.
        arquivos = [RAIZ / "docs/regras/rodadas.md", RAIZ / "docs/skills/quantum-documentar.md"]
        for numero in range(7, self.atual["numero"] + 1):
            autor, destino = ("codex", "CLAUDE") if numero % 2 else ("claude", "CODEX")
            arquivos.append(RODADAS / f"{numero:03d}-{autor}" / f"PROMPT-{destino}.md")
        for arquivo in arquivos:
            with self.subTest(arquivo=arquivo):
                paragrafos = ler(arquivo).lower().split("\n\n")
                termos = ("prompt completo", "prompt curto", "no chat", "bloco de código")
                self.assertTrue(
                    any(all(t in " ".join(p.split()) for t in termos) for p in paragrafos),
                    f"{arquivo.name} deve reunir os dois prompts e a entrega no chat na mesma orientação",
                )

    def test_versoes_de_produto(self):
        import main
        componentes = json.loads(ler(RAIZ / "docs/estado/ESTADO_ATUAL.json"))["componentes"]
        self.assertEqual(componentes["quantum"]["versao"], main.VERSAO)
        if self.atual["numero"] == 1:
            for nome in ("quantum", "app", "teia"):
                self.assertEqual(componentes[nome]["versao"], "1.0")

    def test_resumo_aponta_para_a_mesma_passagem(self):
        resumo = ler(RAIZ / "docs/estado/CONTEXTO_ATIVO.md")
        for campo in ("relatorio", "prompt"):
            self.assertIn(self.atual[campo].removeprefix("docs/"), resumo)
        self.assertIn(self.atual["proximo"], resumo)

    def test_entradas_dos_dois_agentes_apontam_para_a_mesma_regra(self):
        for arquivo in ("AGENTS.md", "CLAUDE.md", "PROJETO.md", ".claude/commands/proxima.md"):
            with self.subTest(arquivo=arquivo):
                self.assertIn("docs/regras/rodadas.md", ler(RAIZ / arquivo))
        manifesto = json.loads(ler(RAIZ / "manifesto_governanca.json"))["arquivos"]
        for arquivo in ("docs/regras/rodadas.md", "tests/test_rodadas.py",
                        "comandos.py", "tests/test_comandos_diretos.py"):
            self.assertIn(arquivo, manifesto)
