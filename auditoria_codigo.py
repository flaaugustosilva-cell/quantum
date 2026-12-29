"""Auditoria do próprio código por regras fixas, sem modelo (T20b).

`auditar()` lê os arquivos do projeto como TEXTO, sem importar nem executar
nada, e procura quatro famílias de problemas (detalhes e limites em
docs/t20b_auditoria_codigo.md):

- R1, execução dinâmica (só `.py` e `.pyw`): eval, exec, compile,
  __import__, subprocess, os.system e afins. Usa a árvore do código (`ast`),
  como os testes do projeto: montar a árvore não executa nada, e um texto ou
  um comentário que só cita "eval" não conta;
- R2, formato de chave de API (todos os arquivos lidos). O valor encontrado
  nunca entra no resultado: só o arquivo, a linha e o tipo;
- R3, dados pessoais e o Git: caminho rastreado com nome de dado pessoal
  (lido do `.git/index`, sem subprocess), linhas de proteção do `.gitignore`
  e pastas `dados*` fora dele;
- R4, gravação em disco (item 11b2, só `.py` e `.pyw` da raiz e de `ferramentas/`):
  abrir arquivo para escrita, apagar, mover, copiar ou criar pasta só é aceito nos
  módulos da lista fechada `GRAVACAO_PERMITIDA` (o portão, a memória, as
  experiências, os registros de casos, a pesquisa web, a pasta `dados/`, o trecho
  `salvar_fatos` do `main.py` e os scripts de medição). Mesma técnica da R1 (árvore do código).

Regras de privacidade:
- só lê a lista fechada `LEITURA_PERMITIDA`; nunca lê nem lista nada de
  `dados/` ou de outra pasta `dados*`; nunca abre `quantum_memory*`,
  `quantum_facts*`, `quantum_auditoria*`, `quantum_experiencias*`,
  `quantum_casos*`, `.env*`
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
    # Etapa 02, 02.0: testes de integração externa (fora da suíte, só sob pedido).
    ("tests_externos", False, (".py", ".md"), ()),
    ("docs", True, (".md",), ()),
    ("ferramentas", False, (".ps1", ".py", ".pyw"), ()),
    ("referencias", True, (".md",), ()),
    ("universidade", True, (".py", ".pyw", ".md", ".ps1"), ()),
    # Q1 (12/12/2026): ponte do botão Q (JavaScript; a auditoria lê a configuração e os textos).
    ("ponte", True, (".md",), ("wrangler.toml",)),
    # Etapa 02.2 (17/12/2026): processo do guardião independente (só Python, sem subpastas).
    ("guardiao", False, (".py",), ()),
    # Repositório único (21/12/2026): a TEIA. Lida como o resto; a R1 dela é contada à parte (ver _PASTA_TEIA).
    ("teia", True, (".py", ".pyw", ".md", ".ps1", ".c", ".txt", ".log", ".jsonl"), ()),
    # App do celular (22/12/2026): código Java, que as regras R1 a R4 não leem; a auditoria lê os textos
    # e qualquer Python que um dia apareça ali.
    ("android", True, (".py", ".pyw", ".md"), ()),
)
# Pesquisa separada: experimentos que rodam só à mão ou no CI, com `subprocess` e `ctypes` de propósito.
# Os usos saem no relatório em contagem própria, na linha da R1. Em troca, a R1 acusa
# qualquer código do QUANTUM que importe um módulo da TEIA. Ligar os dois é decisão do Flavio, numa tarefa.
_PASTA_TEIA = "teia"
_EXTENSOES_PYTHON = (".py", ".pyw")
# Regras que dependem do código lido (o que não foi lido deixa todas incompletas).
_REGRAS_DE_CODIGO = ("R1", "R2", "R4")
# Quando uma pasta inteira (ou o limite de leitura) deixa de ser lida, a R5 também fica incompleta.
_REGRAS_DE_PASTA = _REGRAS_DE_CODIGO + ("R5",)

# Segunda trava, depois da lista fechada: nunca lidos, em nenhuma pasta.
_PREFIXOS_PROIBIDOS = (
    "quantum_memory", "quantum_facts", "quantum_auditoria", "quantum_experiencias",
    "quantum_casos",
)
_PASTAS_PROIBIDAS = frozenset({"__pycache__", "avaliacoes", "biblioteca"})

# R4 (item 11b2): quem pode gravar em disco. Lista FECHADA, por nome de arquivo da raiz
# (ou de `ferramentas/`): `None` = o arquivo todo; um conjunto = só dentro dessas funções
# de nível de módulo. Um módulo novo que grave em disco aparece como achado até o Flavio
# decidir, numa tarefa, incluí-lo aqui e nomeá-lo no PROJETO.md ("Gravações em disco
# aceitas"). Governa o sistema: ampliar esta lista é ampliar o que o QUANTUM pode fazer.
GRAVACAO_PERMITIDA = {
    "autorizacao.py": None,        # o portão: auditoria em dados/ (só acréscimo)
    "memory.py": None,             # memória da conversa em dados/ (só acréscimo)
    "experiencias.py": None,       # experiências em dados/ (acréscimo, depois do "sim")
    "registro_casos.py": frozenset({"registrar_evento"}),  # metadados de casos em dados/ (acréscimo)
    "registro_rotas.py": frozenset({"registrar_evento"}),  # rótulos de rota C1 (acréscimo)
    "registro_medidas.py": frozenset({"registrar_medida"}),  # só números de tempo e tokens (acréscimo)
    "registro_pedidos.py": frozenset({"_gravar"}),  # frases digitadas, para a TEIA; só se o Flavio ligar
    "web_search.py": None,         # última resposta bruta da Tavily em dados/
    "notas.py": frozenset({"_criar_exclusivo", "_apagar_se_igual"}),  # T29: criar/apagar nota em notas/
    "caminhos_dados.py": None,     # só cria a pasta dados/
    "main.py": frozenset({"salvar_fatos"}),  # fatos em dados/ (com cópia .bak)
    # Scripts de medição que o Flavio roda à mão: gravam só o relatório em avaliacoes/.
    "avaliar_planejador.py": None,
    "avaliar_roteiro.py": None,
    "avaliar_t21.py": None,
    "avaliar_verificador.py": None,
    # U1 (12/12/2026): ferramenta de DESENVOLVIMENTO, rodada à mão ou pelo CI, nunca pelo QUANTUM em
    # execução. Grava só em universidade/ (espelho do app) e numa pasta de exportação vazia.
    "ferramentas/espelho_universidade.py": frozenset({
        "importar", "exportar", "declarar_pendentes", "_gravar_registro",
    }),
    # P6 (20/12/2026, cartão do Flavio "Só leitura por agora"): o Flavio roda à mão para LER a cópia central.
    # Grava só a chave do PC e o endereço da ponte em dados/conta/; o conteúdo dos estudos nunca vai ao disco.
    "ferramentas/conta_pc.py": frozenset({"carregar_aparelho", "gravar_ponte"}),
}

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


def _eh_da_teia(relativo):
    return relativo.replace("\\", "/").split("/")[0].casefold() == _PASTA_TEIA


def _nomes_importaveis(relativo, base):
    """Pastas e módulo de `relativo` abaixo de `base`: os nomes que um import poderia usar."""
    partes = relativo[len(base):].strip("/").split("/")
    return {parte.rsplit(".", 1)[0] if n == len(partes) - 1 else parte for n, parte in enumerate(partes)}


def _modulos_da_teia(arquivos):
    """Nomes que importariam código da TEIA: a pasta e cada módulo ou subpasta dela."""
    nomes = {_PASTA_TEIA}
    for relativo in arquivos:
        if _eh_python(relativo) and _eh_da_teia(relativo):
            nomes |= _nomes_importaveis(relativo, _PASTA_TEIA)
    return frozenset(nomes)


def _modulos_proprios(relativo, arquivos):
    """Nomes que, para este arquivo, resolvem no próprio QUANTUM: a raiz e a pasta dele, só no 1º nível."""
    pasta = relativo.rsplit("/", 1)[0] + "/" if "/" in relativo else ""
    proprios = set()
    for outro in arquivos:
        if not _eh_python(outro) or _eh_da_teia(outro):
            continue
        for base in {"", pasta}:
            if outro.startswith(base):
                proprios.add(outro[len(base):].split("/")[0].removesuffix(".py").removesuffix(".pyw"))
    return proprios


def _no_escopo_r4(relativo):
    """A R4 olha os `.py`/`.pyw` da raiz e de `ferramentas/` (não os testes)."""
    partes = relativo.replace("\\", "/").split("/")
    return _eh_python(relativo) and (len(partes) == 1 or partes == ["ferramentas", partes[-1]])


def _no_escopo_r5(relativo):
    """A R5 olha os `.ps1` da raiz e de `ferramentas/`."""
    partes = relativo.replace("\\", "/").split("/")
    return relativo.casefold().endswith(".ps1") and (
        len(partes) == 1 or partes == ["ferramentas", partes[-1]]
    )


def _regras_afetadas(relativo, eh_pasta=False):
    """Regras que ficam incompletas quando este caminho não é lido."""
    if eh_pasta:
        return _REGRAS_DE_PASTA
    if _eh_python(relativo):
        return _REGRAS_DE_CODIGO if _no_escopo_r4(relativo) else ("R1", "R2")
    return ("R2", "R5") if _no_escopo_r5(relativo) else ("R2",)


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
    if partes and partes[0]=="universidade" and any(p in ("notas", "node_modules") for p in partes):
        return True
    if partes and partes[0] == "notas":  # T29: só a pasta da raiz (textos pessoais)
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
            avisar(f"{_limpo(pasta)}/: atalho ou fora do projeto, não foi lida", _REGRAS_DE_PASTA)
            continue
        absoluto = os.path.join(raiz, *pasta.split("/")) if pasta else raiz
        try:
            itens = _listar(absoluto)
        except OSError:
            avisar(
                f"{_limpo(pasta or 'raiz')}: não consegui listar a pasta",
                _REGRAS_DE_PASTA if pasta else _REGRAS_DE_PASTA + ("R3",),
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
                       _regras_afetadas(relativo))
                continue
            if eh_pasta:
                if not pasta:
                    if nome_normal in regras:
                        pendentes.append((relativo, regras[nome_normal], 1))
                    else:
                        avisar(f"{_limpo(nome)}/: pasta fora da lista fechada, não foi lida",
                               _REGRAS_DE_PASTA)
                elif recursivo and profundidade < MAX_PROFUNDIDADE:
                    pendentes.append((relativo, regra, profundidade + 1))
                elif subpasta:
                    avisar(f"{_limpo(relativo)}/: subpasta fora da lista fechada, não foi lida",
                           _REGRAS_DE_PASTA)
                continue
            if candidato:
                if len(arquivos) >= MAX_ARQUIVOS:
                    avisar(f"mais de {MAX_ARQUIVOS} arquivos: o resto não foi lido",
                           _REGRAS_DE_PASTA)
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
    "ctypes", "_ctypes", "multiprocessing", "pickle", "marshal", "shelve", "webbrowser",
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
    "getattr", "builtins", "__builtins__", "vars", "__dict__", "__globals__", "modules",
    "__getattribute__", "attrgetter", "getattr_static",
})

# Nomes que, pegos de OUTRO módulo, entregam o `ctypes` de uma exceção fechada sem import nenhum:
# `barra_janela.ctypes`, `barra_janela.wintypes` e `botoes_tela._bibliotecas()`.
_NOMES_EMPRESTADOS = frozenset({"ctypes", "wintypes", "_bibliotecas"})

# O mesmo vale para o `multiprocessing.connection` do canal do guardião. O nome é comum ("Connection" de HTTP), então
# como texto só conta em `getattr` e sobre `__dict__`, `__globals__` ou `vars(...)`.
_CONEXAO = "connection"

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
        | _NOMES_EMPRESTADOS | {_CONEXAO}
    ))
    + r")\b|\bimport[\s\\]*\*"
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
    return isinstance(no, ast.Attribute) and no.attr == "modules" and _modulo_de(no.value, apelidos) == "sys"


def _modulo_emprestado(no):
    """O `os`, `sys`, `builtins`... que OUTRO módulo importou: `main.os`, `getattr(main, "os")`, `vars(main)["os"]`."""
    nome, argumentos = None, []
    if isinstance(no, ast.Attribute):
        nome = no.attr
    elif isinstance(no, ast.Subscript) and _eh_espaco_de_nomes(no.value):
        nome = _texto_constante(no.slice)
    elif isinstance(no, ast.Call):
        while isinstance(no.func, ast.Call):
            no = no.func                                   # attrgetter("os")(main)
        funcao = _nome_da_funcao(no)
        if funcao in ("getattr", "getattr_static"):
            argumentos = no.args[1:2]                      # o 3º é o valor padrão, não um nome
        elif funcao in ("__getattribute__", "attrgetter"):
            argumentos = no.args
        elif (funcao in ("get", "pop", "setdefault", "__getitem__") and isinstance(no.func, ast.Attribute)
              and _eh_espaco_de_nomes(no.func.value)):
            argumentos = no.args[:1]
        nome = next((t for t in map(_texto_constante, argumentos) if t in _APELIDOS_PADRAO), None)
    return _APELIDOS_PADRAO.get(nome)


def _nome_da_funcao(chamada):
    """`f` em `f(...)` e em `x.f(...)`."""
    funcao = chamada.func
    return funcao.id if isinstance(funcao, ast.Name) else funcao.attr if isinstance(funcao, ast.Attribute) else ""


# Chave de `apelidos` que desliga o módulo emprestado: é a leitura de antes, que roda junto com a nova.
_SEM_EMPRESTIMO = ""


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
    return None if _SEM_EMPRESTIMO in apelidos else _modulo_emprestado(no)


# A mesma forma que o Python procura nas duas primeiras linhas (PEP 263).
_DECLARACAO_DE_CODIFICACAO = re.compile(r"^[ \t\f]*#.*?coding[:=][ \t]*([-_.a-zA-Z0-9]+)")


def _codificacao_estranha(texto):
    """(linha, nome) da codificação declarada que não é UTF-8, ou None.

    A auditoria lê UTF-8 e o Python obedece a declaração: em `raw_unicode_escape` ou `utf-7`, um comentário vira
    código. Olha as duas primeiras linhas (o `\\r` sozinho também quebra linha), mesmo quando a primeira é código:
    na dúvida, recusa."""
    for linha, conteudo in enumerate(re.split(r"\r\n|\r|\n", texto, maxsplit=2)[:2], 1):
        declarada = _DECLARACAO_DE_CODIFICACAO.match(conteudo)
        if declarada:
            nome = declarada.group(1).lower().replace("_", "-")     # como o Python compara
            if nome not in ("utf-8", "utf8") and not nome.startswith("utf-8-"):
                return linha, declarada.group(1)[:30]
    return None


def _arvore(texto):
    """A árvore do código (montar a árvore não executa nada). Levanta _NaoAnalisado."""
    if _codificacao_estranha(texto):
        raise _NaoAnalisado()      # a árvore do texto em UTF-8 não seria a do código que o Python roda
    try:
        with warnings.catch_warnings():
            # Avisos do analisador (ex.: escape inválido) não são assunto da R1
            # nem da R4 e não podem sujar a tela.
            warnings.simplefilter("ignore")
            return ast.parse(texto)
    except (SyntaxError, ValueError, RecursionError, MemoryError, OverflowError):
        raise _NaoAnalisado() from None


def _nos_da_arvore(texto, memoria=None):
    """Todos os nós da árvore do código. Levanta _NaoAnalisado se não der.

    `memoria` (um dict) guarda a árvore e os nós do arquivo para a R1 e a R4 não
    montarem a mesma árvore duas vezes."""
    if memoria is None:
        return list(ast.walk(_arvore(texto)))
    if "nos" not in memoria:
        memoria["arvore"] = _arvore(texto)
        memoria["nos"] = list(ast.walk(memoria["arvore"]))
    return memoria["nos"]


def _apelidos_dos_nos(nos, modulos_vigiados=frozenset(), emprestado=True):
    """Nome usado no código -> módulo (imports com `as`, atribuições como `x = os` e,
    para os `modulos_vigiados`, o próprio nome do módulo importado)."""
    apelidos = dict(_APELIDOS_PADRAO)
    if not emprestado:
        apelidos[_SEM_EMPRESTIMO] = True
    # Primeiro os imports (eles também criam os apelidos).
    for no in nos:
        if isinstance(no, ast.Import):
            for alias in no.names:
                if alias.asname:
                    apelidos[alias.asname] = alias.name
                elif alias.name.split(".")[0] in modulos_vigiados:
                    apelidos[alias.name.split(".")[0]] = alias.name.split(".")[0]
    # `from main import os as o`: o `os` de outro módulo com outro nome.
    for no in nos:
        if emprestado and isinstance(no, ast.ImportFrom):     # `os` e `asyncio` também importam `sys`
            for alias in no.names:
                if alias.asname and alias.name in _APELIDOS_PADRAO:
                    apelidos[alias.asname] = _APELIDOS_PADRAO[alias.name]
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
    return apelidos


def _achados_de_importacao(nos, modulo_proibido, proibido_no_modulo, modulos_com_funcoes):
    """(linha, descrição) dos imports que trazem o que a regra proíbe."""
    achados = set()
    for no in nos:
        if isinstance(no, ast.Import):
            for alias in no.names:
                if modulo_proibido(alias.name):
                    achados.add((no.lineno, f"importa {alias.name}"))
        elif isinstance(no, ast.ImportFrom) and no.level == 0:
            modulo = no.module or ""
            if modulo_proibido(modulo):
                achados.add((no.lineno, f"importa {modulo}"))
                continue
            for alias in no.names:
                if alias.name == "*" and modulo in modulos_com_funcoes:
                    achados.add((no.lineno, f"importa tudo de {modulo}"))
                elif proibido_no_modulo(modulo, alias.name):
                    achados.add((no.lineno, f"importa {modulo}.{alias.name}"))
    return achados


def _achados_de_uso(nos, apelidos, modulo_proibido, proibido_no_modulo, nomes_soltos):
    """(linha, descrição) dos usos do que a regra proíbe, nas formas diretas e nas
    escondidas (`getattr`, `vars(os)[...]`, `os.__dict__[...]`, `sys.modules[...]`)."""
    achados = set()
    for no in nos:
        if isinstance(no, ast.Name):
            if isinstance(no.ctx, ast.Load) and no.id in nomes_soltos:
                achados.add((no.lineno, f"usa {no.id}"))
        elif isinstance(no, ast.Attribute):
            modulo = _modulo_de(no.value, apelidos)
            if modulo is not None and proibido_no_modulo(modulo, no.attr):
                achados.add((no.lineno, f"usa {modulo}.{no.attr}"))
            elif no.attr == "startfile" and proibido_no_modulo("os", "startfile"):
                achados.add((no.lineno, "usa startfile por outro nome"))     # abrir_estudar.os.startfile(...)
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
            if nome is not None and modulo is not None and proibido_no_modulo(modulo, nome):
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
                if modulo is not None and nome is not None and proibido_no_modulo(modulo, nome):
                    achados.add((no.lineno, f"usa getattr({modulo}, {nome!r})"))
        if isinstance(no, (ast.Subscript, ast.Call)):
            # sys.modules["subprocess"] e sys.modules.get("subprocess")
            modulo = _modulo_de(no, apelidos)
            if modulo is not None and modulo_proibido(modulo):
                achados.add((no.lineno, f"usa sys.modules[{modulo!r}]"))
    return achados


# Exceção FECHADA (Etapa 02.2c, 19/12/2026; desenho 3.1 e 3.4 aprovado pelo Flavio): o canal local do guardião
# usa `multiprocessing.connection` (pipe nomeado no Windows). Vale só nestes arquivos e só se TODO import de
# multiprocessing for exatamente `from multiprocessing import connection` e o arquivo não chamar `.recv(` nem
# `.send(` (que desserializam pickle): só `recv_bytes`/`send_bytes`. Qualquer outro uso continua achado da R1.
_CONEXAO_LOCAL_PERMITIDA = frozenset({"guardiao/servidor.py", "tests/test_022c_servidor.py",
                                      "porta_guardiao.py", "tests/test_022d_porta_guardiao.py",
                                      "tests/test_022e_aprovacao.py"})


# Exceção FECHADA (Etapa 02.3, P9, 20/12/2026; desenho aprovado pelo Flavio): `ctypes` só em `guardiao/dacl.py`, só
# `import ctypes` e `from ctypes import wintypes`, só `WinDLL("advapi32"|"kernel32")` e só as funções da lista
# abaixo (leitura de SID/dono, DACL do pipe do guardião e processo do outro lado do pipe). Nada de CDLL, cast, memmove, pythonapi, callbacks.
# P12 (21/12/2026; desenho aprovado pelo Flavio): `entrada_tela.py` também, mas só `WinDLL("user32")` e só as
# funções de mouse, teclado e leitura da janela em frente da sua lista (nada de gancho de teclado nem SendInput).
# 22b (22/12/2026; "sim" do Flavio): `entrada_tela.py` também lê o programa dono da janela. `kernel32` só com as três
# funções da lista, e `OpenProcess` só chamado direto, com o acesso 0x1000 (consulta limitada) escrito no código.
_CTYPES_FUNCOES_WINDOWS = frozenset({
    "LookupAccountNameW", "ConvertSidToStringSidW", "GetSecurityInfo",
    "ConvertStringSecurityDescriptorToSecurityDescriptorW", "LocalFree",
    "GetSecurityDescriptorDacl", "CreateFileW", "SetSecurityInfo", "CloseHandle", "GetNamedPipeServerProcessId",
})
_CTYPES_FUNCOES_ENTRADA = frozenset({
    "GetForegroundWindow", "GetWindowTextW", "GetClientRect", "ClientToScreen", "GetAsyncKeyState", "SetCursorPos",
    "mouse_event", "VkKeyScanW", "keybd_event", "SetProcessDPIAware",
    "GetWindowThreadProcessId", "GetClassNameW",
    # Etapa 3 da tela (24/12/2026): letras com acento e quais janelas a escolhida abriu.
    "SendInput", "GetTopWindow", "GetWindow", "IsWindowVisible", "WindowFromPoint", "GetAncestor",
})
_CTYPES_FUNCOES_PROCESSO = frozenset({"OpenProcess", "QueryFullProcessImageNameW", "CloseHandle"})
# Etapa 1 da tela (24/12/2026): `botoes_tela.py` só LÊ os nomes dos botões. As funções da mesma biblioteca que apertam,
# escrevem ou mudam o foco (`InvokePattern_Invoke`, `ValuePattern_SetValue`, `UiaSetFocus`...) ficam fora de propósito.
# 25/12/2026: saber se HÁ texto selecionado no campo em foco (digitar por cima apagaria). `TextRange_GetText`, que leria o texto, fica fora.
_CTYPES_FUNCOES_NOMES = frozenset({
    "UiaNodeFromHandle", "UiaFind", "UiaNodeFromFocus", "UiaNodeRelease",
    "UiaHUiaNodeFromVariant", "UiaGetPatternProvider", "TextPattern_GetSelection", "UiaHTextRangeFromVariant", "TextRange_CompareEndpoints",
    "UiaTextRangeRelease", "UiaPatternRelease",
})
_CTYPES_FUNCOES_TABELA = frozenset({
    "SafeArrayGetDim", "SafeArrayGetUBound", "SafeArrayGetElement", "SafeArrayDestroy", "VariantClear", "SysFreeString",
})
# Botões do guardião (24/12/2026; pedido do Flavio): `guardiao/janela_windows.py` cria, desenha e lê a própria janela.
# A lista não tem nada que aperte tecla ou mouse, leia o teclado ou ponha gancho. Que `SetWindowPos`, `ShowWindow` e
# `DestroyWindow` só recebam a própria janela quem confere é `tests/test_022h_botoes.py`.
_CTYPES_FUNCOES_JANELA = frozenset({
    "SetProcessDPIAware", "GetSystemMetrics", "CreateWindowExW", "DestroyWindow", "IsWindow", "IsIconic", "ShowWindow",
    "SetWindowPos", "GetWindowRect", "GetClientRect", "ClientToScreen", "WindowFromPoint", "SetTimer", "GetMessageW",
    "DispatchMessageW", "GetCurrentInputMessageSource", "BeginPaint", "EndPaint", "GetDC", "ReleaseDC",
    "FillRect", "DrawTextW", "MessageBeep", "FlashWindow",
})
_CTYPES_FUNCOES_DESENHO = frozenset({
    "GetDeviceCaps", "CreateFontW", "CreateSolidBrush", "CreateCompatibleDC", "CreateCompatibleBitmap", "SelectObject",
    "DeleteObject", "DeleteDC", "BitBlt", "SetTextColor", "SetBkMode", "TextOutW", "GetTextExtentPoint32W",
})
_ACESSO_CONSULTA_LIMITADA = 0x1000
# arquivo -> {biblioteca: funções permitidas}
_CTYPES_PERMITIDO = {
    "guardiao/dacl.py": {"advapi32": _CTYPES_FUNCOES_WINDOWS, "kernel32": _CTYPES_FUNCOES_WINDOWS},
    "entrada_tela.py": {"user32": _CTYPES_FUNCOES_ENTRADA, "kernel32": _CTYPES_FUNCOES_PROCESSO},
    "botoes_tela.py": {"uiautomationcore": _CTYPES_FUNCOES_NOMES, "oleaut32": _CTYPES_FUNCOES_TABELA,
                       "kernel32": frozenset({"lstrcpynW"})},
    "guardiao/janela_windows.py": {"user32": _CTYPES_FUNCOES_JANELA, "gdi32": _CTYPES_FUNCOES_DESENHO,
                                   "kernel32": frozenset({"GetTickCount"})},     # a idade de um clique que ficou na fila
}
# `addressof` só dá o endereço de um buffer nosso; ler um endereço qualquer (`string_at`, `from_address`) segue proibido.
_CTYPES_LE_ENDERECO = frozenset({"from_address", "from_buffer", "from_buffer_copy", "from_param", "in_dll"})
_CTYPES_ATRIBUTOS_EXTRAS = {"botoes_tela.py": frozenset({"addressof"})}
_CTYPES_ATRIBUTOS = frozenset({"WinDLL", "byref", "c_void_p", "create_string_buffer", "create_unicode_buffer",
                               "sizeof"})
_WINTYPES_ATRIBUTOS = frozenset({"DWORD", "HANDLE", "LPWSTR", "BOOL", "ULONG", "RECT", "POINT", "MSG", "SIZE"})


# Exceção FECHADA (26/12/2026; sim do Flavio ao botão "Estudar"): `os.startfile` só em `abrir_estudar.py`, que precisa
# ser exatamente isto (fora o texto de abertura): o Chrome num endereço fixo, sem argumento e sem mais nada no arquivo.
_ABRIR_ESTUDAR = """
import os
def abrir():
    \"\"\"True se o Windows aceitou abrir. Sem o Chrome, nada abre.\"\"\"
    try:
        os.startfile(r"C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe", "open",
                     "--profile-directory=Default --app=https://flaaugustosilva-cell.github.io/universidade-pessoal-app/")
        return True
    except (AttributeError, OSError):
        return False
"""


def _so_abre_o_estudar(texto):
    """True só se o código do arquivo é o de `_ABRIR_ESTUDAR`, sem uma vírgula a mais."""
    if _codificacao_estranha(texto):
        return False
    arvore = _arvore(texto)
    if ast.get_docstring(arvore) is not None:
        arvore.body = arvore.body[1:]
    return ast.dump(arvore) == ast.dump(_arvore(_ABRIR_ESTUDAR))


# Exceção FECHADA (29/12/2026; "sim" do Flavio para tirar a faixa branca): `barra_janela.py` pinta a barra de título
# de uma janela do próprio programa. Uma biblioteca (`dwmapi`), uma função (`DwmSetWindowAttribute`) e três atributos
# de cor. O arquivo precisa ser exatamente isto, fora o texto de abertura.
_BARRA_JANELA = """
import ctypes
from ctypes import wintypes


def pintar(janela, fundo, texto, escura):
    \"\"\"Pinta a barra de título de uma janela do Tk. Devolve False se o Windows recusar algum dos três ajustes.\"\"\"
    try:
        dwmapi = ctypes.WinDLL("dwmapi")
        alca = wintypes.HWND(int(janela.wm_frame(), 16))
        feito = True
        # 20: botões claros ou escuros; 35: cor da barra; 36: cor do título. A cor vai como 0x00BBGGRR.
        for atributo, valor in ((20, int(escura)), (35, int(fundo[5:7] + fundo[3:5] + fundo[1:3], 16)),
                                (36, int(texto[5:7] + texto[3:5] + texto[1:3], 16))):
            numero = wintypes.DWORD(valor)
            resposta = dwmapi.DwmSetWindowAttribute(alca, atributo, ctypes.byref(numero), ctypes.sizeof(numero))
            feito = resposta == 0 and feito
        return feito
    except (AttributeError, OSError, ValueError):
        return False
"""


def _so_pinta_barra(texto):
    """True só se o código do arquivo é o de `_BARRA_JANELA`, sem uma vírgula a mais."""
    if _codificacao_estranha(texto):
        return False
    arvore = _arvore(texto)
    if ast.get_docstring(arvore) is not None:
        arvore.body = arvore.body[1:]
    return ast.dump(arvore) == ast.dump(_arvore(_BARRA_JANELA))


def _so_ctypes_estreito(texto, memoria, relativo):
    """True só se o arquivo usa `ctypes` do jeito estreito permitido (ver _CTYPES_PERMITIDO).

    Os nomes `ctypes`, `wintypes`, `advapi32` e `kernel32` só podem aparecer: como `nome.atributo` da lista; no
    `return` da função `_bibliotecas`; como alvo de `nome = ctypes.WinDLL("advapi32"|"kernel32")`; e como alvo da
    tupla `... = _bibliotecas()`. Nada de apelido, getattr/setattr/vars/globals, `__dict__` nem atributo sobre a
    chamada de WinDLL."""
    nos = _nos_da_arvore(texto, memoria)
    pais = {id(filho): pai for pai in nos for filho in ast.iter_child_nodes(pai)}
    bibliotecas = _CTYPES_PERMITIDO.get(relativo)
    if not bibliotecas:
        return False
    permitidos = {"ctypes": _CTYPES_ATRIBUTOS | _CTYPES_ATRIBUTOS_EXTRAS.get(relativo, frozenset()), "wintypes": _WINTYPES_ATRIBUTOS, **bibliotecas}
    # `_bibliotecas()` só como `<os mesmos nomes do return, na mesma ordem> = _bibliotecas()`: senão a biblioteca
    # escaparia num nome que esta regra não vigia (`k = _bibliotecas()[3]`; revisão da 22b, 22/12/2026).
    definicoes = [no for no in nos if isinstance(no, ast.FunctionDef) and no.name == "_bibliotecas"]
    retornos = [no for d in definicoes for no in ast.walk(d) if isinstance(no, ast.Return)]
    if len(definicoes) > 1 or len(retornos) != len(definicoes) or any(
            not isinstance(r.value, ast.Tuple) or not all(isinstance(e, ast.Name) for e in r.value.elts)
            for r in retornos):
        return False
    nomes_devolvidos = [e.id for r in retornos for e in r.value.elts]

    def dentro_de(no, nome):
        while id(no) in pais:
            no = pais[id(no)]
            if isinstance(no, ast.FunctionDef):
                return no.name == nome
        return False

    def e_windll(no):
        return isinstance(no, ast.Call) and isinstance(no.func, ast.Attribute) and no.func.attr == "WinDLL" \
            and isinstance(no.func.value, ast.Name) and no.func.value.id == "ctypes"

    for no in nos:
        if isinstance(no, ast.Import):
            for a in no.names:
                if a.name.split(".")[0] == "ctypes" and (a.name != "ctypes" or a.asname):
                    return False
        elif isinstance(no, ast.ImportFrom) and (no.module or "").split(".")[0] == "ctypes":
            if no.level != 0 or no.module != "ctypes" or [(a.name, a.asname) for a in no.names] != [("wintypes", None)]:
                return False
        elif isinstance(no, ast.Name) and no.id in ("getattr", "setattr", "delattr", "vars", "globals", "locals",
                                                     "eval", "exec", "__import__"):
            return False
        elif isinstance(no, ast.Attribute) and (
                no.attr in ("__dict__", "__class__", "__getattribute__", "_bibliotecas") or no.attr in _CTYPES_LE_ENDERECO):
            return False
        elif isinstance(no, ast.Name) and no.id == "_bibliotecas":
            chamada = pais.get(id(no))
            atribuicao = pais.get(id(chamada))
            if not (isinstance(chamada, ast.Call) and chamada.func is no and not chamada.args and not chamada.keywords
                    and isinstance(atribuicao, ast.Assign) and len(atribuicao.targets) == 1
                    and isinstance(atribuicao.targets[0], ast.Tuple)
                    and all(isinstance(e, ast.Name) for e in atribuicao.targets[0].elts)
                    and [e.id for e in atribuicao.targets[0].elts] == nomes_devolvidos):
                return False
        elif isinstance(no, ast.Attribute) and no.attr == "OpenProcess":
            # Guardar a função numa variável ou pedir outro acesso (ler, escrever, encerrar) não passa.
            chamada = pais.get(id(no))
            if not (isinstance(chamada, ast.Call) and chamada.func is no and len(chamada.args) == 3
                    and not chamada.keywords and isinstance(chamada.args[0], ast.Constant)
                    and type(chamada.args[0].value) is int and chamada.args[0].value == _ACESSO_CONSULTA_LIMITADA
                    and isinstance(no.value, ast.Name) and no.value.id == "kernel32"):
                return False
        elif isinstance(no, ast.Attribute) and no.attr == "WinDLL":
            chamada = pais.get(id(no))
            atribuicao = pais.get(id(chamada))
            if not (e_windll(chamada) and len(chamada.args) == 1 and isinstance(chamada.args[0], ast.Constant)
                    and chamada.args[0].value in bibliotecas and isinstance(atribuicao, ast.Assign)
                    and atribuicao.value is chamada and len(atribuicao.targets) == 1
                    and isinstance(atribuicao.targets[0], ast.Name)
                    and atribuicao.targets[0].id == chamada.args[0].value):
                return False
        elif isinstance(no, ast.Name) and no.id in permitidos:
            pai = pais.get(id(no))
            if isinstance(no.ctx, ast.Load):
                if isinstance(pai, ast.Attribute) and pai.value is no:
                    if pai.attr not in permitidos[no.id]:
                        return False
                elif not (isinstance(pai, ast.Tuple) and isinstance(pais.get(id(pai)), ast.Return)
                          and dentro_de(pai, "_bibliotecas")):
                    return False
            else:
                avo = pais.get(id(pai))
                if isinstance(pai, ast.Assign) and e_windll(pai.value) and no.id in bibliotecas:
                    continue
                if not (isinstance(pai, ast.Tuple) and isinstance(avo, ast.Assign) and isinstance(avo.value, ast.Call)
                        and isinstance(avo.value.func, ast.Name) and avo.value.func.id == "_bibliotecas"):
                    return False
        elif isinstance(no, ast.arg) and no.arg in permitidos:
            return False
    return True


_CONEXAO_ATRIBUTOS = frozenset({"Listener", "Client", "deliver_challenge", "answer_challenge",
                                "AuthenticationError", "families"})
_CONEXAO_PROIBIDOS = frozenset({"recv", "send", "ConnectionWrapper", "_ForkingPickler", "reduction", "Pipe",
                                "XmlListener", "XmlClient"})


def _so_conexao_local(texto, memoria=None):
    """True só se o arquivo usa `multiprocessing.connection` do jeito estreito permitido."""
    nos = _nos_da_arvore(texto, memoria)
    nomes_conexao = set()
    for no in nos:
        if isinstance(no, ast.Import) and any(a.name.split(".")[0] == "multiprocessing" for a in no.names):
            return False
        if isinstance(no, ast.ImportFrom) and (no.module or "").split(".")[0] == "multiprocessing":
            if no.level != 0 or no.module != "multiprocessing" or [a.name for a in no.names] != ["connection"]:
                return False
            nomes_conexao.add(no.names[0].asname or "connection")
    for no in nos:
        if isinstance(no, ast.Attribute):
            if no.attr in _CONEXAO_PROIBIDOS:
                return False   # inclui referência sem chamar (f = c.recv)
            if isinstance(no.value, ast.Name) and no.value.id in nomes_conexao and no.attr not in _CONEXAO_ATRIBUTOS:
                return False
        elif isinstance(no, ast.Name) and no.id in nomes_conexao and not isinstance(no.ctx, ast.Load):
            return False   # não pode ser trocado por outra coisa
    # O módulo só pode aparecer como `connection.<atributo permitido>`.
    pais = {id(filho): pai for pai in nos for filho in ast.iter_child_nodes(pai)}
    for no in nos:
        if isinstance(no, ast.Name) and no.id in nomes_conexao:
            pai = pais.get(id(no))
            if not (isinstance(pai, ast.Attribute) and pai.value is no):
                return False
    return True


def _eh_espaco_de_nomes(no):
    """`m.__dict__`, `f.__globals__` ou `vars(m)`."""
    if isinstance(no, ast.Attribute):
        return no.attr in ("__dict__", "__globals__")
    return isinstance(no, ast.Call) and isinstance(no.func, ast.Name) and no.func.id == "vars"


def _achados_de_emprestimo(nos):
    """(linha, descrição) de `ctypes`, `wintypes`, `_bibliotecas` ou `connection` alcançados por outro módulo."""
    # Quem usa `ctypes` por exceção fechada: um `import *` dele pode trazer o nome sem escrevê-lo.
    com_ctypes = {arquivo.rsplit("/", 1)[-1].removesuffix(".py") for arquivo in _CTYPES_PERMITIDO} | {"barra_janela"}
    com_conexao = {arquivo.rsplit("/", 1)[-1].removesuffix(".py") for arquivo in _CONEXAO_LOCAL_PERMITIDA}
    achados = set()

    def por_texto(no, nomes):
        for nome in map(_texto_constante, nomes):
            if nome in _NOMES_EMPRESTADOS:
                achados.add((no.lineno, f"usa {nome} por outro nome"))

    for no in nos:
        # `connection`: atributo, `from x import`, `import *`, `match` e o texto sobre um espaço de nomes.
        texto = None
        if isinstance(no, ast.Attribute) and no.attr == _CONEXAO:
            achados.add((no.lineno, f"usa {_CONEXAO} por outro nome"))
        elif isinstance(no, ast.MatchClass) and _CONEXAO in no.kwd_attrs:
            achados.add((no.lineno, f"usa {_CONEXAO} por outro nome"))
        elif isinstance(no, ast.ImportFrom) and not (no.level == 0 and no.module == "multiprocessing"):
            modulo = (no.module or "").rsplit(".", 1)[-1]
            for alias in no.names:
                if alias.name == _CONEXAO:
                    achados.add((no.lineno, f"importa {_CONEXAO} por outro nome"))
                elif alias.name == "*" and modulo in com_conexao:
                    achados.add((no.lineno, f"importa tudo de {modulo}"))
        elif isinstance(no, ast.Subscript) and _eh_espaco_de_nomes(no.value):
            texto = _texto_constante(no.slice)
        elif isinstance(no, ast.Match) and _eh_espaco_de_nomes(no.subject):
            chaves = [chave for caso in no.cases for parte in ast.walk(caso.pattern)
                      if isinstance(parte, ast.MatchMapping) for chave in parte.keys]
            texto = next((c for c in map(_texto_constante, chaves) if c == _CONEXAO), None)
        elif isinstance(no, ast.Call):
            funcao = no.func.id if isinstance(no.func, ast.Name) else (
                no.func.attr if isinstance(no.func, ast.Attribute) else "")
            if funcao in ("getattr", "__getattribute__", "attrgetter", "getattr_static"):
                texto = next((t for t in map(_texto_constante, no.args) if t == _CONEXAO), None)
            elif (funcao in ("get", "pop", "setdefault", "__getitem__") and no.args
                  and isinstance(no.func, ast.Attribute) and _eh_espaco_de_nomes(no.func.value)):
                texto = _texto_constante(no.args[0])
        if texto == _CONEXAO:
            achados.add((no.lineno, f"usa {_CONEXAO} por outro nome"))

        if isinstance(no, ast.Attribute):
            if no.attr in _NOMES_EMPRESTADOS:
                achados.add((no.lineno, f"usa {no.attr} por outro nome"))
        elif isinstance(no, ast.ImportFrom):
            modulo = (no.module or "").rsplit(".", 1)[-1]
            if no.level == 0 and (no.module or "").split(".")[0] == "ctypes":
                continue      # o import do próprio `ctypes` já é achado (e é o que as exceções liberam)
            for alias in no.names:
                if alias.name in _NOMES_EMPRESTADOS:
                    achados.add((no.lineno, f"importa {alias.name} por outro nome"))
                elif alias.name == "*" and modulo in com_ctypes:
                    achados.add((no.lineno, f"importa tudo de {modulo}"))
        elif isinstance(no, ast.Subscript):
            por_texto(no, [no.slice])          # __globals__["ctypes"], vars(m)["ctypes"], d["ctypes"]
        elif isinstance(no, ast.MatchClass):
            for nome in set(no.kwd_attrs) & _NOMES_EMPRESTADOS:
                achados.add((no.lineno, f"usa {nome} por outro nome"))
        elif isinstance(no, ast.Call):
            funcao = no.func.id if isinstance(no.func, ast.Name) else no.func.attr if isinstance(no.func, ast.Attribute) else ""
            # `_bibliotecas` só nas chamadas que devolvem o valor: os testes usam `patch.object(x, "_bibliotecas")`.
            pega = funcao in ("getattr", "get", "__getattribute__")
            por_texto(no, [a for a in no.args if pega or _texto_constante(a) != "_bibliotecas"])
    return achados


def _somar_leituras(nova, antiga):
    """Os achados das duas leituras. A de módulo emprestado só pode ACRESCENTAR: um apelido novo não apaga o antigo, e
    um `sys.modules` emprestado não faz um objeto passar por módulo. Na linha que a nova já acusa, a antiga não repete."""
    acusadas = {linha for linha, descricao in nova if not descricao.startswith("importa ")}
    return nova | {(linha, descricao) for linha, descricao in antiga if linha not in acusadas}


def _achados_r1(texto, memoria=None):
    """(linha, descrição) dos usos proibidos. Levanta _NaoAnalisado se não der."""
    if not _GATILHOS_R1.search(unicodedata.normalize("NFKC", texto)):
        return []
    nos = _nos_da_arvore(texto, memoria)
    achados = _achados_de_importacao(
        nos, _modulo_proibido, _proibido_no_modulo, _MODULOS_COM_FUNCOES_PROIBIDAS
    )
    nova, antiga = (_achados_de_uso(
        nos, _apelidos_dos_nos(nos, emprestado=emprestado), _modulo_proibido, _proibido_no_modulo, _NOMES_PROIBIDOS
    ) for emprestado in (True, False))
    achados |= _somar_leituras(nova, antiga)
    achados |= _achados_de_emprestimo(nos)
    return sorted(achados)


def _achados_importa_teia(texto, modulos, proprios, memoria=None):
    """(linha, descrição) dos imports de código da TEIA. Levanta _NaoAnalisado se não der.

    `proprios()` devolve os nomes que, para este arquivo, são do próprio QUANTUM (só é chamado se preciso)."""
    # Sem nenhum dos nomes no texto não há import a achar: nem monta a árvore (como na R1).
    normal = unicodedata.normalize("NFKC", texto)
    if not any(modulo in normal for modulo in modulos):
        return []
    achados = set()
    for no in _nos_da_arvore(texto, memoria):
        if isinstance(no, ast.Import):
            nomes = [alias.name for alias in no.names]
        elif isinstance(no, ast.ImportFrom):
            nomes = [no.module] if no.module else [alias.name for alias in no.names]
        else:
            continue
        for nome in nomes:
            if nome.split(".")[0] in modulos:
                achados.add((no.lineno, nome))
    if achados:
        do_quantum = proprios() - {_PASTA_TEIA}
        achados = {(linha, nome) for linha, nome in achados if nome.split(".")[0] not in do_quantum}
    return [(linha, f"importa código da TEIA ({nome})") for linha, nome in sorted(achados)]


# ------------------------------------------------------------
# R4 — gravação em disco (árvore do código)
# ------------------------------------------------------------

# Funções que gravam, apagam, movem, copiam ou criam algo em disco, por módulo.
_FUNCOES_DE_GRAVACAO = {
    "os": frozenset({
        "remove", "unlink", "rename", "renames", "replace", "rmdir", "removedirs",
        "mkdir", "makedirs", "truncate", "link", "symlink", "chmod", "chown", "lchown",
        "utime", "mkfifo", "mknod", "open", "fdopen",
    }),
    "builtins": frozenset({"open"}),
    "_io": frozenset({"open", "FileIO"}),
    "io": frozenset({"FileIO"}),
    "shelve": frozenset({"open"}),
    "dbm": frozenset({"open"}),
    "urllib.request": frozenset({"urlretrieve"}),
    "shutil": frozenset({
        "copy", "copy2", "copyfile", "copyfileobj", "copymode", "copystat", "copytree",
        "move", "rmtree", "make_archive", "unpack_archive", "chown",
    }),
    "tempfile": frozenset({
        "NamedTemporaryFile", "TemporaryFile", "SpooledTemporaryFile", "TemporaryDirectory",
        "mkstemp", "mkdtemp", "mktemp",
    }),
    "sqlite3": frozenset({"connect"}),
    "zipfile": frozenset({"ZipFile"}),
    "tarfile": frozenset({"open", "TarFile"}),
    "fileinput": frozenset({"input", "FileInput"}),
    "logging": frozenset({"FileHandler", "basicConfig"}),
    "logging.handlers": frozenset({
        "RotatingFileHandler", "TimedRotatingFileHandler", "WatchedFileHandler",
    }),
}
# No Windows o `os` é o `nt`; nos outros sistemas, o `posix`.
_FUNCOES_DE_GRAVACAO["nt"] = _FUNCOES_DE_GRAVACAO["posix"] = _FUNCOES_DE_GRAVACAO["os"]
# Módulos cujo `open` tem o modo como 2º argumento (como o `open` embutido).
_MODULOS_COM_OPEN = frozenset({"io", "_io", "codecs", "gzip", "bz2", "lzma", "builtins"})
# Métodos que gravam, apagam, movem ou criam, em qualquer objeto (`Path(...).write_text`).
# `.replace` entra só com UM argumento (o `str.replace` tem dois ou mais).
_METODOS_DE_GRAVACAO = frozenset({
    "write_text", "write_bytes", "mkdir", "touch", "unlink", "rmdir", "rename",
    "symlink_to", "hardlink_to", "chmod", "lchmod",
})
# Com UM só argumento são `Path.replace/copy/move/copy_into/move_into` (Python 3.14 tem
# `Path.copy` e `Path.move`); `str.replace` tem dois e `dict.copy()` nenhum.
_METODOS_DE_GRAVACAO_COM_UM_ARGUMENTO = frozenset({
    "replace", "copy", "move", "copy_into", "move_into",
})
_MODOS_DE_ESCRITA = frozenset("wax+")
# Módulos que a R4 reconhece pelo nome mesmo sem `as` (`import shutil` ... `shutil.copy`).
_MODULOS_VIGIADOS_R4 = frozenset(
    modulo.split(".")[0] for modulo in _FUNCOES_DE_GRAVACAO
) | _MODULOS_COM_OPEN
_MODO_PARECE_MODO = re.compile(r"[rwxabtU+]{1,4}")

_GATILHOS_R4 = re.compile(
    r"\b(?:"
    + "|".join(sorted(
        {"open", "fdopen"} | _METODOS_DE_GRAVACAO | _METODOS_DE_GRAVACAO_COM_UM_ARGUMENTO
        | _GATILHOS_DE_TEXTO
        | {nome for nomes in _FUNCOES_DE_GRAVACAO.values() for nome in nomes}
    ))
    + r")\b|\bimport\s*\*"
)


def _gravacao_no_modulo(modulo, nome):
    """True se `modulo.nome` grava, apaga, move, copia ou cria algo em disco."""
    return nome in _FUNCOES_DE_GRAVACAO.get(modulo, ())


def _nunca_proibido(_modulo):
    return False


def _modo_de_abertura(no, posicao):
    """"leitura", "escrita" ou "incerto" para uma chamada do tipo `open(caminho, modo)`."""
    if any(isinstance(arg, ast.Starred) for arg in no.args):
        return "incerto"
    modo = no.args[posicao] if len(no.args) > posicao else None
    for palavra in no.keywords:
        if palavra.arg is None:
            return "incerto"
        if palavra.arg == "mode":
            modo = palavra.value
    if modo is None:
        return "leitura"
    texto = _texto_constante(modo)
    if texto is None:
        return "incerto"
    return "escrita" if _MODOS_DE_ESCRITA & set(texto) else "leitura"


def _modo_do_open_de_objeto(no):
    """Modo de `objeto.open(...)` (por exemplo `Path(...).open("w")`). Como o objeto pode
    ser um zip, uma imagem... só conta o modo dado por `mode=` ou um 1º argumento que
    PARECE um modo ("w", "a+", "rb"...)."""
    for palavra in no.keywords:
        if palavra.arg == "mode":
            return _modo_de_abertura(no, 0)
    primeiro = _texto_constante(no.args[0]) if no.args else None
    if primeiro is not None and _MODO_PARECE_MODO.fullmatch(primeiro):
        return _modo_de_abertura(no, 0)
    return "leitura"


def _achados_de_abertura_e_metodos(nos, apelidos):
    """Chamadas `open(..., "w")`, `Path.write_text(...)` e afins."""
    achados = set()
    for no in nos:
        if not isinstance(no, ast.Call):
            continue
        func = no.func
        modo = "leitura"
        if isinstance(func, ast.Name) and func.id == "open":
            modo = _modo_de_abertura(no, 1)
        elif isinstance(func, ast.Attribute):
            modulo = _modulo_de(func.value, apelidos)
            if func.attr in ("open", "fdopen") and modulo in _MODULOS_COM_OPEN | {"os"}:
                # `os.open` já é achado pela tabela (_FUNCOES_DE_GRAVACAO).
                modo = "leitura" if func.attr == "open" and modulo == "os" else (
                    _modo_de_abertura(no, 1)
                )
            # Um atributo chamado `sys`, `nt`... pode ser um objeto qualquer: o que a tabela não acusa
            # continua valendo como método de objeto.
            objeto = modulo is None or (
                modulo in _APELIDOS_PADRAO.values() and not _gravacao_no_modulo(modulo, func.attr))
            if func.attr == "open" and objeto and modulo not in _MODULOS_COM_OPEN | {"os"}:
                modo = _modo_do_open_de_objeto(no)
            elif objeto and (
                func.attr in _METODOS_DE_GRAVACAO
                or (func.attr in _METODOS_DE_GRAVACAO_COM_UM_ARGUMENTO
                    and len(no.args) == 1 and not no.keywords)
            ):
                achados.add((no.lineno, f"usa .{func.attr}()"))
        if modo == "escrita":
            achados.add((no.lineno, "abre arquivo para escrita"))
        elif modo == "incerto":
            achados.add((no.lineno, "abre arquivo com modo que não dá para conferir"))
    return achados


def _achados_de_cadeia(nos, apelidos):
    """`modulo.sub.funcao` (por exemplo `urllib.request.urlretrieve`): o nome do módulo
    inclui os pontos do meio, o que o `_modulo_de` não resolve."""
    achados = set()
    for no in nos:
        if not isinstance(no, ast.Attribute):
            continue
        meio, atual = [], no.value
        while isinstance(atual, ast.Attribute):
            meio.append(atual.attr)
            atual = atual.value
        if not meio or not isinstance(atual, ast.Name) or atual.id not in apelidos:
            continue
        modulo = ".".join([apelidos[atual.id], *reversed(meio)])
        if _gravacao_no_modulo(modulo, no.attr):
            achados.add((no.lineno, f"usa {modulo}.{no.attr}"))
    return achados


def _achados_do_open_escondido(nos):
    """`open` sem ser chamado direto: guardado em outro nome (`abrir = open`), passado como
    argumento (`partial(open, mode="w")`) ou importado (`from io import open as abrir`).
    O modo de escrita não dá para conferir, então a R4 acusa o uso."""
    achados = set()
    chamados = {id(no.func) for no in nos if isinstance(no, ast.Call)}
    for no in nos:
        if (isinstance(no, ast.Name) and no.id == "open"
                and isinstance(no.ctx, ast.Load) and id(no) not in chamados):
            achados.add((no.lineno, "usa open sem chamar (o modo não dá para conferir)"))
        elif isinstance(no, ast.ImportFrom) and no.level == 0 and no.module in _MODULOS_COM_OPEN:
            if any(alias.name == "open" for alias in no.names):
                achados.add((no.lineno, f"importa open de {no.module} (o modo não dá para conferir)"))
    return achados


def _achados_r4(texto, memoria=None):
    """(linha, descrição) das gravações em disco. Levanta _NaoAnalisado se não der."""
    if not _GATILHOS_R4.search(unicodedata.normalize("NFKC", texto)):
        return []
    nos = _nos_da_arvore(texto, memoria)
    achados = _achados_de_importacao(
        nos, _nunca_proibido, _gravacao_no_modulo, frozenset(_FUNCOES_DE_GRAVACAO)
    )
    achados |= _achados_do_open_escondido(nos)
    leituras = []
    for emprestado in (True, False):
        apelidos = _apelidos_dos_nos(nos, _MODULOS_VIGIADOS_R4, emprestado)
        leituras.append(
            _achados_de_uso(nos, apelidos, _nunca_proibido, _gravacao_no_modulo, frozenset())
            | _achados_de_abertura_e_metodos(nos, apelidos)
            | _achados_de_cadeia(nos, apelidos))
    achados |= _somar_leituras(*leituras)
    return sorted(achados)


def _achados_r4_do_arquivo(relativo, texto, memoria=None):
    """Achados da R4 de um arquivo, tirando o que a lista fechada permite."""
    achados = _achados_r4(texto, memoria)
    if not achados or relativo.casefold() not in GRAVACAO_PERMITIDA:
        return achados
    permitido = GRAVACAO_PERMITIDA[relativo.casefold()]
    if permitido is None:
        return []
    # Só as funções definidas direto no módulo (uma aninhada não herda a permissão).
    arvore = memoria["arvore"] if memoria and "arvore" in memoria else _arvore(texto)
    faixas = [
        (no.lineno, no.end_lineno)
        for no in arvore.body
        if isinstance(no, ast.FunctionDef) and no.name in permitido
    ]
    return [
        (linha, descricao) for linha, descricao in achados
        if not any(inicio <= linha <= fim for inicio, fim in faixas)
    ]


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


# U1 (decisão do Flavio de 15/12/2026, cartão "Regra estreita na auditoria"): nome de chave de
# armazenamento do app da Universidade (`localStorage`), como `trilingua_state_v2` ou `up_idiomas_v2`.
# São NOMES, não segredos: só minúsculas e `_`, prefixo fixo, versão opcional de 1 ou 2 dígitos no fim.
# Nada com maiúscula, `-` ou trecho aleatório com dígitos passa por aqui (testes em tests/test_u1_espelho.py).
_NOME_DE_ARMAZENAMENTO_DO_APP = re.compile(r"(?:up|trilingua)(?:_[a-z]+)+(?:_v[0-9]{1,2})?")


def _valor_parece_segredo(valor):
    if _NOME_DE_ARMAZENAMENTO_DO_APP.fullmatch(valor):
        return False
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
# R5 — comandos perigosos em scripts .ps1 (T31, D10)
# ------------------------------------------------------------
# Procura, linha por linha e sem diferenciar maiúsculas, comandos que rodam texto como
# código, baixam da internet, rodam programa, desligam defesa ou deixam algo no PC.
# Ignora linhas de comentário (`#`) e blocos `<# ... #>`. NÃO há lista de exceções: um uso
# legítimo é decisão do Flavio, nunca uma linha de exceção no código. Limite: comando
# montado por partes ou com acento grave no meio não é visto.

_BLOCO_COMENTARIO_PS = re.compile(r"<#.*?#>", re.DOTALL)
_PALAVRA = r"(?<![\w-]){}(?![\w-])"
_GRUPOS_R5 = (
    ("rodar texto como código", (
        ("Invoke-Expression", re.compile(_PALAVRA.format(r"invoke-expression"), re.I)),
        ("iex", re.compile(_PALAVRA.format(r"iex"), re.I)),
        ("Invoke-Command", re.compile(_PALAVRA.format(r"invoke-command"), re.I)),
        ("[ScriptBlock]::Create", re.compile(r"\[scriptblock\]\s*::\s*create", re.I)),
        ("-EncodedCommand", re.compile(r"(?<!\S)-(?:ec|enc|encodedcommand)(?![\w-])", re.I)),
        ("FromBase64String", re.compile(_PALAVRA.format(r"frombase64string"), re.I)),
    )),
    ("baixar da internet", (
        ("DownloadString", re.compile(_PALAVRA.format(r"downloadstring"), re.I)),
        ("DownloadFile", re.compile(_PALAVRA.format(r"downloadfile"), re.I)),
        ("DownloadData", re.compile(_PALAVRA.format(r"downloaddata"), re.I)),
        ("Net.WebClient", re.compile(r"net\.webclient", re.I)),
        ("Start-BitsTransfer", re.compile(_PALAVRA.format(r"start-bitstransfer"), re.I)),
        ("Invoke-WebRequest", re.compile(_PALAVRA.format(r"invoke-webrequest"), re.I)),
        ("Invoke-RestMethod", re.compile(_PALAVRA.format(r"invoke-restmethod"), re.I)),
        ("iwr", re.compile(_PALAVRA.format(r"iwr"), re.I)),
        ("irm", re.compile(_PALAVRA.format(r"irm"), re.I)),
        ("curl", re.compile(_PALAVRA.format(r"curl"), re.I)),
        ("wget", re.compile(_PALAVRA.format(r"wget"), re.I)),
    )),
    ("rodar programa", (
        ("Start-Process", re.compile(_PALAVRA.format(r"start-process"), re.I)),
        ("Invoke-Item", re.compile(_PALAVRA.format(r"invoke-item"), re.I)),
    )),
    ("desligar defesa", (
        ("Set-MpPreference", re.compile(_PALAVRA.format(r"set-mppreference"), re.I)),
        ("Add-MpPreference", re.compile(_PALAVRA.format(r"add-mppreference"), re.I)),
        ("Set-ExecutionPolicy", re.compile(_PALAVRA.format(r"set-executionpolicy"), re.I)),
        ("netsh advfirewall", re.compile(r"netsh\s+advfirewall", re.I)),
    )),
    ("ficar no PC", (
        ("Register-ScheduledTask", re.compile(_PALAVRA.format(r"register-scheduledtask"), re.I)),
        ("schtasks", re.compile(_PALAVRA.format(r"schtasks(?:\.exe)?"), re.I)),
        ("New-Service", re.compile(_PALAVRA.format(r"new-service"), re.I)),
        ("reg add", re.compile(r"(?<![\w-])reg(?:\.exe)?\s+add(?![\w-])", re.I)),
        ("Set/New-ItemProperty no registro", re.compile(
            r"(?<![\w-])(?:set|new)-itemproperty(?![\w-])[^\r\n]*\bhk(?:lm|cu):", re.I)),
    )),
)


def _sem_comentarios_ps(texto):
    """Troca blocos `<# #>` por quebras de linha (a numeração das linhas não muda)."""
    return _BLOCO_COMENTARIO_PS.sub(lambda m: "\n" * m.group(0).count("\n"), texto)


def _achados_r5(texto):
    """(linha, descrição) dos comandos perigosos de um `.ps1`; uma descrição por linha."""
    achados = []
    for numero, linha in enumerate(_QUEBRA_DE_LINHA.split(_sem_comentarios_ps(texto)), 1):
        if linha.lstrip().startswith("#"):
            continue
        for grupo, comandos in _GRUPOS_R5:
            nome = next((nome for nome, padrao in comandos if padrao.search(linha)), None)
            if nome:
                achados.append((numero, f"comando perigoso em script ({grupo}): {nome}"))
                break
    return achados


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
    "quantum_casos*.jsonl",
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
    if partes[0] in ("biblioteca", "notas") and len(partes) > 1:  # item 10 (D6) e T29: arquivos pessoais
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
    incompleto = {"R1": False, "R2": False, "R3": False, "R4": False, "R5": False}
    achados, nao_verificado = [], []
    exemplos, bytes_lidos = 0, 0
    teia = {"lidos": 0, "usos": 0, "arquivos": []}
    texto_gitignore = None

    def avisar(texto, regras):
        nao_verificado.append(texto)
        for regra in regras:
            incompleto[regra] = True

    arquivos, pastas_raiz = _coletar(raiz, raiz_real, pulados, avisar)
    modulos_teia = _modulos_da_teia(arquivos)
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
            avisar("passou do limite total de leitura: o resto não foi lido", _REGRAS_DE_PASTA)
            break
        lidos["total"] += 1
        teia["lidos"] += _eh_da_teia(relativo)
        try:
            texto, utf8 = dados.decode("utf-8-sig"), True
        except UnicodeDecodeError:
            texto, utf8 = dados.decode("utf-8-sig", errors="replace"), False
        memoria_da_arvore = {}  # a R1 e a R4 dividem a árvore do arquivo
        if python:
            lidos["py"] += 1
            estranha = _codificacao_estranha(texto)
            if estranha:
                # Antes do filtro rápido: o código escondido não aparece no texto que a auditoria lê.
                if _eh_da_teia(relativo):
                    teia["arquivos"].append(_limpo(relativo))
                    teia["usos"] += 1
                else:
                    achados.append(("R1", relativo, estranha[0],
                                    f"declara a codificação {estranha[1]}, que não é UTF-8"))
                avisar(f"{_limpo(relativo)}: codificação que não é UTF-8 (R1 não verificada)", ("R1",))
                if _no_escopo_r4(relativo):
                    avisar(f"{_limpo(relativo)}: codificação que não é UTF-8 (R4 não verificada)", ("R4",))
            elif not utf8:
                avisar(
                    f"{_limpo(relativo)}: não é UTF-8 (R1 não verificada)", ("R1",)
                )
                if _no_escopo_r4(relativo):
                    avisar(
                        f"{_limpo(relativo)}: não é UTF-8 (R4 não verificada)", ("R4",)
                    )
            else:
                try:
                    achados_r1 = _achados_r1(texto, memoria_da_arvore)
                    if relativo in _CONEXAO_LOCAL_PERMITIDA and _so_conexao_local(texto, memoria_da_arvore):
                        achados_r1 = [a for a in achados_r1 if a[1] != "importa multiprocessing"]
                    if relativo in _CTYPES_PERMITIDO and _so_ctypes_estreito(texto, memoria_da_arvore, relativo):
                        achados_r1 = [a for a in achados_r1 if a[1] != "importa ctypes"]
                    if relativo == "barra_janela.py" and _so_pinta_barra(texto):
                        achados_r1 = [a for a in achados_r1 if a[1] != "importa ctypes"]
                    if relativo == "abrir_estudar.py" and _so_abre_o_estudar(texto):
                        achados_r1 = [a for a in achados_r1 if a[1] != "usa os.startfile"]
                    if _eh_da_teia(relativo):
                        if achados_r1:
                            teia["arquivos"].append(_limpo(relativo))
                        teia["usos"] += len(achados_r1)
                        achados_r1 = []
                    else:
                        achados_r1 = achados_r1 + _achados_importa_teia(
                            texto, modulos_teia, lambda atual=relativo: _modulos_proprios(atual, arquivos),
                            memoria_da_arvore)
                    achados.extend(("R1", relativo, linha, descricao) for linha, descricao in achados_r1)
                except (_NaoAnalisado, RecursionError):
                    avisar(
                        f"{_limpo(relativo)}: não consegui montar a árvore do código "
                        "(R1 não verificada)",
                        ("R1",),
                    )
                if _no_escopo_r4(relativo):
                    try:
                        achados.extend(
                            ("R4", relativo, linha, descricao)
                            for linha, descricao in _achados_r4_do_arquivo(
                                relativo, texto, memoria_da_arvore
                            )
                        )
                    except (_NaoAnalisado, RecursionError):
                        avisar(
                            f"{_limpo(relativo)}: não consegui montar a árvore do código "
                            "(R4 não verificada)",
                            ("R4",),
                        )
        if _no_escopo_r5(relativo):
            if not utf8:
                avisar(f"{_limpo(relativo)}: não é UTF-8 (R5 não verificada)", ("R5",))
            else:
                achados.extend(
                    ("R5", relativo, linha, descricao)
                    for linha, descricao in _achados_r5(texto)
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
            for regra in ("R1", "R2", "R3", "R4", "R5")
        },
        "incompleto": incompleto,
        "exemplos_ignorados": exemplos,
        "teia": teia,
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
    ("R4", "R4 gravação em disco"),
    ("R5", "R5 comandos perigosos em .ps1"),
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
        "quantum_*, .env, .venv, biblioteca, notas, avaliacoes e o resto do .git (só a lista do índice)."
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
        teia = relatorio.get("teia") or {"lidos": 0, "usos": 0}
        if regra == "R1" and teia["usos"]:
            texto += (f" (à parte, não contados: {teia['usos']} uso(s) em {len(teia['arquivos'])} "
                      "arquivo(s) de pesquisa em teia/)")
        if regra == "R2" and teia["lidos"]:
            texto += " (os .json de resultados de teia/ não são lidos)"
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
