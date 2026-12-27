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
        obrigatorios |= {p.relative_to(RAIZ).as_posix() for p in (RAIZ / ".claude").rglob("*") if p.is_file()}
        # Fixadas antes de medir (docs/regras/governa-o-sistema.md, T28): não mudam.
        obrigatorios |= {"docs/regua_t28.md", "tests/fixtures_t28/conjuntos.json"}
        self.assertEqual(sorted(obrigatorios - arquivos), [])

    def test_quem_age_e_o_guardiao_estao_no_manifesto(self):
        """22e (M8): o que age, decide ou prova a decisão pede a frase do Flavio para mudar."""
        import auditoria_codigo
        arquivos = set(carregar_manifesto()["arquivos"])
        obrigatorios = {
            "observar_tela.py", "fila_celular.py", "caminhos_dados.py", "iniciar_guardiao.py", "ferramentas/conta_pc.py",
            "ferramentas/preparar-conta-guardiao.ps1", "ferramentas/guardiao-isolado.cmd",
            "ferramentas/abrir-guardiao.ps1",
            "ferramentas/desfazer-conta-guardiao.ps1", "tests/test_024_delegacao.py", "tests/test_aviso_guardiao.py",
            "tests/test_p10_observar_tela.py", "tests/test_p11_fila_celular.py", "tests/test_p12_agir_tela.py",
            "tests/test_p6_conta_pc.py",
        }
        # Arquivo novo destes grupos entra sozinho na exigência.
        obrigatorios |= {f"guardiao/{p.name}" for p in (RAIZ / "guardiao").glob("*.py")}
        obrigatorios |= {f"tests/{p.name}" for p in (RAIZ / "tests").glob("test_02[1-9]*.py")}
        obrigatorios |= {p.name for p in modulos_do_quantum()
                         if "exigir_autorizacao(" in p.read_text(encoding="utf-8-sig")}
        obrigatorios |= set(auditoria_codigo._CTYPES_PERMITIDO)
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


def _nome_pontuado(no):
    """`a.b.c` de um nó Name/Attribute, ou None."""
    partes = []
    while isinstance(no, ast.Attribute):
        partes.append(no.attr)
        no = no.value
    if isinstance(no, ast.Name):
        partes.append(no.id)
        return ".".join(reversed(partes))
    return None


def _acessos_proibidos(codigo, privados):
    """Acessos ao portão por fora que o teste recusa (lista de (linha, descrição)).

    1. atributo com nome privado do portão (`p._freio`);
    2. texto igual a um nome privado como argumento de QUALQUER chamada, por posição ou
       palavra-chave (`setattr`, `object.__setattr__`, `builtins.getattr`, `attrgetter`...);
    3. `vars(...)` ou `__dict__` em módulo que importa `autorizacao`;
    4. atribuir ou apagar algo dentro de `autorizacao.` ou `PortaoAutorizacao.`.
    Não pega nome montado em tempo de execução: esse limite fica para o guardião (02.3).
    """
    arvore = ast.parse(codigo)
    importa_portao = any(
        (isinstance(no, ast.Import) and any(a.name == "autorizacao" for a in no.names))
        or (isinstance(no, ast.ImportFrom) and no.module == "autorizacao")
        for no in ast.walk(arvore)
    )
    achados = []
    for no in ast.walk(arvore):
        if isinstance(no, ast.Attribute) and no.attr in privados:
            achados.append((no.lineno, no.attr))
        if isinstance(no, ast.Call):
            valores = list(no.args) + [k.value for k in no.keywords]
            for valor in valores:
                if isinstance(valor, ast.Constant) and valor.value in privados:
                    achados.append((no.lineno, valor.value))
            if importa_portao and isinstance(no.func, ast.Name) and no.func.id == "vars":
                achados.append((no.lineno, "vars()"))
        if importa_portao and isinstance(no, ast.Attribute) and no.attr == "__dict__":
            achados.append((no.lineno, "__dict__"))
        alvos = []
        if isinstance(no, (ast.Assign, ast.Delete)):
            alvos = no.targets
        elif isinstance(no, (ast.AugAssign, ast.AnnAssign)):
            alvos = [no.target]
        for alvo in alvos:
            nome = _nome_pontuado(alvo.value if isinstance(alvo, ast.Subscript) else alvo)
            if nome and nome.split(".")[0] in ("autorizacao", "PortaoAutorizacao") and "." in nome:
                achados.append((no.lineno, f"altera {nome}"))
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
        self.assertEqual(
            achados, [],
            "Acesso por fora às partes internas do portão (se for só um nome igual em outra "
            "classe, renomeie: o teste compara nomes).")

    def test_o_detector_acha_o_ataque_da_auditoria(self):
        # Prova do teste: o código da prova de conceito R1 é apanhado.
        ataque = ("p._ler_terminal = lambda _: 'CONFIRMO'\n"
                  "p._aprovacoes.add('x')\n"
                  "setattr(p, '_freio', False)\n")
        nomes = [nome for _, nome in _acessos_proibidos(ataque, self.PRIVADOS)]
        self.assertEqual(sorted(nomes), ["_aprovacoes", "_freio", "_ler_terminal"])

    def test_o_detector_acha_as_outras_formas_diretas(self):
        # Achados M4 da revisão independente da 02.0: cada forma abaixo precisa ser apanhada.
        casos = {
            "object.__setattr__(p, '_freio', False)": "_freio",
            "import builtins\nbuiltins.setattr(p, '_freio', False)": "_freio",
            "setattr(p, name='_aprovacoes', value=set())": "_aprovacoes",
            "import operator\noperator.attrgetter('_ler_terminal')(p)": "_ler_terminal",
            "import autorizacao\nvars(p)['x'] = 1": "vars()",
            "import autorizacao\np.__dict__['x'] = 1": "__dict__",
            "import autorizacao\nautorizacao.FRASE_CONFIRMACAO = 'sim'": "altera autorizacao.FRASE_CONFIRMACAO",
            "import autorizacao\nautorizacao.PortaoAutorizacao.propor = None": "altera autorizacao.PortaoAutorizacao.propor",
            "from autorizacao import PortaoAutorizacao\nPortaoAutorizacao.propor = None": "altera PortaoAutorizacao.propor",
            "import autorizacao\ndel autorizacao.RISCOS": "altera autorizacao.RISCOS",
        }
        for codigo, esperado in casos.items():
            with self.subTest(codigo=codigo):
                nomes = [nome for _, nome in _acessos_proibidos(codigo, self.PRIVADOS)]
                self.assertIn(esperado, nomes)

    def test_uso_normal_do_portao_nao_e_achado(self):
        codigo = ("import autorizacao\n"
                  "p = autorizacao.PortaoAutorizacao(registro={})\n"
                  "p.propor('x', {}, motivo='m')\np.acionar_freio()\n")
        self.assertEqual(_acessos_proibidos(codigo, self.PRIVADOS), [])


class TestAmbienteHermetico(unittest.TestCase):
    def test_suite_roda_sem_chaves_e_sem_proxy(self):
        from tests import sentinela_ambiente
        presentes = [n for n in sentinela_ambiente.VARIAVEIS_DE_SERVICO
                     + sentinela_ambiente.VARIAVEIS_DE_PROXY if n in os.environ]
        self.assertEqual(presentes, [])
        # Qualquer outra chave do PC (ex.: *_API_KEY, *_TOKEN) também sai (revisão B3).
        sobras = [n for n in os.environ if n.upper().endswith(sentinela_ambiente.SUFIXOS_DE_SEGREDO)]
        self.assertEqual(sobras, [])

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
        # "git merge-base" só pergunta; "git merge" juntaria.
        self.assertNotRegex(minusculo, r"git merge(?!-base)")
        for proibido in ("git push", "branch -d", "--force", "reset --hard",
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
        self.assertIn("-cne $fraseCommit", self.texto)

    def test_utf8_no_powershell_5(self):
        # Observação 1 do Flavio (02.1): console e Python em UTF-8 só durante o script, e volta no fim.
        for trecho in ("[Console]::OutputEncoding = $utf8", "$OutputEncoding = $utf8",
                       "'PYTHONUTF8', '1'", "'PYTHONIOENCODING', 'utf-8'",
                       "[Console]::OutputEncoding = $codificacaoConsole"):
            self.assertIn(trecho, self.texto)

    def test_contagens_separadas(self):
        # Observação 2 do Flavio (02.1): aprovados, pulados, reprovados e erros separados.
        for trecho in ("aprovados: $aprovados", "pulados: $pulados", "reprovados: $reprovados",
                       "erros: $erros", "'expected failures'", "'unexpected successes'"):
            self.assertIn(trecho, self.texto)
        self.assertIn("$reprovados -gt 0 -or $erros -gt 0", self.texto)
        # Revisão 02.1, B8: linha final lida com diferença de maiúsculas e Python sem buffer.
        self.assertIn("-cmatch '^(OK|FAILED)", self.texto)
        self.assertIn("'PYTHONUNBUFFERED', '1'", self.texto)
        self.assertIn("'PYTHONUNBUFFERED', $pythonSemBuffer", self.texto)

    def test_confere_repositorio_e_commit_depois_da_suite_e_da_frase(self):
        # Observação 3 do Flavio (02.1): repositório, commit e ramo conferidos depois da suíte e
        # depois da frase; a frase leva o commit verificado.
        _, _, depois_suite = self.texto.partition("& python -m unittest discover")
        self.assertGreaterEqual(depois_suite.count("git status --porcelain"), 2)
        self.assertGreaterEqual(depois_suite.count("-ne $commitInicio"), 2)
        self.assertGreaterEqual(depois_suite.count("-ne $ramo"), 2)
        self.assertIn('$fraseCommit = "$frase $commitCurto"', self.texto)
        self.assertIn("-cne $fraseCommit", self.texto)
        depois_frase = self.texto.partition("Read-Host")[2]
        self.assertIn("git status --porcelain", depois_frase)
        self.assertIn("-ne $commitInicio", depois_frase)
        self.assertLess(self.texto.index("$commitInicio = (git rev-parse HEAD)"),
                        self.texto.index("& python -m unittest discover"))

    def test_recusa_rodar_no_main(self):
        self.assertIn("$ramo -eq 'main'", self.texto)

    def test_base_fixa_sem_parametro(self):
        # Revisão M2: sem `param(...)`, ninguém troca a base para esconder arquivos mudados.
        self.assertNotIn("param(", self.texto.lower())
        self.assertIn("$Base = 'origin/main'", self.texto)
        self.assertIn("git merge-base --is-ancestor $Base HEAD", self.texto)

    def test_stderr_do_unittest_nao_derruba_o_powershell_5(self):
        # Revisão M1: no 5.1, 2>&1 com 'Stop' pararia no primeiro texto do stderr.
        antes, _, depois = self.texto.partition("& python -m unittest discover")
        self.assertTrue(antes.rstrip().endswith("$saida ="))
        self.assertIn("$ErrorActionPreference = 'Continue'", antes.splitlines()[-2])
        self.assertIn("$ErrorActionPreference = 'Stop'", depois.split("\n", 3)[2])


if __name__ == "__main__":
    unittest.main()
