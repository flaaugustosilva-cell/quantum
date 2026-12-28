"""Skills do projeto (rodada 004): os dois agentes leem o mesmo procedimento, e nenhuma Skill pede permissão."""
import json
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DOCS = RAIZ / "docs" / "skills"
PASTAS = (RAIZ / ".claude" / "skills", RAIZ / ".agents" / "skills")
NOMES = {
    "quantum-atualizar", "quantum-instalar", "quantum-testar", "quantum-auditar", "quantum-otimizar",
    "quantum-programar", "quantum-documentar", "quantum-interface", "quantum-sincronizar", "quantum-seguranca",
    "teia-evoluir", "universidade-evoluir",
}
SECOES = ["Objetivo", "Quando usar", "Procedimento", "Limites", "Validação", "Resultado esperado"]


def ler(arquivo):
    return arquivo.read_text(encoding="utf-8")


def partes(texto):
    pedacos = re.split(r"^## (.+)$", texto, flags=re.M)
    return dict(zip(pedacos[1::2], (p.strip() for p in pedacos[2::2])))


class TestSkills(unittest.TestCase):
    def test_as_mesmas_doze_nos_tres_lugares(self):
        for pasta in PASTAS:
            self.assertEqual({p.name for p in pasta.iterdir()}, NOMES)
            for nome in NOMES:  # só o atalho: nenhum script ou anexo dentro da Skill
                self.assertEqual([p.name for p in (pasta / nome).iterdir()], ["SKILL.md"])
        self.assertEqual({p.stem for p in DOCS.glob("*.md")} - {"README", "habilidades-do-quantum"}, NOMES)

    def test_atalhos_iguais_e_descricao_igual_ao_documento(self):
        for nome in sorted(NOMES):
            with self.subTest(skill=nome):
                a, b = (ler(pasta / nome / "SKILL.md") for pasta in PASTAS)
                self.assertEqual(a, b)
                cabeca = re.fullmatch(r"---\n(.*?)\n---\n(.*)", a, re.S)
                campos = dict(linha.split(": ", 1) for linha in cabeca.group(1).splitlines())
                # Só nome e descrição: nada de `allowed-tools`, `hooks` ou modelo, que dariam poder à Skill.
                self.assertEqual(set(campos), {"name", "description"})
                self.assertEqual(campos["name"], nome)
                # Aspas sempre: ": " solto na descrição é YAML inválido, e um leitor estrito ignoraria a Skill.
                self.assertRegex(campos["description"], r'^"[^"\\]+"$')
                campos["description"] = campos["description"][1:-1]
                self.assertEqual(campos["description"], partes(ler(DOCS / f"{nome}.md"))["Quando usar"])
                self.assertLessEqual(len(campos["description"]), 1024)
                self.assertIn(f"docs/skills/{nome}.md", cabeca.group(2))
                self.assertNotIn("!`", a)  # no Claude Code isso rodaria um comando ao abrir a Skill

    def test_documentos_completos_e_com_caminhos_que_existem(self):
        for nome in sorted(NOMES):
            texto = ler(DOCS / f"{nome}.md")
            with self.subTest(skill=nome):
                secoes = partes(texto)
                self.assertEqual(list(secoes), SECOES)
                self.assertTrue(all(len(t) > 20 for t in secoes.values()))
                self.assertIn("não dá permissão nova", secoes["Limites"])
                for trecho in re.findall(r"`([^`]+)`", texto):
                    for caminho in re.findall(r"(?:[\w.-]+[/\\])*[\w.-]+\.(?:md|py|ps1|js|css|cmd|json)\b", trecho):
                        if caminho in {"test_x.py"}:
                            continue
                        nomes = [RAIZ / caminho.replace("\\", "/"), RAIZ / "docs/estado" / caminho,
                                 RAIZ / "ferramentas" / caminho, RAIZ / "universidade" / caminho]
                        self.assertTrue(any(p.exists() for p in nomes), caminho)

    def test_todas_governam(self):
        manifesto = json.loads(ler(RAIZ / "manifesto_governanca.json"))["arquivos"]
        for arquivo in [*DOCS.glob("*.md"), *PASTAS[0].rglob("*.md"), *PASTAS[1].rglob("*.md")]:
            self.assertIn(arquivo.relative_to(RAIZ).as_posix(), manifesto)

    def test_conferidor_nao_promete_o_que_nao_rodou(self):
        texto = ler(RAIZ / "ferramentas" / "conferir-tudo.ps1")
        self.assertIn("NÃO RODOU", texto)
        for proibido in ("git push", "git merge", "git checkout", "Remove-Item", "avaliar_", "Set-Acl"):
            self.assertNotIn(proibido, texto)


if __name__ == "__main__":
    unittest.main()
