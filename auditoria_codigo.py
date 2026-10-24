"""Auditoria do próprio código por regras fixas, sem modelo (T20b).

`auditar()` lê os arquivos do projeto como TEXTO, sem importar nem executar
nada, e procura três famílias de problemas (detalhes e limites em
docs/t20b_auditoria_codigo.md):

- R1, execução dinâmica (só `.py` e `.pyw`): eval, exec, compile,
  __import__, subprocess, os.system e afins. Usa a árvore do código (`ast`),
  como os testes do projeto: montar a árvore não executa nada, e um texto ou
  um comentário que só cita "eval" não conta;
- R2, formato de chave de API (todos os arquivos lidos). O valor encontrado
  nunca entra no resultado: só o arquivo, a linha e o tipo;
- R3, dados pessoais e o Git: caminho rastreado com nome de dado pessoal
  (lido do `.git/index`, sem subprocess), linhas de proteção do `.gitignore`
  e pastas `dados*` fora dele.

Regras de privacidade:
- só lê a lista fechada `LEITURA_PERMITIDA`; nunca lê nem lista nada de
  `dados/` ou de outra pasta `dados*`; nunca abre `quantum_memory*`,
  `quantum_facts*`, `quantum_auditoria*`, `quantum_experiencias*`, `.env*`
  nem o resto do `.git/` (só o índice, para a lista de caminhos rastreados);
- pula atalhos (link simbólico, junção do Windows, hard link);
- o que ficou de fora de propósito aparece pelo NOME em "não verificado" e a
  regra afetada fica marcada como incompleta: nunca um "tudo certo" falso;
- toda abertura passa por `_abrir_bytes` (só "rb") e toda listagem por
  `_listar` (os testes espionam as duas e conferem que são as únicas);
- a saída é DADO, não comando: JSON com origem="auditoria_codigo", só
  mostrado na tela. Nada daqui vai a modelo, memória, fatos ou nuvem.

Arquivo que governa o sistema (T20b): decide o que o QUANTUM lê do disco.
Só importa a biblioteca padrão, `autorizacao` e `limpeza_texto` (um teste
confere).
"""

import ast
import bisect
import fnmatch
import json
import os
import re
import stat
import struct
import unicodedata
import warnings

from autorizacao import RISCO_LEITURA, Ferramenta
from limpeza_texto import limpar_linha

NOME_FERRAMENTA = "auditar_codigo"
ORIGEM = "auditoria_codigo"

# A pasta auditada é sempre a do projeto: a ferramenta não recebe argumentos.
PASTA_PROJETO = os.path.dirname(os.path.abspath(__file__))

# Lista fechada do que é lido: (pasta relativa à raiz, entra nas subpastas,
# extensões, nomes exatos). "" é a raiz, só o primeiro nível.
LEITURA_PERMITIDA = (
    ("", False, (".py", ".pyw", ".md", ".ps1"), ("requirements.txt", ".gitignore")),
    ("tests", True, (".py", ".pyw", ".md", ".txt", ".json"), ()),
    ("docs", True, (".md",), ()),
    ("ferramentas", False, (".ps1", ".py", ".pyw"), ()),
)
_EXTENSOES_PYTHON = (".py", ".pyw")

# Segunda trava, depois da lista fechada: nunca lidos, em nenhuma pasta.
_PREFIXOS_PROIBIDOS = (
    "quantum_memory", "quantum_facts", "quantum_auditoria", "quantum_experiencias",
)
_PASTAS_PROIBIDAS = frozenset({"__pycache__", "avaliacoes", "biblioteca"})

MAX_BYTES_ARQUIVO = 1024 * 1024
MAX_BYTES_INDICE = 32 * 1024 * 1024
MAX_BYTES_TOTAL = 50 * 1024 * 1024
MAX_ARQUIVOS = 3000
MAX_PROFUNDIDADE = 6
MAX_ACHADOS = 200
MAX_NAO_VERIFICADO = 30
MAX_ACHADOS_NA_TELA = 40
_MAX_CAMINHO = 200
_MAX_DESCRICAO = 120

_MOTIVOS_DO_PULO = {
    "atalho": "atalho (link, junção ou hard link)",
    "grande": "grande demais (mais de 1 MB)",
}


class _Pulado(Exception):
    """Arquivo que não foi lido de propósito (atalho, grande demais...)."""

    def __init__(self, motivo):
        super().__init__(motivo)
        self.motivo = motivo


class _IndiceIlegivel(Exception):
    """O índice do Git não pôde ser lido com segurança: R3 fica "não verificado"."""

    def __init__(self, motivo):
        super().__init__(motivo)
        self.motivo = motivo


class _NaoAnalisado(Exception):
    """A árvore do código não pôde ser montada: R1 fica "não verificada"."""


def _normalizar(texto):
    """Sem acentos e sem maiúsculas (o Windows não diferencia maiúsculas)."""
    decomposto = unicodedata.normalize("NFKD", str(texto).casefold())
    return "".join(c for c in decomposto if not unicodedata.combining(c))


def _limpo(caminho):
    """Caminho para o resultado: sem códigos de terminal e com limite."""
    return limpar_linha(caminho, _MAX_CAMINHO, reticencias=True)


def _eh_python(relativo):
    return relativo.casefold().endswith(_EXTENSOES_PYTHON)


def _regras_afetadas(relativo, eh_pasta=False):
    """Regras que ficam incompletas quando este caminho não é lido."""
    return ("R1", "R2") if eh_pasta or _eh_python(relativo) else ("R2",)


# ------------------------------------------------------------
# O que pode ser lido (as três travas)
# ------------------------------------------------------------

def _caminho_proibido(relativo):
    """True se o caminho (relativo à raiz, com '/') nunca pode ser lido nem listado."""
    partes = [
        _normalizar(parte)
        for parte in relativo.replace("\\", "/").split("/")
        if parte not in ("", ".")
    ]
    if ".." in partes:
        return True
    for parte in partes:
        if parte.startswith("dados") or parte in _PASTAS_PROIBIDAS:
            return True
        # .git, .venv, .env...: só o .gitignore da raiz é lido.
        if parte.startswith(".") and partes != [".gitignore"]:
            return True
    return bool(partes) and partes[-1].startswith(_PREFIXOS_PROIBIDOS)


def _eh_atalho(info):
    """Link simbólico ou ponto de nova análise do Windows (junção, entre outros)."""
    atributos = getattr(info, "st_file_attributes", 0)
    return stat.S_ISLNK(info.st_mode) or bool(atributos & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def _dentro_do_projeto(raiz_real, absoluto):
    """O caminho real (sem atalhos) fica dentro do projeto e fora do proibido."""
    real = os.path.realpath(absoluto)
    try:
        relativo = os.path.relpath(real, raiz_real).replace("\\", "/")
    except ValueError:  # outro disco, no Windows
        return False
    if relativo == ".." or relativo.startswith("../") or os.path.isabs(relativo):
        return False
    return not _caminho_proibido(relativo)


def _listar(pasta):
    """A única listagem de pasta (os testes espionam esta função).

    Devolve (nome, atalho, é pasta, é arquivo) de cada item, sem seguir atalhos.
    """
    itens = []
    with os.scandir(pasta) as entradas:
        for entrada in entradas:
            atalho = entrada.is_symlink() or entrada.is_junction()
            itens.append((
                entrada.name,
                atalho,
                not atalho and entrada.is_dir(follow_symlinks=False),
                not atalho and entrada.is_file(follow_symlinks=False),
            ))
    return sorted(itens)


def _abrir_bytes(caminho, limite):
    """A única abertura de arquivo (os testes espionam esta função).

    Só leitura binária, no máximo `limite` + 1 bytes (para saber se passou).
    """
    with open(caminho, "rb") as arquivo:
        return arquivo.read(limite + 1)


def _pasta_pode_ser_listada(raiz, raiz_real, pasta):
    if not pasta:
        return True
    absoluto = os.path.join(raiz, *pasta.split("/"))
    try:
        info = os.lstat(absoluto)
    except OSError:
        return False
    return (
        not _eh_atalho(info)
        and stat.S_ISDIR(info.st_mode)
        and _dentro_do_projeto(raiz_real, absoluto)
    )


def _coletar(raiz, raiz_real, pulados, avisar):
    """Arquivos que podem ser lidos (relativos, com '/') e as pastas da raiz.

    Das pastas da raiz guarda só os NOMES (para a R3): nenhuma pasta fora da
    lista fechada é listada. O que ficaria na auditoria, mas foi deixado de
    fora de propósito, é avisado só pelo nome (`avisar`).
    """
    regras = {
        pasta: (recursivo, extensoes, nomes)
        for pasta, recursivo, extensoes, nomes in LEITURA_PERMITIDA
    }
    arquivos, pastas_raiz = [], []
    pendentes = [("", regras[""], 0)]
    while pendentes:
        pasta, regra, profundidade = pendentes.pop()
        recursivo, extensoes, nomes = regra
        if not _pasta_pode_ser_listada(raiz, raiz_real, pasta):
            pulados["atalho"] += 1
            avisar(f"{_limpo(pasta)}/: atalho ou fora do projeto, não foi lida", ("R1", "R2"))
            continue
        absoluto = os.path.join(raiz, *pasta.split("/")) if pasta else raiz
        try:
            itens = _listar(absoluto)
        except OSError:
            avisar(
                f"{_limpo(pasta or 'raiz')}: não consegui listar a pasta",
                ("R1", "R2") if pasta else ("R1", "R2", "R3"),
            )
            continue
        for nome, atalho, eh_pasta, eh_arquivo in itens:
            relativo = f"{pasta}/{nome}" if pasta else nome
            nome_normal = _normalizar(nome)
            if not pasta and (eh_pasta or atalho):
                pastas_raiz.append(nome)
            candidato = eh_arquivo and (
                nome_normal in nomes or os.path.splitext(nome_normal)[1] in extensoes
            )
            subpasta = (
                eh_pasta and bool(pasta)
                and not nome_normal.startswith(".") and nome_normal != "__pycache__"
            )
            if _caminho_proibido(relativo):
                # Só o nome: avisa o que seria lido se o nome não fosse proibido.
                if candidato or (subpasta and recursivo):
                    avisar(
                        f"{_limpo(relativo)}{'/' if eh_pasta else ''}: nome de dado "
                        "pessoal ou proibido, não foi lido",
                        _regras_afetadas(relativo, eh_pasta),
                    )
                continue
            if atalho:
                pulados["atalho"] += 1
                avisar(f"{_limpo(relativo)}: {_MOTIVOS_DO_PULO['atalho']}, não foi lido",
                       ("R1", "R2"))
                continue
            if eh_pasta:
                if not pasta:
                    if nome_normal in regras:
                        pendentes.append((relativo, regras[nome_normal], 1))
                    else:
                        avisar(f"{_limpo(nome)}/: pasta fora da lista fechada, não foi lida",
                               ("R1", "R2"))
                elif recursivo and profundidade < MAX_PROFUNDIDADE:
                    pendentes.append((relativo, regra, profundidade + 1))
                elif subpasta:
                    avisar(f"{_limpo(relativo)}/: subpasta fora da lista fechada, não foi lida",
                           ("R1", "R2"))
                continue
            if candidato:
                if len(arquivos) >= MAX_ARQUIVOS:
                    avisar(f"mais de {MAX_ARQUIVOS} arquivos: o resto não foi lido",
                           ("R1", "R2"))
                    return sorted(arquivos), sorted(pastas_raiz)
                arquivos.append(relativo)
    return sorted(arquivos), sorted(pastas_raiz)


def _ler_permitido(raiz, raiz_real, relativo):
    """Bytes de um arquivo da lista fechada, depois das três travas."""
    if _caminho_proibido(relativo):
        raise _Pulado("atalho")  # não acontece: _coletar já filtrou
    absoluto = os.path.join(raiz, *relativo.split("/"))
    info = os.lstat(absoluto)
    # Hard link (st_nlink > 1) também é atalho: o mesmo arquivo pode estar em dados/.
    if _eh_atalho(info) or not stat.S_ISREG(info.st_mode) or info.st_nlink > 1:
        raise _Pulado("atalho")
    if not _dentro_do_projeto(raiz_real, absoluto):
        raise _Pulado("atalho")
    if info.st_size > MAX_BYTES_ARQUIVO:
        raise _Pulado("grande")
    dados = _abrir_bytes(absoluto, MAX_BYTES_ARQUIVO)
    if len(dados) > MAX_BYTES_ARQUIVO:
        raise _Pulado("grande")
    return dados


# ------------------------------------------------------------
# R1 — execução dinâmica (árvore do código)
# ------------------------------------------------------------

_NOMES_PROIBIDOS = frozenset({"eval", "exec", "compile", "__import__"})
# Módulos que rodam programas ou código: desserializar com pickle roda código;
# timeit, cProfile, profile, pdb, trace e doctest rodam texto como código.
_MODULOS_PROIBIDOS = frozenset({
    "subprocess", "_posixsubprocess", "pty", "runpy", "importlib", "code", "codeop",
    "ctypes", "multiprocessing", "pickle", "marshal", "shelve", "webbrowser",
    "timeit", "cProfile", "profile", "pdb", "trace", "doctest",
})
_MODULOS_PROIBIDOS_PONTILHADOS = frozenset({"asyncio.subprocess"})
_MODULOS_OS = frozenset({"os", "nt", "posix"})
_FUNCOES_OS_PROIBIDAS = frozenset({
    "system", "popen", "startfile", "posix_spawn", "posix_spawnp", "fork", "forkpty",
    "execl", "execle", "execlp", "execlpe", "execv", "execve", "execvp", "execvpe",
    "spawnl", "spawnle", "spawnlp", "spawnlpe", "spawnv", "spawnve", "spawnvp", "spawnvpe",
})
_FUNCOES_ASYNCIO_PROIBIDAS = frozenset({
    "subprocess", "create_subprocess_exec", "create_subprocess_shell",
})
# `_winapi.CreateProcess` é a base do subprocess no Windows.
_FUNCOES_WINAPI_PROIBIDAS = frozenset({"CreateProcess"})
_MODULOS_COM_FUNCOES_PROIBIDAS = _MODULOS_OS | {"asyncio", "builtins", "_winapi"}
# Nomes que levam a um texto (string) que a árvore lê e que pode vir escrito com
# escape ou juntado: getattr(os, "system"), __builtins__["eval"],
# vars(os)["system"], os.__dict__["system"] e sys.modules["subprocess"].
_GATILHOS_DE_TEXTO = frozenset({
    "getattr", "builtins", "__builtins__", "vars", "__dict__", "modules",
})

# Filtro rápido: só monta a árvore de um arquivo que tem algum destes nomes.
# É feito das mesmas listas, e todo uso que depende de um texto tem o seu
# gatilho próprio (_GATILHOS_DE_TEXTO), então todo achado da R1 passa por ele.
# O texto é normalizado (NFKC) como o Python faz com os nomes (`ｅｖａｌ` vira
# `eval`).
_GATILHOS_R1 = re.compile(
    r"\b(?:"
    + "|".join(sorted(
        _NOMES_PROIBIDOS | _MODULOS_PROIBIDOS | _FUNCOES_OS_PROIBIDAS
        | _FUNCOES_ASYNCIO_PROIBIDAS | _FUNCOES_WINAPI_PROIBIDAS | _GATILHOS_DE_TEXTO
    ))
    + r")\b|\bimport\s*\*"
)

# Nome usado no código -> módulo. Os nomes padrão já valem sem o import
# (`os.system` conta mesmo num arquivo que esqueceu o `import os`).
_APELIDOS_PADRAO = {
    "os": "os", "nt": "nt", "posix": "posix", "asyncio": "asyncio", "sys": "sys",
    "_winapi": "_winapi", "builtins": "builtins", "__builtins__": "builtins",
}


def _modulo_proibido(modulo):
    return (
        modulo.split(".")[0] in _MODULOS_PROIBIDOS
        or modulo in _MODULOS_PROIBIDOS_PONTILHADOS
    )


def _proibido_no_modulo(modulo, nome):
    """True se `modulo.nome` roda programa ou código."""
    if _modulo_proibido(modulo):
        return True  # qualquer coisa de um módulo proibido
    if modulo in _MODULOS_OS:
        return nome in _FUNCOES_OS_PROIBIDAS
    if modulo == "asyncio":
        return nome in _FUNCOES_ASYNCIO_PROIBIDAS
    if modulo == "_winapi":
        return nome in _FUNCOES_WINAPI_PROIBIDAS
    if modulo == "builtins":
        return nome in _NOMES_PROIBIDOS
    return False


def _texto_constante(no):
    if isinstance(no, ast.Constant) and isinstance(no.value, str):
        return no.value
    return None


def _eh_sys_modules(no, apelidos):
    return (
        isinstance(no, ast.Attribute)
        and no.attr == "modules"
        and isinstance(no.value, ast.Name)
        and apelidos.get(no.value.id) == "sys"
    )


def _modulo_de(no, apelidos):
    """O módulo que a expressão representa (`os`, `sys.modules["os"]`...) ou None."""
    if isinstance(no, ast.Name):
        return apelidos.get(no.id)
    if isinstance(no, ast.Subscript) and _eh_sys_modules(no.value, apelidos):
        return _texto_constante(no.slice)
    if (
        isinstance(no, ast.Call)
        and isinstance(no.func, ast.Attribute)
        and no.func.attr == "get"
        and _eh_sys_modules(no.func.value, apelidos)
        and no.args
    ):
        return _texto_constante(no.args[0])
    return None


def _achados_r1(texto):
    """(linha, descrição) dos usos proibidos. Levanta _NaoAnalisado se não der."""
    if not _GATILHOS_R1.search(unicodedata.normalize("NFKC", texto)):
        return []
    try:
        with warnings.catch_warnings():
            # Avisos do analisador (ex.: escape inválido) não são assunto da R1
            # e não podem sujar a tela.
            warnings.simplefilter("ignore")
            nos = list(ast.walk(ast.parse(texto)))
    except (SyntaxError, ValueError, RecursionError, MemoryError, OverflowError):
        raise _NaoAnalisado() from None

    achados = set()
    apelidos = dict(_APELIDOS_PADRAO)
    # Primeiro os imports (eles também criam os apelidos).
    for no in nos:
        if isinstance(no, ast.Import):
            for alias in no.names:
                if _modulo_proibido(alias.name):
                    achados.add((no.lineno, f"importa {alias.name}"))
                if alias.asname:
                    apelidos[alias.asname] = alias.name
        elif isinstance(no, ast.ImportFrom) and no.level == 0:
            modulo = no.module or ""
            if _modulo_proibido(modulo):
                achados.add((no.lineno, f"importa {modulo}"))
                continue
            for alias in no.names:
                if alias.name == "*" and modulo in _MODULOS_COM_FUNCOES_PROIBIDAS:
                    achados.add((no.lineno, f"importa tudo de {modulo}"))
                elif _proibido_no_modulo(modulo, alias.name):
                    achados.add((no.lineno, f"importa {modulo}.{alias.name}"))
    # Depois os apelidos por atribuição (`x = os`, `m = sys.modules["os"]`).
    atribuicoes = [no for no in nos if isinstance(no, ast.Assign)]
    for _ in range(3):  # cadeias curtas: `y = x` depois de `x = os`
        mudou = False
        for no in atribuicoes:
            modulo = _modulo_de(no.value, apelidos)
            if modulo is None:
                continue
            for alvo in no.targets:
                if isinstance(alvo, ast.Name) and apelidos.get(alvo.id) != modulo:
                    apelidos[alvo.id] = modulo
                    mudou = True
        if not mudou:
            break
    # Por fim, os usos.
    for no in nos:
        if isinstance(no, ast.Name):
            if isinstance(no.ctx, ast.Load) and no.id in _NOMES_PROIBIDOS:
                achados.add((no.lineno, f"usa {no.id}"))
        elif isinstance(no, ast.Attribute):
            modulo = _modulo_de(no.value, apelidos)
            if modulo is not None and _proibido_no_modulo(modulo, no.attr):
                achados.add((no.lineno, f"usa {modulo}.{no.attr}"))
        elif isinstance(no, ast.Subscript):
            nome, alvo = _texto_constante(no.slice), no.value
            if (
                isinstance(alvo, ast.Call)
                and isinstance(alvo.func, ast.Name)
                and alvo.func.id == "vars"
                and len(alvo.args) == 1
            ):
                modulo = _modulo_de(alvo.args[0], apelidos)  # vars(os)["system"]
            elif isinstance(alvo, ast.Attribute) and alvo.attr == "__dict__":
                modulo = _modulo_de(alvo.value, apelidos)  # os.__dict__["system"]
            else:
                modulo = _modulo_de(alvo, apelidos)  # __builtins__["eval"]
            if nome is not None and modulo is not None and _proibido_no_modulo(modulo, nome):
                achados.add((no.lineno, f"usa {modulo}[{nome!r}]"))
        elif isinstance(no, ast.Call):
            # getattr(os, "system"), getattr(sys.modules["os"], "system")
            if (
                isinstance(no.func, ast.Name)
                and no.func.id == "getattr"
                and len(no.args) >= 2
            ):
                modulo = _modulo_de(no.args[0], apelidos)
                nome = _texto_constante(no.args[1])
                if modulo is not None and nome is not None and _proibido_no_modulo(modulo, nome):
                    achados.add((no.lineno, f"usa getattr({modulo}, {nome!r})"))
        if isinstance(no, (ast.Subscript, ast.Call)):
            # sys.modules["subprocess"] e sys.modules.get("subprocess")
            modulo = _modulo_de(no, apelidos)
            if modulo is not None and _modulo_proibido(modulo):
                achados.add((no.lineno, f"usa sys.modules[{modulo!r}]"))
    return sorted(achados)


# ------------------------------------------------------------
# R2 — formato de chave de API (texto)
# ------------------------------------------------------------

_ANTES = r"(?<![A-Za-z0-9_\-])"
# (tipo, textos que precisam aparecer no arquivo, padrão). Os textos são um
# filtro rápido: sem eles, o padrão nem roda.
_PADROES_CHAVE = (
    ("Groq", ("gsk_",), re.compile(_ANTES + r"gsk_[A-Za-z0-9]{40,}")),
    ("Tavily", ("tvly-",), re.compile(_ANTES + r"tvly-[A-Za-z0-9_\-]{20,}")),
    ("Jina", ("jina_",), re.compile(_ANTES + r"jina_[A-Za-z0-9]{30,}")),
    ("Google", ("AIza",), re.compile(_ANTES + r"AIza[0-9A-Za-z_\-]{35}")),
    ("OpenAI ou Anthropic", ("sk-",), re.compile(_ANTES + r"sk-[A-Za-z0-9_\-]{20,}")),
    ("Hugging Face", ("hf_",), re.compile(_ANTES + r"hf_[A-Za-z0-9]{30,}")),
    ("GitHub", ("gh", "github_pat_"), re.compile(
        _ANTES + r"(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{40,})"
    )),
    ("AWS", ("AKIA",), re.compile(_ANTES + r"AKIA[0-9A-Z]{16}(?![0-9A-Z])")),
    ("chave privada", ("PRIVATE KEY",), re.compile(
        r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----"
    )),
)

# Valor fixo junto de um nome de segredo. Os nomes só começam onde uma palavra
# começa, têm limite e os padrões não voltam atrás (quantificadores
# possessivos, `*+`), para um arquivo enorme (minificado) não travar a busca.
_PREFIXO_DE_TEXTO = r"[rRbBuUfF]{0,2}"
_VALOR_ENTRE_ASPAS = r"(?P<aspas>\"\"\"|'''|[\"'])(?P<valor>[^\"'\s]{16,400}+)(?P=aspas)"
_PADROES_VARIAVEL = (
    # NOME = "valor", NOME: str = "valor", "NOME": "valor", nome="valor",
    # $env:NOME = "valor" e $nome = "valor" (PowerShell); aceita r"…" e """…""".
    re.compile(
        r"(?<![A-Za-z0-9_$:.\-])"
        r"(?P<nome>\$?(?i:env:)?[A-Za-z_][A-Za-z0-9_.\-]{0,80}+)"
        r"(?:\s*+:\s*+[A-Za-z_][A-Za-z0-9_.]{0,40}+)?[\"']?\]?\s*+(?::=|=|:)\s*+"
        + _PREFIXO_DE_TEXTO + _VALOR_ENTRE_ASPAS
    ),
    # Nome e valor como argumentos: os.getenv("NOME", "valor"),
    # setdefault("NOME", "valor"), SetEnvironmentVariable("NOME", "valor", "User").
    re.compile(
        r"[\"'](?P<nome>[A-Za-z_][A-Za-z0-9_.\-]{0,80}+)[\"']\s*+,\s*+"
        + _PREFIXO_DE_TEXTO + _VALOR_ENTRE_ASPAS
    ),
    # setx NOME "valor" ou setx NOME valor (prompt do Windows).
    re.compile(
        r"(?<![A-Za-z0-9_])(?i:setx)\s++(?P<nome>[A-Za-z_][A-Za-z0-9_]{0,80}+)\s++"
        r"[\"']?(?P<valor>[^\"'\s]{16,400}+)"
    ),
)
# Só fora dos .py: NOME=valor sem aspas (arquivo .env, `export` do bash).
_PADRAO_VALOR_SEM_ASPAS = re.compile(
    r"(?<![A-Za-z0-9_$:.\-])(?P<nome>[A-Za-z_][A-Za-z0-9_]{0,80}+)="
    r"(?P<valor>[A-Za-z0-9_\-.+/]{16,400}+)(?![A-Za-z0-9_\-.+/])"
)
_PALAVRAS_DE_NOME_SECRETO = (
    "key", "token", "secret", "senha", "password", "passwd", "chave",
)
# Valor com uma destas palavras é exemplo de teste ou de documentação (uma
# chave de verdade é aleatória: não tem palavras em português).
_PALAVRAS_DE_EXEMPLO = (
    "exemplo", "example", "falsa", "falso", "fake", "dummy", "test", "xxxx",
    "placeholder", "sua_chave", "sua-chave", "suachave", "sentinela", "chave",
)
_QUEBRA_DE_LINHA = re.compile(r"\r\n|\r|\n")


def _eh_exemplo(valor):
    normal = _normalizar(valor)
    return any(palavra in normal for palavra in _PALAVRAS_DE_EXEMPLO)


def _nome_secreto(nome):
    normal = _normalizar(nome)
    return any(palavra in normal for palavra in _PALAVRAS_DE_NOME_SECRETO)


def _valor_parece_segredo(valor):
    return (
        "://" not in valor
        and any(c.isalpha() for c in valor)
        and any(c.isdigit() for c in valor)
    )


def _linhas(texto):
    """As linhas como o Python e os editores contam (\\r\\n, \\r ou \\n)."""
    return _QUEBRA_DE_LINHA.split(texto)


def _achados_r2(texto, python=True):
    """(linha, descrição) das possíveis chaves e o número de linhas de exemplo.

    Uma descrição por linha (a do prefixo conhecido vale mais). A descrição
    nunca contém o valor encontrado. `python=False` (documento, script, texto)
    também procura `NOME=valor` sem aspas.
    """
    por_linha, de_exemplo = {}, set()
    inicios = []  # começo de cada linha; só é montado se houver um achado

    def anotar(posicao, valor, descricao):
        if not inicios:
            inicios.append(0)
            inicios.extend(quebra.end() for quebra in _QUEBRA_DE_LINHA.finditer(texto))
        linha = bisect.bisect_right(inicios, posicao)
        if _eh_exemplo(valor):
            de_exemplo.add(linha)
        else:
            por_linha.setdefault(linha, descricao)

    for tipo, textos, padrao in _PADROES_CHAVE:
        if any(trecho in texto for trecho in textos):
            for encontrado in padrao.finditer(texto):
                anotar(encontrado.start(), encontrado.group(0), f"possível chave ({tipo})")
    minusculo = texto.casefold()
    if any(palavra in minusculo for palavra in _PALAVRAS_DE_NOME_SECRETO):
        padroes = _PADROES_VARIAVEL if python else _PADROES_VARIAVEL + (_PADRAO_VALOR_SEM_ASPAS,)
        for padrao in padroes:
            for encontrado in padrao.finditer(texto):
                nome, valor = encontrado.group("nome"), encontrado.group("valor")
                if _nome_secreto(nome) and _valor_parece_segredo(valor):
                    anotar(
                        encontrado.start(), valor,
                        f"valor fixo numa variável de segredo ({limpar_linha(nome, 60)})",
                    )
    return sorted(por_linha.items()), len(de_exemplo - por_linha.keys())


# ------------------------------------------------------------
# R3 — dados pessoais e o Git
# ------------------------------------------------------------

LINHAS_GITIGNORE_OBRIGATORIAS = (
    "dados/",
    "biblioteca/",
    "quantum_memory*.jsonl",
    "quantum_facts*.json*",
    "quantum_auditoria*.jsonl",
    "quantum_experiencias*.jsonl",
    ".env",
    ".env.*",
)
_EXCECOES_GITIGNORE_PERMITIDAS = frozenset({"!.env.example"})

_ASSINATURA_INDICE = b"DIRC"
# Tempos, dispositivo, inode, modo, dono, grupo, tamanho, SHA-1 e flags.
_TAMANHO_FIXO_ENTRADA = 62
_MAX_ENTRADAS_INDICE = 200_000


def _ler_varint(dados, posicao):
    """Número no formato "offset" do Git (nomes do índice na versão 4)."""
    if posicao >= len(dados):
        raise _IndiceIlegivel("índice do Git cortado")
    byte = dados[posicao]
    posicao += 1
    valor = byte & 0x7F
    while byte & 0x80:
        if posicao >= len(dados) or valor > 0xFFFFFF:
            raise _IndiceIlegivel("índice do Git inconsistente")
        byte = dados[posicao]
        posicao += 1
        valor = ((valor + 1) << 7) | (byte & 0x7F)
    return valor, posicao


def _conferir_extensoes(dados, posicao):
    """Recusa índice dividido ('link') ou esparso ('sdir'): a lista estaria incompleta."""
    fim = len(dados) - 20  # o hash do arquivo fica no fim
    while posicao + 8 <= fim:
        assinatura = dados[posicao:posicao + 4]
        (tamanho,) = struct.unpack(">I", dados[posicao + 4:posicao + 8])
        if assinatura in (b"link", b"sdir"):
            raise _IndiceIlegivel("índice do Git dividido ou esparso")
        posicao += 8 + tamanho


def _caminhos_do_indice(dados):
    """Caminhos do índice do Git (versões 2, 3 e 4), só os nomes.

    Confere tamanhos, ordem e terminadores. Qualquer coisa inesperada levanta
    _IndiceIlegivel: melhor "não verificado" do que um "nada rastreado" errado.
    """
    if len(dados) < 12 or dados[:4] != _ASSINATURA_INDICE:
        raise _IndiceIlegivel("o índice do Git não tem a assinatura esperada")
    versao, total = struct.unpack(">II", dados[4:12])
    if versao not in (2, 3, 4):
        raise _IndiceIlegivel(f"índice do Git na versão {versao}, que esta auditoria não lê")
    if total > _MAX_ENTRADAS_INDICE:
        raise _IndiceIlegivel("índice do Git com entradas demais")
    posicao, anterior, caminhos = 12, b"", []
    for _ in range(total):
        fim_fixo = posicao + _TAMANHO_FIXO_ENTRADA
        if fim_fixo > len(dados):
            raise _IndiceIlegivel("índice do Git cortado")
        (flags,) = struct.unpack(">H", dados[fim_fixo - 2:fim_fixo])
        inicio_nome = fim_fixo
        if flags & 0x4000:  # flags estendidas: só existem a partir da versão 3
            if versao < 3:
                raise _IndiceIlegivel("índice do Git inconsistente")
            inicio_nome += 2
        if versao == 4:
            # O nome vem comprimido: tira N bytes do fim do anterior e soma o resto.
            retirar, inicio_sufixo = _ler_varint(dados, inicio_nome)
            if retirar > len(anterior):
                raise _IndiceIlegivel("índice do Git inconsistente")
            fim_nome = dados.find(b"\x00", inicio_sufixo)
            if fim_nome < 0:
                raise _IndiceIlegivel("índice do Git cortado")
            nome = anterior[:len(anterior) - retirar] + dados[inicio_sufixo:fim_nome]
            posicao = fim_nome + 1
        else:
            fim_nome = dados.find(b"\x00", inicio_nome)
            if fim_nome < 0:
                raise _IndiceIlegivel("índice do Git cortado")
            nome = dados[inicio_nome:fim_nome]
            # Cada entrada termina com 1 a 8 bytes nulos, até um múltiplo de 8.
            fim_entrada = posicao + ((fim_nome - posicao) // 8 + 1) * 8
            if fim_entrada > len(dados) or dados[fim_nome:fim_entrada].strip(b"\x00"):
                raise _IndiceIlegivel("índice do Git inconsistente")
            posicao = fim_entrada
        if (flags & 0x0FFF) != min(len(nome), 0x0FFF):
            raise _IndiceIlegivel("índice do Git inconsistente")
        if not nome or nome < anterior:
            raise _IndiceIlegivel("índice do Git fora de ordem")
        caminhos.append(nome.decode("utf-8", errors="replace"))
        anterior = nome
    _conferir_extensoes(dados, posicao)
    return caminhos


def _ler_indice(raiz, raiz_real):
    """Caminhos rastreados pelo Git, lidos do `.git/index` (nunca de outro arquivo do .git)."""
    pasta_git = os.path.join(raiz, ".git")
    try:
        info = os.lstat(pasta_git)
    except FileNotFoundError:
        raise _IndiceIlegivel("não há pasta .git") from None
    if _eh_atalho(info) or not stat.S_ISDIR(info.st_mode):
        raise _IndiceIlegivel("o .git não é uma pasta comum (worktree ou atalho)")
    caminho = os.path.join(pasta_git, "index")
    try:
        info = os.lstat(caminho)
    except FileNotFoundError:
        raise _IndiceIlegivel("não há .git/index") from None
    esperado = os.path.normcase(os.path.join(raiz_real, ".git", "index"))
    if (
        _eh_atalho(info)
        or not stat.S_ISREG(info.st_mode)
        or info.st_nlink > 1  # hard link: poderia ser um arquivo de dados/
        or os.path.normcase(os.path.realpath(caminho)) != esperado
    ):
        raise _IndiceIlegivel("o .git/index não é um arquivo comum")
    if info.st_size > MAX_BYTES_INDICE:
        raise _IndiceIlegivel("índice do Git grande demais")
    dados = _abrir_bytes(caminho, MAX_BYTES_INDICE)
    if len(dados) > MAX_BYTES_INDICE:
        raise _IndiceIlegivel("índice do Git grande demais")
    return _caminhos_do_indice(dados)


def _parece_dado_pessoal(caminho):
    """Caminho rastreado com cara de dado pessoal (nome `dados*`, `quantum_*` ou .env)."""
    partes = [_normalizar(parte) for parte in caminho.split("/") if parte]
    if not partes:
        return False
    if any(parte.startswith("dados") for parte in partes):
        return True
    if partes[0] == "biblioteca" and len(partes) > 1:  # item 10 (D6): arquivos pessoais
        return True
    nome = partes[-1]
    return (
        nome.startswith(_PREFIXOS_PROIBIDOS)
        or nome == ".env"
        or (nome.startswith(".env.") and nome != ".env.example")
    )


def _pasta_ignorada(nome, linhas):
    """True se uma linha simples do .gitignore (sem '/' no meio) cobre a pasta da raiz.

    Uma linha mais elaborada (com pasta no meio ou '**') não conta: para o
    lado seguro, a pasta aparece como não coberta.
    """
    alvo = nome.casefold()
    for linha in linhas:
        if not linha or linha.startswith(("#", "!")):
            continue
        padrao = linha.strip("/")
        if padrao and "/" not in padrao and fnmatch.fnmatchcase(alvo, padrao.casefold()):
            return True
    return False


def _achados_gitignore(texto, pastas_raiz):
    """(arquivo, linha, descrição) das regras do .gitignore e das pastas `dados*`."""
    achados = []
    if texto is None:
        achados.append((".gitignore", 0, "não há .gitignore na raiz (ou não pôde ser lido)"))
        linhas = []
    else:
        linhas = [linha.rstrip() for linha in _linhas(texto)]
        presentes = set(linhas)
        for obrigatoria in LINHAS_GITIGNORE_OBRIGATORIAS:
            if obrigatoria not in presentes:
                achados.append((".gitignore", 0, f"falta a linha {obrigatoria}"))
        for numero, linha in enumerate(linhas, start=1):
            if linha.startswith("!") and linha not in _EXCECOES_GITIGNORE_PERMITIDAS:
                achados.append((
                    ".gitignore", numero,
                    f"exceção que pode devolver arquivo ao Git ({limpar_linha(linha, 60)})",
                ))
    for nome in pastas_raiz:
        if _normalizar(nome).startswith("dados") and not _pasta_ignorada(nome, linhas):
            achados.append((f"{nome}/", 0, "pasta com nome de dados fora do .gitignore"))
    return achados


# ------------------------------------------------------------
# A auditoria
# ------------------------------------------------------------

def auditar(raiz=None):
    """Audita o projeto em `raiz` (padrão: a pasta do projeto). Devolve um dict.

    Só lê; nunca muda, move nem apaga nada.
    """
    raiz = os.path.abspath(PASTA_PROJETO if raiz is None else raiz)
    raiz_real = os.path.realpath(raiz)
    pulados = {"atalho": 0, "grande": 0, "sem_permissao": 0}
    lidos = {"total": 0, "py": 0}
    incompleto = {"R1": False, "R2": False, "R3": False}
    achados, nao_verificado = [], []
    exemplos, bytes_lidos = 0, 0
    texto_gitignore = None

    def avisar(texto, regras):
        nao_verificado.append(texto)
        for regra in regras:
            incompleto[regra] = True

    arquivos, pastas_raiz = _coletar(raiz, raiz_real, pulados, avisar)
    for relativo in arquivos:
        python = _eh_python(relativo)
        afetadas = _regras_afetadas(relativo)
        try:
            dados = _ler_permitido(raiz, raiz_real, relativo)
        except _Pulado as pulo:
            pulados[pulo.motivo] += 1
            avisar(f"{_limpo(relativo)}: {_MOTIVOS_DO_PULO[pulo.motivo]}, não foi lido", afetadas)
            continue
        except OSError:
            pulados["sem_permissao"] += 1
            avisar(f"{_limpo(relativo)}: não consegui ler", afetadas)
            continue
        bytes_lidos += len(dados)
        if bytes_lidos > MAX_BYTES_TOTAL:
            avisar("passou do limite total de leitura: o resto não foi lido", ("R1", "R2"))
            break
        lidos["total"] += 1
        try:
            texto, utf8 = dados.decode("utf-8-sig"), True
        except UnicodeDecodeError:
            texto, utf8 = dados.decode("utf-8-sig", errors="replace"), False
        if python:
            lidos["py"] += 1
            if not utf8:
                avisar(f"{_limpo(relativo)}: não é UTF-8 (R1 não verificada)", ("R1",))
            else:
                try:
                    achados.extend(
                        ("R1", relativo, linha, descricao)
                        for linha, descricao in _achados_r1(texto)
                    )
                except _NaoAnalisado:
                    avisar(
                        f"{_limpo(relativo)}: não consegui montar a árvore do código "
                        "(R1 não verificada)",
                        ("R1",),
                    )
        encontrados, de_exemplo = _achados_r2(texto, python=python)
        exemplos += de_exemplo
        achados.extend(("R2", relativo, linha, descricao) for linha, descricao in encontrados)
        if relativo.casefold() == ".gitignore":
            texto_gitignore = texto

    try:
        achados.extend(
            ("R3", caminho, 0, "rastreado pelo Git e parece dado pessoal")
            for caminho in _ler_indice(raiz, raiz_real)
            if _parece_dado_pessoal(caminho)
        )
    except _IndiceIlegivel as erro:
        avisar(f"{erro.motivo}: não dá para saber o que está rastreado (R3)", ("R3",))
    except OSError:
        avisar("não consegui ler o .git/index: não dá para saber o que está rastreado (R3)",
               ("R3",))
    achados.extend(("R3",) + achado for achado in _achados_gitignore(texto_gitignore, pastas_raiz))

    achados.sort(key=lambda achado: (achado[0], achado[1].casefold(), achado[2], achado[3]))
    if len(nao_verificado) > MAX_NAO_VERIFICADO:
        sobra = len(nao_verificado) - MAX_NAO_VERIFICADO
        nao_verificado = nao_verificado[:MAX_NAO_VERIFICADO] + [f"e mais {sobra} item(ns)"]
    return {
        "origem": ORIGEM,
        "lidos": lidos,
        "pulados": pulados,
        "contagem": {
            regra: sum(1 for achado in achados if achado[0] == regra)
            for regra in ("R1", "R2", "R3")
        },
        "incompleto": incompleto,
        "exemplos_ignorados": exemplos,
        "achados": [
            {
                "regra": regra,
                "arquivo": _limpo(arquivo),
                "linha": linha,
                "descricao": limpar_linha(descricao, _MAX_DESCRICAO),
            }
            for regra, arquivo, linha, descricao in achados[:MAX_ACHADOS]
        ],
        "cortado": len(achados) > MAX_ACHADOS,
        "nao_verificado": nao_verificado,
    }


def auditar_codigo_json():
    """O que o portão executa: sem argumentos, sempre na pasta do projeto."""
    return json.dumps(auditar(), ensure_ascii=False, separators=(",", ":"))


# ------------------------------------------------------------
# Texto para a tela
# ------------------------------------------------------------

_TITULOS_REGRAS = (
    ("R1", "R1 execução dinâmica"),
    ("R2", "R2 formato de chave"),
    ("R3", "R3 dados pessoais e Git"),
)
_TEXTOS_PULADOS = (
    ("atalho", "atalho(s)"),
    ("grande", "grande(s) demais"),
    ("sem_permissao", "sem permissão"),
)


def _quantos(numero):
    if numero == 0:
        return "nenhum achado"
    return f"{numero} achado" if numero == 1 else f"{numero} achados"


def _texto_achado(achado):
    local = achado["arquivo"]
    if achado["linha"]:
        local = f"{local}:{achado['linha']}"
    return f"{local} — {achado['descricao']}"


def linhas_do_relatorio(relatorio):
    """Linhas de texto do relatório, para a tela (o main.py só as mostra)."""
    lidos, pulados = relatorio["lidos"], relatorio["pulados"]
    linhas = [
        f"Lidos: {lidos['total']} arquivos ({lidos['py']} .py). Nunca lidos: dados*, "
        "quantum_*, .env, .venv, biblioteca, avaliacoes e o resto do .git (só a lista do índice)."
    ]
    partes = [
        f"{pulados[chave]} {texto}" for chave, texto in _TEXTOS_PULADOS if pulados.get(chave)
    ]
    if partes:
        linhas.append("Pulados: " + ", ".join(partes) + ".")
    mostrados = 0
    for regra, titulo in _TITULOS_REGRAS:
        texto = f"{titulo}: {_quantos(relatorio['contagem'][regra])}"
        if regra == "R2" and relatorio["exemplos_ignorados"]:
            texto += (
                f" ({relatorio['exemplos_ignorados']} linha(s) com chave de exemplo "
                "ignorada(s))"
            )
        if relatorio["incompleto"][regra]:
            texto += ' — INCOMPLETO: veja "Não verificado"'
        linhas.append(texto)
        for achado in relatorio["achados"]:
            if achado["regra"] == regra and mostrados < MAX_ACHADOS_NA_TELA:
                linhas.append("  " + _texto_achado(achado))
                mostrados += 1
    restantes = sum(relatorio["contagem"].values()) - mostrados
    if restantes > 0:
        linhas.append(f"… e mais {restantes} achado(s); as contagens acima estão completas.")
    for item in relatorio["nao_verificado"]:
        linhas.append(f"Não verificado: {item}")
    linhas.append(
        "Limites: regras fixas só veem o que está escrito; nada foi corrigido "
        "(detalhes em docs/t20b_auditoria_codigo.md)."
    )
    return linhas


# A ferramenta que o main registra no portão (risco fixo: leitura).
FERRAMENTA_AUDITORIA_CODIGO = Ferramenta(
    nome=NOME_FERRAMENTA,
    risco=RISCO_LEITURA,
    executar=auditar_codigo_json,
)
REGISTRO_AUDITORIA_CODIGO = {NOME_FERRAMENTA: FERRAMENTA_AUDITORIA_CODIGO}
