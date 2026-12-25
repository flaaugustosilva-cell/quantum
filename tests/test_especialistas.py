"""Especialistas de revisão (`.claude/agents/especialista-*.md`): só leitura e todos numa rodada."""
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
AGENTES = sorted((RAIZ / ".claude" / "agents").glob("especialista-*.md"))
COMANDO = RAIZ / ".claude" / "commands" / "especialistas.md"


def cabecalho(caminho):
    bloco = caminho.read_text(encoding="utf-8").split("---\n")[1]
    return dict(linha.split(": ", 1) for linha in bloco.strip().splitlines())


class TestEspecialistas(unittest.TestCase):
    def test_nenhum_especialista_escreve_executa_ou_usa_rede(self):
        self.assertTrue(AGENTES)
        for agente in AGENTES:
            with self.subTest(agente=agente.name):
                dados = cabecalho(agente)
                self.assertEqual(dados["name"], agente.stem)
                self.assertEqual(dados["tools"], "Read, Grep, Glob")
                self.assertIn(dados["model"], {"opus", "sonnet"})
                # Sem aspas, ": " no meio da descrição é YAML inválido e o agente não carrega.
                self.assertRegex(dados["description"], r'^"[^"]+"$')

    def test_todos_proibem_as_pastas_pessoais(self):
        for agente in AGENTES:
            with self.subTest(agente=agente.name):
                self.assertIn("Nunca leia nem liste `dados/`, `biblioteca/`, `notas/`, `.env`",
                              agente.read_text(encoding="utf-8"))

    def test_cada_especialista_esta_em_uma_rodada(self):
        linhas = [linha for linha in COMANDO.read_text(encoding="utf-8").splitlines()
                  if re.match(r"\| \d \|", linha)]
        citados = re.findall(r"`(especialista-[a-z-]+)`", "\n".join(linhas))
        self.assertEqual(sorted(citados), [agente.stem for agente in AGENTES])

    def test_a_rodada_nao_junta_nao_publica_e_nao_troca_de_agente(self):
        texto = COMANDO.read_text(encoding="utf-8")
        self.assertIn("**nunca junta na `main` e nunca publica**", texto)
        self.assertIn("Nunca use agente com mais ferramentas", texto)


if __name__ == "__main__":
    unittest.main()
