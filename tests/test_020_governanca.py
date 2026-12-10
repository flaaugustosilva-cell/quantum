"""Etapa 02, pacote 02.0: base de confiança (governa o sistema).

O que este arquivo prova, sem rede, sem chave e sem modelo:

1. Manifesto: cada arquivo que governa o sistema tem o SHA-256 registrado em
   `manifesto_governanca.json`. Mudar um byte de um deles (por exemplo, `autorizacao.py`) sem
   atualizar o manifesto quebra a suíte. Atualizar o manifesto é um ato visível no diff, e o
   verificador `ferramentas/verificar-antes-de-juntar.ps1` pede a frase do Flavio antes de juntar.
   O hash ignora a diferença CRLF/LF (Git no Windows), para valer igual nos dois sistemas.
2. Tudo que o `PROJETO.md` chama de "arquivo que governa o sistema" está no manifesto.
3. Portão: nenhum módulo do QUANTUM, fora do `autorizacao.py`, toca as partes internas do
   `PortaoAutorizacao` (`_ler_terminal`, `_aprovacoes`, `_recibos`, `_freio`...), nem por
   `getattr`/`setattr`. É a trava interina do achado R1 da auditoria da Etapa 01, até o guardião
   em processo separado (pacotes 02.2 e 02.3).
4. Ambiente: a suíte roda sem chaves e sem proxy (sentinela), e sem a chave da Tavily um pedido
   de pesquisa não pergunta nada e não abre conexão.
5. Camadas: os testes externos ficam fora da suíte oficial e são pulados sem pedido explícito.

Limite conhecido (registrado no relatório): isto DETECTA mudança; não IMPEDE quem pode escrever
no repositório de mudar código e manifesto juntos. Impedir é papel do guardião isolado (02.3).
"""

import ast
import hashlib
import json
import os
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MANIFESTO = RAIZ / "manifesto_governanca.json"


def sha256_normalizado(caminho):
    """SHA-256 do conteúdo com CRLF trocado por LF (igual no Windows e no Linux)."""
    dados = Path(caminho).read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(dados).hexdigest()


def carregar_manifesto():
    with open(MANIFESTO, encoding="utf-8") as arquivo:
        return json.load(arquivo)


def modulos_do_quantum():
    """Os .py de produção: a raiz do projeto (os testes ficam de fora de propósito)."""
    return sorted(p for p in RAIZ.glob("*.py") if p.is_file())


class TestManifesto(unittest.TestCase):
    def test_formato(self):
        manifesto = carregar_manifesto()
        self.assertEqual(set(manifesto), {"versao_base", "commit_base", "testes_minimos",
                                          "algoritmo", "arquivos"})
        self.assertEqual(manifesto["algoritmo"], "sha256-lf")
        self.assertIsInstance(manifesto["testes_minimos"], int)
        self.assertGreaterEqual(manifesto["testes_minimos"], 3080)  # linha de base v1.51.2
        for nome, valor in manifesto["arquivos"].items():
            with self.subTest(arquivo=nome):
                self.assertNotIn("\\", nome)  # caminho com / nos dois sistemas
                self.assertFalse(nome.startswith(("/", "..", "dados/", "biblioteca/", "notas/")))
                self.assertRegex(valor, r"^[0-9a-f]{64}$")

    def test_cada_arquivo_governado_confere_com_o_manifesto(self):
        manifesto = carregar_manifesto()
        diferentes = []
        for nome, esperado in sorted(manifesto["arquivos"].items()):
            caminho = RAIZ / nome
            if not caminho.is_file():
                diferentes.append(f'"{nome}": AUSENTE')
                continue
            atual = sha256_normalizado(caminho)
            if atual != esperado:
                diferentes.append(f'"{nome}": "{atual}"')
        self.assertEqual(
            diferentes, [],
            "Arquivos que governam o sistema mudaram sem atualizar o manifesto. Se a mudança foi "
            "pedida pelo Flavio e revisada, troque no manifesto_governanca.json:\n  "
            + ",\n  ".join(diferentes),
        )

    def test_o_projeto_md_nao_tem_arquivo_governado_fora_do_manifesto(self):
        texto = (RAIZ / "PROJETO.md").read_text(encoding="utf-8")
        secao = texto.split("## Arquivos que governam o sistema", 1)[1].split("### Regras do portão", 1)[0]
        citados = set(re.findall(r"`([\w/]+\.py)`", secao))
        self.assertGreater(len(citados), 20)
        faltando = sorted(citados - set(carregar_manifesto()["arquivos"]))
        self.assertEqual(faltando, [])

    def test_regras_verificador_e_sentinelas_estao_no_manifesto(self):
        arquivos = set(carregar_manifesto()["arquivos"])
        obrigatorios = {
            "autorizacao.py", "PROJETO.md", "CLAUDE.md", "GEMINI.md",
            ".claude/settings.json", ".claude/agents/revisor-independente.md",
            "ferramentas/verificar-antes-de-juntar.ps1",
            "tests/__init__.py", "tests/sentinela_rede.py", "tests/sentinela_dados.py",
            "tests/sentinela_ambiente.py", "tests/test_020_governanca.py",
        }
        obrigatorios |= {f"docs/regras/{p.name}" for p in (RAIZ / "docs" / "regras").glob("*.md")}
        self.assertEqual(sorted(obrigatorios - arquivos), [])

    def test_mudar_um_byte_quebra_a_conferencia(self):
        # Prova do teste: o hash de autorizacao.py com um byte a mais não confere.
        manifesto = carregar_manifesto()
        dados = (RAIZ / "autorizacao.py").read_bytes().replace(b"\r\n", b"\n") + b"#"
        self.assertNotEqual(hashlib.sha256(dados).hexdigest(), manifesto["arquivos"]["autorizacao.py"])

    def test_crlf_e_lf_dao_o_mesmo_hash(self):
        import tempfile
        with tempfile.TemporaryDirectory() as pasta:
            a, b = Path(pasta, "a.txt"), Path(pasta, "b.txt")
            a.write_bytes(b"linha 1\nlinha 2\n")
            b.write_bytes(b"linha 1\r\nlinha 2\r\n")
            self.assertEqual(sha256_normalizado(a), sha256_normalizado(b))


# Partes internas do portão: tudo que começa com "_" (sem ser __dunder__) na classe.
def _privados_do_portao():
    arvore = ast.parse((RAIZ / "autorizacao.py").read_text(encoding="utf-8-sig"))
    classe = next(n for n in arvore.body
                  if isinstance(n, ast.ClassDef) and n.name == "PortaoAutorizacao")
    nomes = set()
    for no in ast.walk(classe):
        if isinstance(no, ast.FunctionDef) and no.name.startswith("_") and not no.name.startswith("__"):
            nomes.add(no.name)
        if (isinstance(no, ast.Attribute) and isinstance(no.value, ast.Name)
                and no.value.id == "self" and no.attr.startswith("_")
                and not no.attr.startswith("__")):
            nomes.add(no.attr)
    return nomes


def _acessos_proibidos(codigo, privados):
    achados = []
    for no in ast.walk(ast.parse(codigo)):
        if isinstance(no, ast.Attribute) and no.attr in privados:
            achados.append((no.lineno, no.attr))
        if (isinstance(no, ast.Call) and isinstance(no.func, ast.Name)
                and no.func.id in {"getattr", "setattr", "delattr", "hasattr"}
                and len(no.args) >= 2 and isinstance(no.args[1], ast.Constant)
                and no.args[1].value in privados):
            achados.append((no.lineno, no.args[1].value))
    return achados


class TestPortaoSoPorDentro(unittest.TestCase):
    PRIVADOS = _privados_do_portao()

    def test_a_lista_de_privados_tem_o_essencial(self):
        for nome in ("_ler_terminal", "_aprovacoes", "_recibos", "_freio", "_registro",
                     "_arquivo_auditoria", "_auditar", "_executar", "_pedir_aprovacao"):
            self.assertIn(nome, self.PRIVADOS)

    def test_nenhum_modulo_fora_do_portao_toca_as_partes_internas(self):
        achados = []
        for caminho in modulos_do_quantum():
            if caminho.name == "autorizacao.py":
                continue
            texto = caminho.read_text(encoding="utf-8-sig")
            for linha, nome in _acessos_proibidos(texto, self.PRIVADOS):
                achados.append(f"{caminho.name}:{linha} {nome}")
        self.assertEqual(achados, [])

    def test_o_detector_acha_o_ataque_da_auditoria(self):
        # Prova do teste: o código da prova de conceito R1 é apanhado.
        ataque = ("p._ler_terminal = lambda _: 'CONFIRMO'\n"
                  "p._aprovacoes.add('x')\n"
                  "setattr(p, '_freio', False)\n")
        nomes = [nome for _, nome in _acessos_proibidos(ataque, self.PRIVADOS)]
        self.assertEqual(sorted(nomes), ["_aprovacoes", "_freio", "_ler_terminal"])


class TestAmbienteHermetico(unittest.TestCase):
    def test_suite_roda_sem_chaves_e_sem_proxy(self):
        from tests import sentinela_ambiente
        presentes = [n for n in sentinela_ambiente.VARIAVEIS_DE_SERVICO
                     + sentinela_ambiente.VARIAVEIS_DE_PROXY if n in os.environ]
        self.assertEqual(presentes, [])

    def test_sem_chave_da_tavily_pesquisa_nao_pergunta_nem_conecta(self):
        import main
        from tests import abrir_nucleo, sentinela_rede
        canal = main.CanalColetor()
        nucleo = abrir_nucleo(canal)
        antes = sentinela_rede.tentativas_de_conexao()
        nucleo.processar("pesquise relatividade geral")
        self.assertEqual(canal.perguntas, [])
        self.assertEqual(sentinela_rede.tentativas_de_conexao(), antes)
        self.assertIn("TAVILY_API_KEY", canal.texto())


class TestCamadasDeTeste(unittest.TestCase):
    def test_testes_externos_ficam_fora_da_suite_e_pulam_sem_pedido(self):
        pasta = RAIZ / "tests_externos"
        self.assertTrue((pasta / "README.md").is_file())
        self.assertFalse((RAIZ / "tests" / "tests_externos").exists())
        texto = (pasta / "test_servicos_reais.py").read_text(encoding="utf-8")
        self.assertIn('os.environ.get("QUANTUM_TESTES_EXTERNOS") == "1"', texto)
        self.assertNotIn("from tests", texto)  # não herda as travas da suíte oficial
        arvore = ast.parse(texto)
        classes = [n for n in arvore.body if isinstance(n, ast.ClassDef)]
        self.assertTrue(classes)
        for classe in classes:
            with self.subTest(classe=classe.name):
                self.assertTrue(any(isinstance(d, ast.Call) and getattr(d.func, "attr", "") == "skipUnless"
                                    for d in classe.decorator_list))


class TestVerificadorLocal(unittest.TestCase):
    def setUp(self):
        self.bruto = (RAIZ / "ferramentas" / "verificar-antes-de-juntar.ps1").read_bytes()
        self.texto = self.bruto.decode("utf-8-sig")

    def test_tem_bom_e_nao_junta_nem_publica(self):
        self.assertTrue(self.bruto.startswith(b"\xef\xbb\xbf"))
        minusculo = self.texto.lower()
        for proibido in ("git merge", "git push", "branch -d", "--force", "reset --hard",
                         "remove-item", "rm -rf", "clean -"):
            self.assertNotIn(proibido, minusculo)

    def test_roda_a_suite_sem_chaves_e_confere_o_minimo(self):
        for trecho in ("python -m unittest discover -s tests -t .", "TAVILY_API_KEY",
                       "OLLAMA_API_KEY", "GROQ_API_KEY", "HTTPS_PROXY", "testes_minimos",
                       "git status --porcelain", "manifesto_governanca.json"):
            self.assertIn(trecho, self.texto)

    def test_arquivo_governado_exige_a_frase_do_flavio(self):
        self.assertIn("CONFIRMO ARQUIVOS QUE GOVERNAM", self.texto)
        self.assertIn("Read-Host", self.texto)
        self.assertIn("-cne $frase", self.texto)

    def test_recusa_rodar_no_main(self):
        self.assertIn("$ramo -eq 'main'", self.texto)


if __name__ == "__main__":
    unittest.main()
