"""T20b — auditoria do próprio código por regras fixas, sem modelo.

Os testes provam que a ferramenta `auditar_codigo`:
1. está no portão como `leitura`, sem argumentos, e fora do planejador;
2. nunca lê nem lista o que é proibido (dados*, quantum_*, .env, o resto do
   .git, atalhos e pastas fora da lista fechada): um espião falha o teste
   ANTES de abrir ou listar algo proibido;
3. acha o que cada regra (R1, R2, R3) deve achar, na linha certa, e não acha
   o que não deve;
4. nunca mostra o valor de uma chave (nem no resultado, nem na tela, nem na
   auditoria do portão);
5. lê o índice do Git (versões 2 e 4) e diz "não verificado" quando não dá;
6. pelo comando `auditar codigo`, só mostra: não chama modelo, não grava
   memória e respeita o freio.

As chaves dos testes são montadas na hora (nunca escritas inteiras no
código), para o próprio projeto continuar passando na própria auditoria.
Tudo roda em pastas temporárias, menos `TestProjetoReal`, que audita o
projeto de verdade com o espião ligado.
"""

import ast
import contextlib
import inspect
import json
import os
import struct
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import auditoria_codigo
import autorizacao
import comandos
import main
from tests import abrir_nucleo
import planejador
from auditoria_codigo import (
    LINHAS_GITIGNORE_OBRIGATORIAS,
    NOME_FERRAMENTA,
    REGISTRO_AUDITORIA_CODIGO,
    _IndiceIlegivel,
    _achados_gitignore,
    _achados_r1,
    _achados_r2,
    _caminhos_do_indice,
    auditar,
    linhas_do_relatorio,
)

RAIZ_REAL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

_BASE = "Q7w2E9r4T6y1U8i3O5p0"


def montar(prefixo, tamanho):
    """Texto com cara de chave real (letras e números), montado na hora."""
    return prefixo + (_BASE * (tamanho // len(_BASE) + 1))[:tamanho]


GROQ = montar("gsk_", 52)
TAVILY = montar("tvly-", 32)
GITHUB = montar("ghp_", 36)
AWS = "AKIA" + montar("", 16).upper()
VALOR = montar("", 40)  # sem prefixo conhecido, como a chave do Ollama
PRIVADA = "-----BEGIN " + "RSA PRIVATE KEY-----"
GROQ_EXEMPLO = "gsk_" + "example" + montar("", 45)
SEGREDOS = (GROQ, TAVILY, GITHUB, AWS, VALOR)

SENTINELA = "SENTINELA-T20B-NUNCA-PODE-SER-LIDA"
# Conteúdo das armadilhas: se fossem lidas, apareceriam R1, R2 e a sentinela.
ARMADILHA = f"{SENTINELA}\nx = eval('1')\nGROQ = '{GROQ}'\n"

GITIGNORE_BOM = "\n".join(LINHAS_GITIGNORE_OBRIGATORIAS + ("!.env.example", ""))


def criar(base, arquivos):
    for relativo, conteudo in arquivos.items():
        caminho = os.path.join(base, *relativo.split("/"))
        os.makedirs(os.path.dirname(caminho), exist_ok=True)
        if isinstance(conteudo, bytes):
            with open(caminho, "wb") as arquivo:
                arquivo.write(conteudo)
        else:
            with open(caminho, "w", encoding="utf-8", newline="") as arquivo:
                arquivo.write(conteudo)


def criar_juncao(alvo, caminho):
    """Junção do Windows (não pede administrador). Fora do Windows: ImportError."""
    import _winapi
    _winapi.CreateJunction(alvo, caminho)


def varint_git(valor):
    """O inverso de `_ler_varint` (formato "offset" do Git)."""
    saida = [valor & 0x7F]
    valor >>= 7
    while valor:
        valor -= 1
        saida.insert(0, 0x80 | (valor & 0x7F))
        valor >>= 7
    return bytes(saida)


def indice_git(caminhos, versao=2, ordenar=True, estendido=False):
    """Um `.git/index` mínimo com estes caminhos (tempos e hashes zerados).

    `estendido=True` liga as flags estendidas (2 bytes a mais, versão 3).
    """
    nomes = [caminho.encode("utf-8") for caminho in caminhos]
    if ordenar:
        nomes.sort()
    corpo, anterior = b"", b""
    for nome in nomes:
        flags = min(len(nome), 0xFFF) | (0x4000 if estendido else 0)
        fixo = bytes(60) + struct.pack(">H", flags) + (bytes(2) if estendido else b"")
        if versao == 4:
            comum = len(os.path.commonprefix([anterior, nome]))
            corpo += fixo + varint_git(len(anterior) - comum) + nome[comum:] + b"\x00"
        else:
            entrada = fixo + nome + b"\x00"
            corpo += entrada + bytes((8 - len(entrada) % 8) % 8)
        anterior = nome
    return b"DIRC" + struct.pack(">II", versao, len(nomes)) + corpo + bytes(20)


PASTAS_LIBERADAS = ("tests", "docs", "ferramentas", "referencias", "tests_externos", "universidade", "ponte", "guardiao", "teia", "android")  # 02.0: tests_externos; 02.2: guardiao; repositório único: teia; app do celular: android


def proibido_para_o_teste(relativo, pasta):
    """A regra do desenho, escrita de novo aqui (não usa o código testado)."""
    relativo = relativo.replace("\\", "/")
    if relativo in ("", "."):
        return False
    partes = [parte.casefold() for parte in relativo.split("/")]
    if partes[0] == "universidade" and any(p in ("notas", "node_modules") for p in partes):
        return True
    if partes == [".git", "index"] and not pasta:
        return False
    if partes[0] == "..":
        return True
    for parte in partes:
        if parte.startswith("dados") or parte in ("avaliacoes", "biblioteca", "__pycache__"):
            return True
        if parte.startswith(".") and partes != [".gitignore"]:
            return True
    if partes[-1].startswith(
        ("quantum_memory", "quantum_facts", "quantum_auditoria", "quantum_experiencias",
         "quantum_casos")
    ):
        return True
    if pasta:
        return partes[0] not in PASTAS_LIBERADAS
    return len(partes) > 1 and partes[0] not in PASTAS_LIBERADAS


class Espiao:
    """Troca `_abrir_bytes` e `_listar`: anota tudo e falha ANTES do proibido."""

    def __init__(self, raiz):
        self.raiz = os.path.abspath(raiz)
        self.raiz_real = os.path.realpath(raiz)
        self.abertos, self.listados, self.violacoes = [], [], []
        self._abrir = auditoria_codigo._abrir_bytes
        self._listar = auditoria_codigo._listar
        self._pilha = contextlib.ExitStack()

    def _relativos(self, caminho):
        return {
            os.path.relpath(os.path.abspath(caminho), self.raiz).replace("\\", "/"),
            os.path.relpath(os.path.realpath(caminho), self.raiz_real).replace("\\", "/"),
        }

    def _conferir(self, caminho, pasta, acao):
        for relativo in self._relativos(caminho):
            if proibido_para_o_teste(relativo, pasta):
                self.violacoes.append((acao, relativo))
                raise AssertionError(f"tentou {acao} {relativo}")
        return os.path.relpath(os.path.abspath(caminho), self.raiz).replace("\\", "/")

    def abrir(self, caminho, limite):
        self.abertos.append(self._conferir(caminho, False, "abrir"))
        return self._abrir(caminho, limite)

    def listar(self, pasta):
        self.listados.append(self._conferir(pasta, True, "listar"))
        return self._listar(pasta)

    def __enter__(self):
        self._pilha.enter_context(patch.object(auditoria_codigo, "_abrir_bytes", self.abrir))
        self._pilha.enter_context(patch.object(auditoria_codigo, "_listar", self.listar))
        return self

    def __exit__(self, *erro):
        self._pilha.close()
        return False


class BaseProjeto(unittest.TestCase):
    """Um projeto falso numa pasta temporária."""

    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.raiz = pasta.name

    def criar(self, arquivos):
        criar(self.raiz, arquivos)

    def auditar_com_espiao(self):
        with Espiao(self.raiz) as espiao:
            relatorio = auditar(self.raiz)
        self.assertEqual(espiao.violacoes, [])
        return relatorio, espiao

    @staticmethod
    def achados(relatorio, regra):
        return {
            (achado["arquivo"], achado["linha"], achado["descricao"])
            for achado in relatorio["achados"]
            if achado["regra"] == regra
        }


class TestRegistro(unittest.TestCase):
    def test_uma_ferramenta_de_leitura_sem_argumentos(self):
        self.assertEqual(set(REGISTRO_AUDITORIA_CODIGO), {"auditar_codigo"})
        ferramenta = REGISTRO_AUDITORIA_CODIGO[NOME_FERRAMENTA]
        self.assertEqual(ferramenta.nome, "auditar_codigo")
        self.assertEqual(ferramenta.risco, autorizacao.RISCO_LEITURA)
        self.assertIsNone(ferramenta.simular)
        self.assertEqual(dict(inspect.signature(ferramenta.executar).parameters), {})

    def test_o_registro_do_portao_continua_vazio(self):
        # A ferramenta fica no próprio módulo; o portão não importa ferramentas.
        self.assertEqual(len(autorizacao.REGISTRO_FERRAMENTAS), 0)

    def test_proposta_com_argumento_falha_sem_ler_nada(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        portao = autorizacao.PortaoAutorizacao(
            registro=REGISTRO_AUDITORIA_CODIGO,
            ler_terminal=Mock(side_effect=AssertionError("não pergunta")),
            escrever=Mock(),
            arquivo_auditoria=os.path.join(pasta.name, "auditoria.jsonl"),
        )
        proibido = Mock(side_effect=AssertionError("não pode ler"))
        with (
            patch.object(auditoria_codigo, "_abrir_bytes", proibido),
            patch.object(auditoria_codigo, "_listar", proibido),
        ):
            for argumentos in ({"pasta": "dados"}, {"raiz": "C:\\"}):
                with self.subTest(argumentos=argumentos):
                    resposta = portao.propor(NOME_FERRAMENTA, argumentos)
                    self.assertFalse(resposta["executada"])
                    self.assertEqual(resposta["decisao"], "erro_execucao")
        proibido.assert_not_called()

    def test_esta_no_catalogo_do_planejador(self):
        # I2d: auditar_codigo agora faz parte do catálogo do planejador
        self.assertIn(NOME_FERRAMENTA, planejador.CATALOGO)

    def test_comando_esta_uma_vez_na_lista_unica(self):
        nomes = [comando for comando, _ in comandos.COMANDOS]
        self.assertEqual(nomes.count("auditar codigo"), 1)

    def test_resultado_e_json_com_origem(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        criar(pasta.name, {"main.py": "x = 1\n", ".gitignore": GITIGNORE_BOM})
        with patch.object(auditoria_codigo, "PASTA_PROJETO", pasta.name):
            relatorio = json.loads(REGISTRO_AUDITORIA_CODIGO[NOME_FERRAMENTA].executar())
        self.assertEqual(relatorio["origem"], "auditoria_codigo")
        self.assertEqual(relatorio["lidos"], {"total": 2, "py": 1})


class TestNuncaLe(BaseProjeto):
    def setUp(self):
        super().setUp()
        self.criar({
            "main.py": "x = 1\n",
            ".gitignore": GITIGNORE_BOM,
            "requirements.txt": "httpx\n",
            "tests/test_x.py": "y = 2\n",
            "tests/fixtures/caso.txt": "texto\n",
            "docs/nota.md": "texto\n",
            "ferramentas/x.ps1": "Write-Host ok\n",
            ".git/index": indice_git(["main.py"]),
            # Armadilhas: nada disto pode ser aberto nem listado.
            "dados/quantum_facts.json": ARMADILHA,
            "dados/codigo.py": ARMADILHA,
            "dados_copia/quantum_memory.jsonl": ARMADILHA,
            "dados_copia/nota.py": ARMADILHA,
            "Dados_Backup/x.md": ARMADILHA,
            "quantum_memory.jsonl": ARMADILHA,
            "quantum_facts.json.bak": ARMADILHA,
            "quantum_auditoria.py": ARMADILHA,
            "quantum_casos.py": ARMADILHA,
            "dados_rede.py": "import subprocess\n" + ARMADILHA,
            "tests/quantum_facts.json": ARMADILHA,
            "tests/quantum_experiencias.txt": ARMADILHA,
            "tests/dados_falsos/caso.py": ARMADILHA,
            "tests/__pycache__/x.py": ARMADILHA,
            ".env": ARMADILHA,
            ".env.local": ARMADILHA,
            "tests/.env": ARMADILHA,
            ".git/config": ARMADILHA,
            ".venv/lib/x.py": ARMADILHA,
            "avaliacoes/x.py": ARMADILHA,
            "avaliacoes/y.md": ARMADILHA,
            "biblioteca/livro.md": ARMADILHA,
            "outra_pasta/codigo.py": ARMADILHA,
            "notas.txt": ARMADILHA,
            "docs/script.py": ARMADILHA,
            "ferramentas/sub/x.ps1": ARMADILHA,
        })

    def test_so_abre_a_lista_fechada(self):
        relatorio, espiao = self.auditar_com_espiao()
        self.assertEqual(
            sorted(espiao.abertos),
            sorted([
                ".git/index", ".gitignore", "docs/nota.md", "ferramentas/x.ps1",
                "main.py", "requirements.txt", "tests/fixtures/caso.txt", "tests/test_x.py",
            ]),
        )
        self.assertEqual(
            sorted(espiao.listados), [".", "docs", "ferramentas", "tests", "tests/fixtures"]
        )
        texto = json.dumps(relatorio, ensure_ascii=False)
        self.assertNotIn(SENTINELA, texto)
        self.assertNotIn(GROQ, texto)
        self.assertEqual(relatorio["contagem"]["R1"], 0)
        self.assertEqual(relatorio["contagem"]["R2"], 0)

    def test_o_que_ficou_de_fora_aparece_so_pelo_nome(self):
        relatorio, _ = self.auditar_com_espiao()
        # O que seria lido se o nome não fosse proibido, ou que está fora da lista,
        # aparece pelo nome (nunca o conteúdo) e deixa a regra INCOMPLETA.
        self.assertEqual(sorted(relatorio["nao_verificado"]), sorted([
            "dados_rede.py: nome de dado pessoal ou proibido, não foi lido",
            "ferramentas/sub/: subpasta fora da lista fechada, não foi lida",
            "outra_pasta/: pasta fora da lista fechada, não foi lida",
            "quantum_auditoria.py: nome de dado pessoal ou proibido, não foi lido",
            "quantum_casos.py: nome de dado pessoal ou proibido, não foi lido",
            "tests/dados_falsos/: nome de dado pessoal ou proibido, não foi lido",
            "tests/quantum_experiencias.txt: nome de dado pessoal ou proibido, não foi lido",
            "tests/quantum_facts.json: nome de dado pessoal ou proibido, não foi lido",
        ]))
        self.assertEqual(
            relatorio["incompleto"],
            {"R1": True, "R2": True, "R3": False, "R4": True, "R5": True},
        )
        tela = "\n".join(linhas_do_relatorio(relatorio))
        self.assertIn(
            'R1 execução dinâmica: nenhum achado — INCOMPLETO: veja "Não verificado"', tela
        )
        self.assertIn("Não verificado: dados_rede.py: nome de dado pessoal", tela)
        self.assertNotIn(SENTINELA, tela)

    def test_pastas_de_dados_aparecem_so_pelo_nome(self):
        relatorio, _ = self.auditar_com_espiao()
        # R3: só o NOME das pastas da raiz; o conteúdo nunca foi listado.
        self.assertEqual(
            self.achados(relatorio, "R3"),
            {
                ("dados_copia/", 0, "pasta com nome de dados fora do .gitignore"),
                ("Dados_Backup/", 0, "pasta com nome de dados fora do .gitignore"),
            },
        )

    def test_atalhos_sao_pulados(self):
        alvo = os.path.join(self.raiz, "dados", "codigo.py")
        dados = os.path.join(self.raiz, "dados")
        tentativas = {
            "tests/atalho.py": lambda caminho: os.symlink(alvo, caminho),
            "tests/link_dados": lambda caminho: os.symlink(dados, caminho, target_is_directory=True),
            "tests/duro.py": lambda caminho: os.link(alvo, caminho),
            "tests/juncao": lambda caminho: criar_juncao(dados, caminho),
        }
        criados = []
        for relativo, criar_atalho in tentativas.items():
            try:
                criar_atalho(os.path.join(self.raiz, *relativo.split("/")))
                criados.append(relativo)
            except (OSError, NotImplementedError, ImportError):
                pass  # o Windows pode não deixar criar este tipo de atalho
        if not criados:
            self.skipTest("o sistema não deixou criar nenhum atalho")
        relatorio, espiao = self.auditar_com_espiao()
        self.assertNotIn("tests/duro.py", espiao.abertos)
        self.assertNotIn("tests/atalho.py", espiao.abertos)
        self.assertNotIn(SENTINELA, json.dumps(relatorio, ensure_ascii=False))
        self.assertEqual(relatorio["contagem"]["R1"], 0)
        self.assertGreaterEqual(relatorio["pulados"]["atalho"], len(criados))
        for relativo in criados:
            with self.subTest(atalho=relativo):
                self.assertIn(
                    f"{relativo}: atalho (link, junção ou hard link), não foi lido",
                    relatorio["nao_verificado"],
                )

    def test_arquivo_grande_demais_aparece_pelo_nome(self):
        self.criar({"tests/grande.py": "import subprocess\n" + "x = 1\n" * 200_000})
        relatorio, espiao = self.auditar_com_espiao()
        self.assertNotIn("tests/grande.py", espiao.abertos)
        self.assertEqual(relatorio["pulados"]["grande"], 1)
        self.assertIn(
            "tests/grande.py: grande demais (mais de 1 MB), não foi lido",
            relatorio["nao_verificado"],
        )
        self.assertTrue(relatorio["incompleto"]["R1"])

    def test_caminho_proibido_cobre_cada_armadilha(self):
        for relativo in (
            "dados", "dados/x.py", "DADOS/x.py", "dádos_x/y", "tests/dados_x/y.py",
            "quantum_facts.json", "quantum_casos.jsonl", "quantum_casos_rotas.jsonl",
            "tests/Quantum_Memory.jsonl",
            "x/quantum_auditoria.py",
            ".env", "tests/.env.local", ".git", ".git/config", ".venv", "avaliacoes",
            "tests/__pycache__", "biblioteca", "../fora.py", "tests/../../fora.py",
        ):
            with self.subTest(relativo=relativo):
                self.assertTrue(auditoria_codigo._caminho_proibido(relativo))
        for relativo in ("main.py", ".gitignore", "tests/test_t24b_pasta_dados.py",
                         "tests/sentinela_dados.py", "docs/arquivo/x.md"):
            with self.subTest(relativo=relativo):
                self.assertFalse(auditoria_codigo._caminho_proibido(relativo))


CODIGO_R1 = "\n".join([
    "import os",                                   # 1
    "import subprocess",                           # 2
    "import os as sistema",                        # 3
    "from os import system",                       # 4
    "x = eval('1')",                               # 5
    "exec('y = 2')",                               # 6
    "f = __import__",                              # 7
    "os.system('dir')",                            # 8
    "sistema.popen('dir')",                        # 9
    "getattr(os, 'startfile')('a.exe')",           # 10
    "import builtins",                             # 11
    "builtins.compile('1', 'x', 'eval')",          # 12
    "__builtins__['exec']",                        # 13
    "os.execv('a', [])",                           # 14
    "import asyncio",                              # 15
    "asyncio.create_subprocess_shell('dir')",      # 16
    "from asyncio import subprocess as sp",        # 17
    "import pickle as p",                          # 18
    "from os import *",                            # 19
    "",
])
ESPERADO_R1 = [
    (2, "importa subprocess"),
    (4, "importa os.system"),
    (5, "usa eval"),
    (6, "usa exec"),
    (7, "usa __import__"),
    (8, "usa os.system"),
    (9, "usa os.popen"),
    (10, "usa getattr(os, 'startfile')"),
    (12, "usa builtins.compile"),
    (13, "usa builtins['exec']"),
    (14, "usa os.execv"),
    (16, "usa asyncio.create_subprocess_shell"),
    (17, "importa asyncio.subprocess"),
    (18, "importa pickle"),
    (19, "importa tudo de os"),
]
CODIGO_LIMPO = "\n".join([
    "import re, platform, ast",
    "PADRAO = re.compile(r'x')",
    "s = platform.system()",
    "arvore = ast.parse('1+1', mode='eval')",
    "texto = \"eval(x) e os.system('dir') e import subprocess\"",
    "# exec(x) num comentário",
    "obj.eval()",
    "modelo.compile()",
    "class A:",
    "    def exec(self):",
    "        return 1",
    "eval_count = 3",
    "executar = 1",
    "sistema_os = 'os.system'",
    "import sys",
    "modulo = sys.modules.get('ai_engine')",
    "modulo.algo()",
    "vars(objeto)['system']",
    "self.__dict__['system']",
    "getattr(objeto, 'system')",
    "import os.path as caminho",
    "caminho.join('a', 'b')",
    "",
])
# Formas a mais que a revisão independente apontou (todas rodam programa ou código).
OUTRAS_FORMAS_R1 = {
    "from asyncio.subprocess import create_subprocess_shell\n":
        [(1, "importa asyncio.subprocess")],
    "import asyncio.subprocess as asp\nasp.create_subprocess_shell('x')\n":
        [(1, "importa asyncio.subprocess"), (2, "usa asyncio.subprocess.create_subprocess_shell")],
    "import _winapi\n_winapi.CreateProcess(None, 'x', None, None, 0, 0, None, None, None)\n":
        [(2, "usa _winapi.CreateProcess")],
    "from _winapi import CreateProcess\n": [(1, "importa _winapi.CreateProcess")],
    "import sys\nsys.modules['os'].system('dir')\n": [(2, "usa os.system")],
    "import sys\nsys.modules.get('os').system('dir')\n": [(2, "usa os.system")],
    "import os\nvars(os)['system']('dir')\n": [(2, "usa os['system']")],
    "import os\nos.__dict__['system']('dir')\n": [(2, "usa os['system']")],
    "import os\nx = os\ny = x\ny.system('dir')\n": [(4, "usa os.system")],
    "import sys\nm = sys.modules['subprocess']\nm.run('x')\n":
        [(2, "usa sys.modules['subprocess']"), (3, "usa subprocess.run")],
    "import sys\ngetattr(sys.modules['os'], 'popen')('x')\n": [(2, "usa getattr(os, 'popen')")],
    "import os\nos.fork()\n": [(2, "usa os.fork")],
}
# Texto com escape ou juntado: a árvore vê "system" e "eval"; o filtro rápido não
# pode deixar estes arquivos passarem sem a árvore.
TEXTO_ESCONDIDO_R1 = {
    'import os\ngetattr(os, "\\x73ystem")("dir")\n': [(2, "usa getattr(os, 'system')")],
    'import os\ngetattr(os, "sys" "tem")("dir")\n': [(2, "usa getattr(os, 'system')")],
    '__builtins__["\\x65val"]("1")\n': [(1, "usa builtins['eval']")],
    'import builtins\ngetattr(builtins, "\\u0065val")("1")\n': [(2, "usa getattr(builtins, 'eval')")],
}


class TestR1(BaseProjeto):
    def test_acha_cada_forma_na_linha_certa(self):
        self.assertEqual(_achados_r1(CODIGO_R1), ESPERADO_R1)

    def test_texto_comentario_e_nomes_parecidos_nao_contam(self):
        self.assertEqual(_achados_r1(CODIGO_LIMPO), [])

    def test_outras_formas_de_rodar_programa(self):
        for codigo, esperado in OUTRAS_FORMAS_R1.items():
            with self.subTest(codigo=codigo):
                self.assertEqual(_achados_r1(codigo), esperado)

    def test_texto_com_escape_ou_juntado_nao_escapa_do_filtro(self):
        for codigo, esperado in TEXTO_ESCONDIDO_R1.items():
            with self.subTest(codigo=codigo):
                self.assertEqual(_achados_r1(codigo), esperado)

    def test_arquivo_pyw_tambem_e_python(self):
        self.criar({".gitignore": GITIGNORE_BOM, "janela_extra.pyw": "x = 1\neval('2')\n"})
        relatorio, _ = self.auditar_com_espiao()
        self.assertEqual(self.achados(relatorio, "R1"), {("janela_extra.pyw", 2, "usa eval")})

    def test_cada_modulo_proibido(self):
        for modulo in ("subprocess", "_posixsubprocess", "pty", "runpy", "importlib", "code",
                       "codeop", "ctypes", "_ctypes", "multiprocessing", "pickle", "marshal", "shelve",
                       "webbrowser", "timeit", "cProfile", "profile", "pdb", "trace", "doctest"):
            with self.subTest(modulo=modulo):
                self.assertEqual(_achados_r1(f"import {modulo}\n"), [(1, f"importa {modulo}")])
                self.assertEqual(
                    _achados_r1(f"from {modulo} import algo\n"), [(1, f"importa {modulo}")]
                )

    def test_letra_larga_vira_eval_como_no_python(self):
        # O Python normaliza nomes (NFKC): este "ｅｖａｌ" é o eval de verdade.
        self.assertEqual(_achados_r1("x = \uff45\uff56\uff41\uff4c('1')\n"), [(1, "usa eval")])

    def test_arquivo_que_nao_analisa_fica_nao_verificado(self):
        self.criar({
            ".gitignore": GITIGNORE_BOM,
            "quebrado.py": "eval(\n",
            "latin1.py": "x = 'ação'\neval('1')\n".encode("latin-1"),
            "sem_gatilho_quebrado.py": "def (\n",
        })
        relatorio, _ = self.auditar_com_espiao()
        nao_verificado = " | ".join(relatorio["nao_verificado"])
        self.assertIn("quebrado.py: não consegui montar a árvore do código", nao_verificado)
        self.assertIn("latin1.py: não é UTF-8", nao_verificado)
        # Sem nenhum nome vigiado, não há o que achar: não precisa montar a árvore.
        self.assertNotIn("sem_gatilho_quebrado.py", nao_verificado)

    def test_achados_saem_com_arquivo_e_linha(self):
        self.criar({".gitignore": GITIGNORE_BOM, "tests/caso.py": CODIGO_R1})
        relatorio, _ = self.auditar_com_espiao()
        self.assertEqual(
            sorted((linha, descricao) for _, linha, descricao in self.achados(relatorio, "R1")),
            ESPERADO_R1,
        )
        self.assertEqual({a for a, _, _ in self.achados(relatorio, "R1")}, {"tests/caso.py"})


class TestCtypesPorOutroModulo(unittest.TestCase):
    """`ctypes` das exceções fechadas não pode ser alcançado de fora sem achado."""

    def test_cada_caminho_e_acusado(self):
        for codigo, esperado in {
            "import barra_janela\nbarra_janela.ctypes.WinDLL('user32')\n": "usa ctypes por outro nome",
            "import entrada_tela\nentrada_tela.ctypes.WinDLL('user32')\n": "usa ctypes por outro nome",
            "import barra_janela as b\nb.wintypes.ctypes.WinDLL('user32')\n": "usa ctypes por outro nome",
            "from barra_janela import ctypes as c\nc.WinDLL('user32')\n": "importa ctypes por outro nome",
            "from . import ctypes\n": "importa ctypes por outro nome",
            "import barra_janela\ngetattr(barra_janela, 'ctypes')\n": "usa ctypes por outro nome",
            "import barra_janela\nx = barra_janela.__dict__['ct' 'ypes']\n": "usa ctypes por outro nome",
            "import barra_janela\nx = vars(barra_janela)['ctypes']\n": "usa ctypes por outro nome",
            "from barra_janela import *\nctypes.WinDLL('user32')\n": "importa tudo de barra_janela",
            "import botoes_tela\nbotoes_tela._bibliotecas()[0]\n": "usa _bibliotecas por outro nome",
            "from guardiao.dacl import _bibliotecas as b\nb()\n": "importa _bibliotecas por outro nome",
            "import entrada_tela\ngetattr(entrada_tela, '_bibliotecas')()\n": "usa _bibliotecas por outro nome",
            "from barra_janela import pintar\npintar.__globals__['ctypes']\n": "usa ctypes por outro nome",
            "from barra_janela import pintar\npintar.__globals__['\\x63types']\n": "usa ctypes por outro nome",
            "import barra_janela\nbarra_janela.__dict__.get('ctypes')\n": "usa ctypes por outro nome",
            "import barra_janela\nd = vars(barra_janela)\nd['ctypes']\n": "usa ctypes por outro nome",
            "import barra_janela\nbarra_janela.__getattribute__('ctypes')\n": "usa ctypes por outro nome",
            "import barra_janela\ng = getattr\ng(barra_janela, 'ctypes')\n": "usa ctypes por outro nome",
            "import barra_janela\nmatch barra_janela:\n    case object(ctypes=c): pass\n": "usa ctypes por outro nome",
            "import botoes_tela\nvars(botoes_tela).get('_bibliotecas')\n": "usa _bibliotecas por outro nome",
            "import barra_janela\nbarra_janela.wintypes.DWORD.from_address(1)\n": "usa wintypes por outro nome",
            "from barra_janela import wintypes\n": "importa wintypes por outro nome",
            "import _ctypes\n": "importa _ctypes",
            "from barra_janela import \\\n*\nglobals()['c' + 'types']\n": "importa tudo de barra_janela",
        }.items():
            with self.subTest(codigo=codigo):
                self.assertIn(esperado, [descricao for _, descricao in _achados_r1(codigo)])

    def test_usos_legitimos_nao_contam(self):
        for codigo in ("mock.patch.object(modulo, '_bibliotecas')\n", "nomes = {'ctypes', 'wintypes'}\n"):
            with self.subTest(codigo=codigo):
                self.assertEqual(_achados_r1(codigo), [])
        self.assertEqual(_achados_r1("from ctypes import wintypes\n"), [(1, "importa ctypes")])

    def test_a_excecao_de_um_arquivo_nao_cobre_o_outro_nome(self):
        texto = (Path(RAIZ_REAL) / "barra_janela.py").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as raiz:
            criar(raiz, {".gitignore": GITIGNORE_BOM, "barra_janela.py": texto,
                         "outro.py": "import barra_janela\nbarra_janela.ctypes.WinDLL('user32')\n"})
            relatorio = auditar(raiz)
        self.assertEqual([(a["arquivo"], a["linha"]) for a in relatorio["achados"] if a["regra"] == "R1"],
                         [("outro.py", 2)])


class TestConexaoPorOutroModulo(unittest.TestCase):
    """`multiprocessing.connection` das exceções fechadas também não se empresta (`recv` desserializa pickle)."""

    def test_cada_caminho_e_acusado(self):
        usa, importa = "usa connection por outro nome", "importa connection por outro nome"
        for codigo, esperado in {
            "import porta_guardiao\nporta_guardiao.connection.Client(1).recv()\n": usa,
            "from guardiao import servidor as s\ns.connection.Listener('x')\n": usa,
            "from porta_guardiao import connection as c\nc.Client(1)\n": importa,
            "from . import connection\n": importa,
            "from porta_guardiao import *\nconnection.Client(1)\n": "importa tudo de porta_guardiao",
            "import porta_guardiao\ngetattr(porta_guardiao, 'connection')\n": usa,
            "import porta_guardiao\nporta_guardiao.__dict__['connec' 'tion']\n": usa,
            "import porta_guardiao\nvars(porta_guardiao).get('connection')\n": usa,
            "import porta_guardiao\nmatch porta_guardiao:\n    case object(connection=c): pass\n": usa,
            "import porta_guardiao\nmatch vars(porta_guardiao):\n    case {'connection': c}: pass\n": usa,
            "import porta_guardiao\nobject.__getattribute__(porta_guardiao, 'connection')\n": usa,
            "import porta_guardiao\nporta_guardiao.__getattribute__('connec' 'tion')\n": usa,
            "import operator, porta_guardiao\noperator.attrgetter('connec' 'tion')(porta_guardiao)\n": usa,
            "import inspect, porta_guardiao\ninspect.getattr_static(porta_guardiao, 'connec' 'tion')\n": usa,
            "import builtins, porta_guardiao\nbuiltins.getattr(porta_guardiao, 'connection')\n": usa,
            "import porta_guardiao\nvars(porta_guardiao).pop('connection')\n": usa,
            "import porta_guardiao\nvars(porta_guardiao).__getitem__('connection')\n": usa,
            "from porta_guardiao import abrir\nabrir.__globals__['connection']\n": usa,
        }.items():
            with self.subTest(codigo=codigo):
                self.assertIn(esperado, [descricao for _, descricao in _achados_r1(codigo)])

    def test_usos_legitimos_nao_contam(self):
        for codigo in ("cabecalhos.get('connection')\n", "d['connection'] = 'close'\n", "connection = abrir()\n"):
            with self.subTest(codigo=codigo):
                self.assertEqual(_achados_r1(codigo), [])
        self.assertEqual(_achados_r1("from multiprocessing import connection\n"), [(1, "importa multiprocessing")])


class TestModuloPorOutroModulo(BaseProjeto):
    """O `os` (e `sys`, `builtins`...) que outro módulo importou continua sendo o `os`."""

    def test_cada_caminho_e_acusado(self):
        for codigo, esperado in {
            "import main\nmain.os.system('x')\n": "usa os.system",
            "import main\nmain.voz.os.popen('x')\n": "usa os.popen",
            "from main import os as o\no.system('x')\n": "usa os.system",
            "import main\nm = main.os\nm.system('x')\n": "usa os.system",
            "import main\ngetattr(main.os, 'system')\n": "usa getattr(os, 'system')",
            "import main\ngetattr(main, 'os').system('x')\n": "usa os.system",
            "import main\nvars(main)['os'].system('x')\n": "usa os.system",
            "import main\nmain.__dict__.get('o' 's').system('x')\n": "usa os.system",
            "import main\nmain.sys.modules['subprocess']\n": "usa sys.modules['subprocess']",
            "from main import sys as s\ns.modules['subprocess']\n": "usa sys.modules['subprocess']",
            "import main\nmain.builtins.eval('1')\n": "usa builtins.eval",
            "import main\nmain.__builtins__['eval']\n": "usa builtins['eval']",
            "from os import sys as s\ns.modules['subprocess']\n": "usa sys.modules['subprocess']",
            "from asyncio import sys as s\ns.modules['subprocess']\n": "usa sys.modules['subprocess']",
            "import main\nmain.nt.system('x')\n": "usa nt.system",
            "import main\nmain.posix.system('x')\n": "usa posix.system",
            "import main\nmain.asyncio.create_subprocess_shell('x')\n": "usa asyncio.create_subprocess_shell",
            "import main\nmain._winapi.CreateProcess()\n": "usa _winapi.CreateProcess",
            "import main\nmain.__getattribute__('os').system('x')\n": "usa os.system",
            "import main, operator\noperator.attrgetter('os')(main).system('x')\n": "usa os.system",
            "import main, inspect\ninspect.getattr_static(main, 'os').system('x')\n": "usa os.system",
            "import main\nvars(main).pop('os').system('x')\n": "usa os.system",
            "import main\nvars(main).setdefault('os').system('x')\n": "usa os.system",
            "import main\nvars(main).__getitem__('os').system('x')\n": "usa os.system",
            "import main\nmain.sys.startfile('x')\n": "usa startfile por outro nome",
        }.items():
            with self.subTest(codigo=codigo):
                self.assertIn(esperado, [descricao for _, descricao in _achados_r1(codigo)])

    def test_usos_legitimos_nao_contam(self):
        for codigo in ("import main\nmain.os.path.join('a', 'b')\n", "plataforma.system()\n",
                       "from main import os\nos.getcwd()\n"):
            with self.subTest(codigo=codigo):
                self.assertEqual(_achados_r1(codigo), [])

    def test_nenhuma_gravacao_deixa_de_contar(self):
        linhas = ("shutil.nt.unlink('a')", "x.posix.mkdir('a')", "x.sys.write_text('a')", "m = x.sys\nm.write_text('a')",
                  "x.asyncio.open('w')", "import nt\nnt.remove('a')", "from main import os as o\no.remove('a')",
                  "getattr(main, 'os').remove('a')", "vars(main)['os'].remove('a')")
        self.criar({".gitignore": GITIGNORE_BOM,
                    **{f"extra{n}.py": linha + "\n" for n, linha in enumerate(linhas)}})
        relatorio, _ = self.auditar_com_espiao()
        self.assertEqual({a for a, _, _ in self.achados(relatorio, "R4")}, {f"extra{n}.py" for n in range(len(linhas))})

    def test_sys_modules_emprestado_nao_esconde_gravacao(self):
        for codigo, linha in (("import main\nmain.sys.modules['agenda'].write_text('a')\n", 2),
                              ("def f():\n    p = main.sys.modules['x']\n"
                               "def g():\n    p = Path('a')\n    p.write_text('b')\n", 5)):
            with self.subTest(codigo=codigo):
                self.assertIn(linha, [n for n, _ in auditoria_codigo._achados_r4(codigo)])

    def test_apelido_novo_nao_apaga_o_antigo(self):
        for codigo, r1, r4 in (
                ("import os\ndef f():\n    from main import sys as os\nos.system('x')\n", 4, None),
                ("import os\ndef f():\n    from main import sys as os\nos.remove('x')\n", None, 4),
                ("import os as o\no = main.sys\no.system('x')\n", 3, None),
                ("import os as o\no = main.sys\no.remove('x')\n", None, 3),
                ("import shutil as s\nfrom main import sys as s\ns.rmtree('x')\n", None, 3)):
            with self.subTest(codigo=codigo):
                if r1:
                    self.assertIn((r1, "usa os.system"), _achados_r1(codigo))
                if r4:
                    self.assertIn(r4, [n for n, _ in auditoria_codigo._achados_r4(codigo)])

    def test_arvore_funda_demais_nao_derruba_a_auditoria(self):
        self.criar({".gitignore": GITIGNORE_BOM, "fundo.py": "eval\nx" + ".modules['a']" * 3000 + "\n"})
        relatorio, _ = self.auditar_com_espiao()
        self.assertTrue(relatorio["incompleto"]["R1"])

    def test_a_gravacao_por_outro_modulo_tambem_conta(self):
        self.criar({".gitignore": GITIGNORE_BOM, "extra.py": "import main\nmain.os.remove('a')\n"})
        relatorio, _ = self.auditar_com_espiao()
        self.assertEqual([(a, linha) for a, linha, _ in self.achados(relatorio, "R4")], [("extra.py", 2)])


class TestCodificacaoDeclarada(BaseProjeto):
    """O Python obedece a declaração de codificação; a auditoria lê UTF-8. Só UTF-8 passa."""

    # Em raw_unicode_escape e utf-7, o que parece comentário vira uma linha nova de código.
    ESCONDIDOS = {
        "escape.py": "# -*- coding: raw_unicode_escape -*-\n# nada \\u000aeval('1')\n",
        "sete.py": "#!/usr/bin/env python\n# coding=utf-7\n# nada +AAo-eval('1')\n",
        "maiusculas.pyw": "# vim: set fileencoding=UTF-7 :\n",
        "desconhecida.py": "# coding: nao_existe\n",
        "so_cr.py": "\r# coding: utf-7\r",
    }

    def test_codificacao_diferente_de_utf8_e_recusada(self):
        self.criar({".gitignore": GITIGNORE_BOM, **{n: t.encode("ascii") for n, t in self.ESCONDIDOS.items()}})
        relatorio, _ = self.auditar_com_espiao()
        self.assertEqual({a for a, _, d in self.achados(relatorio, "R1") if "codificação" in d},
                         set(self.ESCONDIDOS))
        self.assertTrue(relatorio["incompleto"]["R1"])
        self.assertTrue(relatorio["incompleto"]["R4"])

    def test_utf8_declarado_continua_valendo(self):
        self.criar({
            ".gitignore": GITIGNORE_BOM,
            "a.py": "# -*- coding: utf-8 -*-\nx = 1\n",
            "b.py": "#!/usr/bin/env python\n# coding=UTF8\n",
            "c.py": "# coding: utf_8\n",
            "d.py": "# coding: utf-8-unix\n",
            "e.py": "#\n#\n# coding: utf-7\n",        # 3ª linha: o Python ignora
        })
        relatorio, _ = self.auditar_com_espiao()
        self.assertEqual(self.achados(relatorio, "R1"), set())
        self.assertFalse(relatorio["incompleto"]["R1"])

    def test_as_excecoes_fechadas_tambem_recusam(self):
        for confere, arquivo in ((auditoria_codigo._so_pinta_barra, "barra_janela.py"),
                                 (auditoria_codigo._so_abre_o_estudar, "abrir_estudar.py")):
            texto = (Path(RAIZ_REAL) / arquivo).read_text(encoding="utf-8")
            with self.subTest(arquivo):
                self.assertTrue(confere(texto))
                self.assertFalse(confere("# coding: raw_unicode_escape\n" + texto))


class TestR2(BaseProjeto):
    def setUp(self):
        super().setUp()
        self.criar({
            ".gitignore": GITIGNORE_BOM,
            "tests/segredos.py": "\n".join([
                "# segredos de mentira, montados no teste",   # 1
                f"GROQ = '{GROQ}'",                            # 2
                f'OLLAMA_API_KEY = "{VALOR}"',                 # 3
                "x = 1",                                       # 4
                f'texto = "{PRIVADA}"',                        # 5
                f"TOKEN = '{GITHUB}'",                         # 6
                f"aws = '{AWS}'",                              # 7
                f"exemplo = '{GROQ_EXEMPLO}'",                 # 8
                f'API_KEY: str = "{VALOR}"',                   # 9
                "",
            ]),
            "tests/sem_segredo.py": "\n".join([
                f'NOME = "{_BASE}"',
                'SENHA = "curta1"',
                'CHAVE_ARQUIVO = "dados/quantum_facts.json"',
                'TOKEN_URL = "https://servico.com/v1/token1234567"',
                'API_KEY_NOME = "OLLAMA_API_KEY_SEM_NUMERO"',
                'risco = "desk-top-0123456789abcdefghij"',
                'GROQ_API_KEY = "gsk-chave-falsa-para-teste-123"',
                "",
            ]),
            "docs/guia.md": f'# Guia\n$env:OLLAMA_API_KEY = "{VALOR}"\n',
            "ferramentas/x.ps1": f'$env:TAVILY_API_KEY = "{TAVILY}"\n',
            "requirements.txt": f"# {GITHUB}\nhttpx\n",
            "notas.txt": f"GROQ = '{GROQ}'\n",  # fora da lista fechada: não é lido
            ".git/index": indice_git([]),
        })

    def test_acha_cada_chave_na_linha_certa(self):
        relatorio, _ = self.auditar_com_espiao()
        self.assertEqual(self.achados(relatorio, "R2"), {
            ("tests/segredos.py", 2, "possível chave (Groq)"),
            ("tests/segredos.py", 3, "valor fixo numa variável de segredo (OLLAMA_API_KEY)"),
            ("tests/segredos.py", 5, "possível chave (chave privada)"),
            ("tests/segredos.py", 6, "possível chave (GitHub)"),
            ("tests/segredos.py", 7, "possível chave (AWS)"),
            ("tests/segredos.py", 9, "valor fixo numa variável de segredo (API_KEY)"),
            ("docs/guia.md", 2, "valor fixo numa variável de segredo ($env:OLLAMA_API_KEY)"),
            ("ferramentas/x.ps1", 1, "possível chave (Tavily)"),
            ("requirements.txt", 1, "possível chave (GitHub)"),
        })
        # A linha 8 (gsk_example…) e a chave falsa de sem_segredo.py são exemplos.
        self.assertEqual(relatorio["exemplos_ignorados"], 2)

    def test_o_valor_nunca_aparece_no_resultado_nem_na_tela(self):
        relatorio, _ = self.auditar_com_espiao()
        texto = json.dumps(relatorio, ensure_ascii=False) + "\n".join(
            linhas_do_relatorio(relatorio)
        )
        for segredo in SEGREDOS:
            with self.subTest(segredo=segredo[:6]):
                self.assertNotIn(segredo, texto)
                self.assertNotIn(segredo[:20], texto)

    def test_formatos_de_variavel(self):
        for linha, nome in (
            (f'OLLAMA_API_KEY = "{VALOR}"', "OLLAMA_API_KEY"),
            (f'"token": "{VALOR}"', "token"),
            (f'api_key="{VALOR}"', "api_key"),
            (f'$Env:GROQ_API_KEY="{VALOR}"', "$Env:GROQ_API_KEY"),
            (f'$chave = "{VALOR}"', "$chave"),
            (f'os.environ["GROQ_API_KEY"] = "{VALOR}"', "GROQ_API_KEY"),
            (f'senha: "{VALOR}"', "senha"),
            (f'SECRET := "{VALOR}"', "SECRET"),
            # Formas do Windows e do Python que a revisão independente apontou.
            (f'setx OLLAMA_API_KEY "{VALOR}"', "OLLAMA_API_KEY"),
            (f"setx OLLAMA_API_KEY {VALOR}", "OLLAMA_API_KEY"),
            (f'[Environment]::SetEnvironmentVariable("OLLAMA_API_KEY","{VALOR}","User")',
             "OLLAMA_API_KEY"),
            (f'os.getenv("OLLAMA_API_KEY", "{VALOR}")', "OLLAMA_API_KEY"),
            (f'os.environ.setdefault("GROQ_API_KEY", "{VALOR}")', "GROQ_API_KEY"),
            (f'OLLAMA_API_KEY = r"{VALOR}"', "OLLAMA_API_KEY"),
            (f'OLLAMA_API_KEY = """{VALOR}"""', "OLLAMA_API_KEY"),
        ):
            with self.subTest(linha=linha[:30]):
                self.assertEqual(
                    _achados_r2(linha + "\n"),
                    ([(1, f"valor fixo numa variável de segredo ({nome})")], 0),
                )

    def test_sem_aspas_so_fora_do_python(self):
        linha = f"OLLAMA_API_KEY={VALOR}\n"
        esperado = ([(1, "valor fixo numa variável de segredo (OLLAMA_API_KEY)")], 0)
        self.assertEqual(_achados_r2(linha, python=False), esperado)
        self.assertEqual(_achados_r2(linha, python=True), ([], 0))
        self.criar({"docs/env.md": f"# Exemplo\n\n{linha}"})
        relatorio, _ = self.auditar_com_espiao()
        self.assertIn(
            ("docs/env.md", 3, "valor fixo numa variável de segredo (OLLAMA_API_KEY)"),
            self.achados(relatorio, "R2"),
        )

    def test_muitas_chaves_num_arquivo_nao_trava(self):
        texto = "".join(
            f"x{i} = 'tvly-CHAVE-FALSA-DE-TESTE-{i:06d}'\n" for i in range(30_000)
        )
        inicio = time.perf_counter()
        self.assertEqual(_achados_r2(texto), ([], 30_000))
        self.assertLess(time.perf_counter() - inicio, 10)

    def test_texto_enorme_nao_trava(self):
        texto = ("api_key=" * 60_000) + ("a" * 300_000) + (" key : " * 40_000)
        inicio = time.perf_counter()
        self.assertEqual(_achados_r2(texto), ([], 0))
        self.assertLess(time.perf_counter() - inicio, 10)


class TestIndiceGit(BaseProjeto):
    CAMINHOS = [
        "README.md", "dados/quantum_facts.json", "docs/a.md", "tests/.env",
        "quantum_memory.jsonl", "quantum_casos.jsonl", ".env.example", "pasta/\u00e7edilha.py",
        "x" * 300 + ".py", "y" * 5000 + ".md",
    ]

    def test_le_as_versoes_2_e_4(self):
        for versao in (2, 4):
            with self.subTest(versao=versao):
                self.assertEqual(
                    _caminhos_do_indice(indice_git(self.CAMINHOS, versao)),
                    sorted(self.CAMINHOS, key=lambda c: c.encode("utf-8")),
                )

    def test_le_a_versao_3_com_flags_estendidas(self):
        self.assertEqual(
            _caminhos_do_indice(indice_git(self.CAMINHOS, 3, estendido=True)),
            sorted(self.CAMINHOS, key=lambda c: c.encode("utf-8")),
        )
        with self.assertRaises(_IndiceIlegivel):  # flags estendidas não existem na versão 2
            _caminhos_do_indice(indice_git(["a.py"], 2, estendido=True))

    def test_arquivo_dados_rastreado_tambem_vira_achado(self):
        self.criar({".gitignore": GITIGNORE_BOM,
                    ".git/index": indice_git(["dados_backup.zip", "main.py"])})
        relatorio, _ = self.auditar_com_espiao()
        self.assertEqual(self.achados(relatorio, "R3"), {
            ("dados_backup.zip", 0, "rastreado pelo Git e parece dado pessoal"),
        })

    def test_git_como_juncao_nao_e_lido(self):
        fora = tempfile.TemporaryDirectory()
        self.addCleanup(fora.cleanup)
        criar(fora.name, {"index": indice_git(["quantum_facts.json"])})
        self.criar({".gitignore": GITIGNORE_BOM})
        try:
            criar_juncao(fora.name, os.path.join(self.raiz, ".git"))
        except (OSError, ImportError):
            self.skipTest("o sistema não deixou criar a junção")
        relatorio, espiao = self.auditar_com_espiao()
        self.assertNotIn(".git/index", espiao.abertos)
        self.assertEqual(relatorio["nao_verificado"], [
            "o .git não é uma pasta comum (worktree ou atalho): não dá para saber o que "
            "está rastreado (R3)",
        ])
        self.assertTrue(relatorio["incompleto"]["R3"])

    def test_indice_que_e_hard_link_nao_e_aberto(self):
        self.criar({".gitignore": GITIGNORE_BOM, "dados/quantum_facts.json": ARMADILHA})
        os.makedirs(os.path.join(self.raiz, ".git"))
        try:
            os.link(os.path.join(self.raiz, "dados", "quantum_facts.json"),
                    os.path.join(self.raiz, ".git", "index"))
        except OSError:
            self.skipTest("o sistema não deixou criar o hard link")
        relatorio, espiao = self.auditar_com_espiao()
        self.assertNotIn(".git/index", espiao.abertos)
        self.assertIn("o .git/index não é um arquivo comum", relatorio["nao_verificado"][0])
        self.assertNotIn(SENTINELA, json.dumps(relatorio, ensure_ascii=False))

    def test_dado_pessoal_rastreado_vira_achado(self):
        for versao in (2, 4):
            with self.subTest(versao=versao):
                self.criar({".gitignore": GITIGNORE_BOM,
                            ".git/index": indice_git(self.CAMINHOS, versao)})
                relatorio, _ = self.auditar_com_espiao()
                self.assertEqual(self.achados(relatorio, "R3"), {
                    ("dados/quantum_facts.json", 0, "rastreado pelo Git e parece dado pessoal"),
                    ("quantum_memory.jsonl", 0, "rastreado pelo Git e parece dado pessoal"),
                    ("quantum_casos.jsonl", 0, "rastreado pelo Git e parece dado pessoal"),
                    ("tests/.env", 0, "rastreado pelo Git e parece dado pessoal"),
                })
                self.assertEqual(relatorio["nao_verificado"], [])

    def test_indice_estranho_fica_nao_verificado(self):
        bom = indice_git(["a.py", "b.py"])
        casos = {
            "assinatura": b"XXXX" + bom[4:],
            "versão desconhecida": bom[:4] + struct.pack(">I", 5) + bom[8:],
            "cortado": bom[:40],
            "entradas a mais": bom[:8] + struct.pack(">I", 3) + bom[12:],
            "fora de ordem": indice_git(["b.py", "a.py"], ordenar=False),
            "dividido": bom[:-20] + b"link" + struct.pack(">I", 0) + bytes(20),
            "esparso": bom[:-20] + b"sdir" + struct.pack(">I", 0) + bytes(20),
            "tamanho errado": bom[:72] + struct.pack(">H", 9) + bom[74:],
        }
        for nome, dados in casos.items():
            with self.subTest(caso=nome):
                with self.assertRaises(_IndiceIlegivel):
                    _caminhos_do_indice(dados)

    def test_sem_git_ou_git_estranho_fica_nao_verificado(self):
        self.criar({".gitignore": GITIGNORE_BOM})
        relatorio, _ = self.auditar_com_espiao()
        self.assertEqual(
            relatorio["nao_verificado"],
            ["não há pasta .git: não dá para saber o que está rastreado (R3)"],
        )
        self.criar({".git": "gitdir: ../outro\n"})  # worktree: .git é um arquivo
        relatorio, _ = self.auditar_com_espiao()
        self.assertIn("o .git não é uma pasta comum", relatorio["nao_verificado"][0])

    def test_indice_estranho_pela_auditoria_nao_vira_tudo_certo(self):
        self.criar({".gitignore": GITIGNORE_BOM, ".git/index": b"XXXX" + bytes(40)})
        relatorio, _ = self.auditar_com_espiao()
        self.assertEqual(relatorio["contagem"]["R3"], 0)
        self.assertEqual(len(relatorio["nao_verificado"]), 1)
        self.assertIn("(R3)", relatorio["nao_verificado"][0])
        self.assertIn("Não verificado:", "\n".join(linhas_do_relatorio(relatorio)))

    def test_indice_real_do_projeto(self):
        if not os.path.isfile(os.path.join(RAIZ_REAL, ".git", "index")):
            self.skipTest("projeto sem .git (cópia sem Git)")
        with Espiao(RAIZ_REAL) as espiao:
            caminhos = auditoria_codigo._ler_indice(RAIZ_REAL, os.path.realpath(RAIZ_REAL))
        self.assertEqual(espiao.abertos, [".git/index"])
        self.assertIn("main.py", caminhos)
        self.assertIn("autorizacao.py", caminhos)
        self.assertFalse([c for c in caminhos if auditoria_codigo._parece_dado_pessoal(c)])


class TestGitignore(unittest.TestCase):
    def test_gitignore_completo_nao_da_achado(self):
        self.assertEqual(_achados_gitignore(GITIGNORE_BOM, ["dados", "docs"]), [])
        self.assertEqual(_achados_gitignore(GITIGNORE_BOM.replace("\n", "\r\n"), ["dados"]), [])

    def test_linha_faltando_e_excecao(self):
        texto = GITIGNORE_BOM.replace("dados/\n", "") + "!quantum_facts.json\n"
        numero = texto.split("\n").index("!quantum_facts.json") + 1
        self.assertEqual(_achados_gitignore(texto, []), [
            (".gitignore", 0, "falta a linha dados/"),
            (".gitignore", numero, "exceção que pode devolver arquivo ao Git (!quantum_facts.json)"),
        ])

    def test_sem_gitignore(self):
        self.assertEqual(_achados_gitignore(None, ["dados"]), [
            (".gitignore", 0, "não há .gitignore na raiz (ou não pôde ser lido)"),
            ("dados/", 0, "pasta com nome de dados fora do .gitignore"),
        ])

    def test_pastas_dados_na_raiz(self):
        pastas = ["dados", "dados_copia", "Dados_Backup", "docs", "tests"]
        self.assertEqual(
            [arquivo for arquivo, _, _ in _achados_gitignore(GITIGNORE_BOM, pastas)],
            ["dados_copia/", "Dados_Backup/"],
        )
        for linhas_extras in ("dados_copia/\n/dados_backup\n", "dados*/\n", "dados*\n"):
            with self.subTest(linhas=linhas_extras):
                self.assertEqual(_achados_gitignore(GITIGNORE_BOM + linhas_extras, pastas), [])
        # Linha com pasta no meio não conta (para o lado seguro).
        self.assertEqual(
            len(_achados_gitignore(GITIGNORE_BOM + "x/dados_copia/\n", ["dados_copia"])), 1
        )


class TestTela(unittest.TestCase):
    @staticmethod
    def relatorio(achados, **extra):
        base = {
            "origem": "auditoria_codigo",
            "lidos": {"total": 10, "py": 4},
            "pulados": {"atalho": 0, "grande": 0, "sem_permissao": 0},
            "contagem": {"R1": len(achados), "R2": 0, "R3": 0, "R4": 0, "R5": 0},
            "incompleto": {"R1": False, "R2": False, "R3": False, "R4": False, "R5": False},
            "exemplos_ignorados": 0,
            "achados": achados,
            "cortado": False,
            "nao_verificado": [],
        }
        base.update(extra)
        return base

    def test_sem_achados(self):
        linhas = linhas_do_relatorio(self.relatorio([]))
        self.assertTrue(linhas[0].startswith("Lidos: 10 arquivos (4 .py). Nunca lidos: dados*"))
        self.assertIn("R1 execução dinâmica: nenhum achado", linhas)
        self.assertIn("R2 formato de chave: nenhum achado", linhas)
        self.assertIn("R3 dados pessoais e Git: nenhum achado", linhas)
        self.assertIn("R4 gravação em disco: nenhum achado", linhas)
        self.assertIn("R5 comandos perigosos em .ps1: nenhum achado", linhas)
        self.assertTrue(linhas[-1].startswith("Limites: regras fixas só veem o que está escrito"))

    def test_corta_a_lista_na_tela(self):
        achados = [
            {"regra": "R1", "arquivo": "a.py", "linha": n, "descricao": "usa eval"}
            for n in range(1, 46)
        ]
        linhas = linhas_do_relatorio(self.relatorio(
            achados, pulados={"atalho": 2, "grande": 1, "sem_permissao": 0},
        ))
        self.assertIn("R1 execução dinâmica: 45 achados", linhas)
        self.assertIn("  a.py:1 — usa eval", linhas)
        self.assertEqual(sum(1 for linha in linhas if linha.startswith("  a.py:")), 40)
        self.assertIn("… e mais 5 achado(s); as contagens acima estão completas.", linhas)
        self.assertIn("Pulados: 2 atalho(s), 1 grande(s) demais.", linhas)

    def test_regra_incompleta_nao_parece_tudo_certo(self):
        linhas = linhas_do_relatorio(self.relatorio(
            [], incompleto={"R1": False, "R2": False, "R3": True, "R4": False, "R5": False},
            nao_verificado=["não há pasta .git: não dá para saber o que está rastreado (R3)"],
        ))
        self.assertIn("R1 execução dinâmica: nenhum achado", linhas)
        self.assertIn(
            'R3 dados pessoais e Git: nenhum achado — INCOMPLETO: veja "Não verificado"', linhas
        )
        self.assertIn(
            "Não verificado: não há pasta .git: não dá para saber o que está rastreado (R3)",
            linhas,
        )


class TestComandoNoNucleo(unittest.TestCase):
    """`auditar codigo` pelo Nucleo, com um projeto falso e sem modelo."""

    def setUp(self):
        pilha = contextlib.ExitStack()
        self.addCleanup(pilha.close)
        trabalho = tempfile.TemporaryDirectory()
        self.addCleanup(trabalho.cleanup)
        projeto = tempfile.TemporaryDirectory()
        self.addCleanup(projeto.cleanup)
        antes = os.getcwd()
        self.addCleanup(os.chdir, antes)
        os.chdir(trabalho.name)  # memória, fatos e auditoria do portão ficam só aqui
        criar(projeto.name, {
            ".gitignore": GITIGNORE_BOM,
            "main.py": "import os\nx = eval('1')\n",
            "tests/t.py": f"# teste\n\nGROQ = '{GROQ}'\n",
            ".git/index": indice_git(["main.py"]),
        })
        self.engine = Mock()
        self.engine.provedor_atual = "local"
        self.engine.gerar_resposta.return_value = "Resposta."
        self.engine.status.return_value = {
            "provedor": "local", "modelo": "m", "ativo": True, "motivo": "Ok",
        }
        pilha.enter_context(patch.object(main, "AIEngine", return_value=self.engine))
        pilha.enter_context(patch.object(auditoria_codigo, "PASTA_PROJETO", projeto.name))
        self.canal = main.CanalColetor()
        self.nucleo = abrir_nucleo(self.canal)
        self.registros_iniciais = len(self.nucleo.memoria)

    def linhas_auditoria(self):
        caminho = main.resolver_caminho(main.ARQUIVO_AUDITORIA_DADOS)
        with open(caminho, encoding="utf-8") as arquivo:
            return arquivo.read()

    def test_mostra_os_achados_e_nao_chama_modelo(self):
        self.assertTrue(self.nucleo.processar("auditar codigo"))
        texto = self.canal.texto()
        self.assertIn("Auditoria do código (regras fixas, sem modelo;", texto)
        self.assertIn("  │ R1 execução dinâmica: 1 achado", texto)
        self.assertIn("  │   main.py:2 — usa eval", texto)
        self.assertIn("  │   tests/t.py:3 — possível chave (Groq)", texto)
        self.assertNotIn(GROQ, texto)
        self.engine.gerar_resposta.assert_not_called()
        self.assertEqual(len(self.nucleo.memoria), self.registros_iniciais)
        self.assertIsNone(self.nucleo.ultima_fonte)
        self.assertEqual(self.canal.perguntas, [])

    def test_auditoria_do_portao_guarda_so_a_acao(self):
        self.nucleo.processar("auditar codigo")
        registros = [json.loads(linha) for linha in self.linhas_auditoria().splitlines()]
        da_ferramenta = [r for r in registros if r.get("ferramenta") == NOME_FERRAMENTA]
        self.assertEqual([r["evento"] for r in da_ferramenta], ["proposta", "resultado"])
        self.assertEqual(da_ferramenta[0]["risco"], "leitura")
        self.assertEqual(da_ferramenta[0]["argumentos"], {})
        self.assertEqual(da_ferramenta[1]["resultado"], "ok")
        bruto = self.linhas_auditoria()
        self.assertNotIn(GROQ, bruto)
        self.assertNotIn("usa eval", bruto)

    def test_variacoes_do_comando(self):
        espiao = Mock(wraps=auditoria_codigo.auditar)
        with patch.object(auditoria_codigo, "auditar", espiao):
            for entrada in ("Auditar Código.", "auditar   codigo!", "  AUDITAR CODIGO  "):
                with self.subTest(entrada=entrada):
                    self.nucleo.processar(entrada)
            self.assertEqual(espiao.call_count, 3)
            # Com "?" é pergunta: vai para a conversa, não para a ferramenta.
            self.nucleo.processar("auditar codigo?")
        self.assertEqual(espiao.call_count, 3)

    def test_ctrl_c_interrompe_sem_derrubar_o_quantum(self):
        with patch.object(auditoria_codigo, "auditar", side_effect=KeyboardInterrupt):
            self.assertTrue(self.nucleo.processar("auditar codigo"))
        self.assertIn("Auditoria do código interrompida.", self.canal.texto())
        self.assertTrue(self.nucleo.processar("auditar codigo"))  # e funciona de novo
        self.assertIn("main.py:2 — usa eval", self.canal.texto())

    def test_freio_recusa_antes_de_ler(self):
        proibido = Mock(side_effect=AssertionError("não pode ler"))
        self.nucleo.processar("parar")
        with (
            patch.object(auditoria_codigo, "_abrir_bytes", proibido),
            patch.object(auditoria_codigo, "_listar", proibido),
        ):
            self.nucleo.processar("auditar codigo")
        proibido.assert_not_called()
        self.assertIn("Freio de emergência acionado", self.canal.texto())


class TestModulo(unittest.TestCase):
    """O próprio auditoria_codigo.py: só lê, não executa e passa na própria R1."""

    def setUp(self):
        with open(auditoria_codigo.__file__, encoding="utf-8") as arquivo:
            self.codigo = arquivo.read()
        self.arvore = ast.parse(self.codigo)

    def test_so_importa_biblioteca_padrao_portao_e_limpeza(self):
        importados = set()
        for no in ast.walk(self.arvore):
            if isinstance(no, ast.Import):
                importados.update(alias.name.split(".")[0] for alias in no.names)
            elif isinstance(no, ast.ImportFrom):
                importados.add((no.module or "").split(".")[0])
        self.assertLessEqual(importados, {
            "ast", "bisect", "fnmatch", "json", "os", "re", "stat", "struct", "unicodedata",
            "warnings", "autorizacao", "limpeza_texto",
        })

    def _funcoes_que_usam(self, encontrar):
        """Nomes das funções do módulo onde aparece um nó que `encontrar` aceita."""
        funcoes = []
        for funcao in ast.walk(self.arvore):
            if isinstance(funcao, ast.FunctionDef):
                funcoes.extend(funcao.name for no in ast.walk(funcao) if encontrar(no))
        fora = sum(1 for no in self.arvore.body if any(encontrar(n) for n in ast.walk(no))
                   and not isinstance(no, ast.FunctionDef))
        self.assertEqual(fora, 0)  # nada no nível do módulo
        return funcoes

    def test_abre_arquivo_uma_vez_e_so_para_ler(self):
        aberturas = [
            no for no in ast.walk(self.arvore)
            if isinstance(no, ast.Call) and isinstance(no.func, ast.Name) and no.func.id == "open"
        ]
        self.assertEqual(len(aberturas), 1)
        modo = aberturas[0].args[1]
        self.assertIsInstance(modo, ast.Constant)
        self.assertEqual(modo.value, "rb")
        # O único `open` e o único `os.scandir` ficam nas funções que os testes espionam.
        self.assertEqual(self._funcoes_que_usam(
            lambda no: isinstance(no, ast.Name) and no.id == "open"), ["_abrir_bytes"])
        self.assertEqual(self._funcoes_que_usam(
            lambda no: isinstance(no, ast.Attribute) and no.attr in ("scandir", "listdir", "walk")
            and isinstance(no.value, ast.Name) and no.value.id == "os"), ["_listar"])

    def test_nao_grava_nao_apaga_e_nao_fala_com_a_tela(self):
        # Do `os`, só listar pasta, ler metadados e montar caminhos.
        do_os, do_path = set(), set()
        for no in ast.walk(self.arvore):
            if not isinstance(no, ast.Attribute):
                continue
            if isinstance(no.value, ast.Name) and no.value.id == "os":
                do_os.add(no.attr)
            elif (
                isinstance(no.value, ast.Attribute)
                and isinstance(no.value.value, ast.Name)
                and no.value.value.id == "os"
                and no.value.attr == "path"
            ):
                do_path.add(no.attr)
        self.assertLessEqual(do_os, {"path", "scandir", "lstat"})
        self.assertLessEqual(do_path, {
            "abspath", "dirname", "isabs", "join", "normcase", "realpath", "relpath", "splitext",
        })
        nomes = {no.id for no in ast.walk(self.arvore) if isinstance(no, ast.Name)}
        atributos = {no.attr for no in ast.walk(self.arvore) if isinstance(no, ast.Attribute)}
        self.assertFalse({"print", "input", "shutil", "pathlib"} & nomes)
        self.assertFalse({"write", "write_text", "write_bytes", "truncate", "rmtree"} & atributos)

    def test_passa_na_propria_r1(self):
        self.assertEqual(_achados_r1(self.codigo), [])


class TestProjetoReal(unittest.TestCase):
    """O QUANTUM passa na própria auditoria (R1 e R2), com o espião ligado.

    A R3 não é conferida aqui: depende das pastas de cada computador (como uma
    cópia de backup de dados/ na raiz).
    """

    def test_projeto_real_passa_em_r1_e_r2(self):
        with Espiao(RAIZ_REAL) as espiao:
            relatorio = auditar(RAIZ_REAL)
        self.assertEqual(espiao.violacoes, [])
        regras = [(a["regra"], a["arquivo"], a["linha"], a["descricao"])
                  for a in relatorio["achados"] if a["regra"] in ("R1", "R2")]
        self.assertEqual(regras, [])
        for arquivo in ("main.py", "autorizacao.py", "auditoria_codigo.py",
                        "tests/test_t20b_auditoria_codigo.py"):
            self.assertIn(arquivo, espiao.abertos)
        self.assertGreaterEqual(relatorio["lidos"]["py"], 50)


if __name__ == "__main__":
    unittest.main()
