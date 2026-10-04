from __future__ import annotations

import datetime as dt
import hashlib
import os
import re
import subprocess
from pathlib import Path


# ============================================================
# CONFIGURAÇÃO
# ============================================================

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "QUANTUM_AUDIT_BUNDLE.md"

# Diretórios que nunca devem entrar no bundle.
EXCLUDED_DIRS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".idea",
    ".vscode",
    "node_modules",
    "dist",
    "build",
    ".coverage",
    "htmlcov",
}
EXCLUDED_DIR_PATTERNS = (
    re.compile(r"^(?:\.venv|venv|env)(?:[-_.].*)?$", re.IGNORECASE),
)

# Arquivos que podem conter dados pessoais, credenciais
# ou estado local do usuário.
EXCLUDED_FILES = {
    ".env",
    ".env.local",
    ".env.development",
    ".env.production",
    "quantum_memory.jsonl",
    "quantum_facts.json",
    OUTPUT.name,
}

# Extensões que podem ser úteis para auditoria.
ALLOWED_EXTENSIONS = {
    ".py",
    ".md",
    ".txt",
    ".json",
    ".toml",
    ".yaml",
    ".yml",
    ".ini",
    ".cfg",
    ".xml",
    ".bat",
    ".ps1",
}

# Arquivos pequenos e importantes mesmo que não tenham
# extensão na lista acima.
ALLOWED_FILENAMES = {
    "Dockerfile",
    "Makefile",
    ".gitignore",
}

# Limite para evitar inserir acidentalmente arquivos enormes.
MAX_FILE_SIZE = 1_000_000  # 1 MB


# ============================================================
# PADRÕES DE SEGREDOS
# ============================================================

SECRET_PATTERNS = [
    re.compile(r"AIza[0-9A-Za-z_-]{20,}"),          # Google API key
    re.compile(r"sk-[A-Za-z0-9_-]{20,}"),            # OpenAI-like keys
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),             # GitHub token
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),     # GitHub PAT
    re.compile(r"AKIA[0-9A-Z]{16}"),                 # AWS access key
    re.compile(r"(?i)bearer\s+[A-Za-z0-9._~+/=-]{20,}"),
]

_ATRIBUICAO_SEGREDO = re.compile(
    r"""(?im)^\s*(?:export\s+)?(?:[A-Z0-9_]*(?:API_KEY|TOKEN|PASSWORD|SENHA|SECRET))\s*[:=]\s*"""
    r"""(?:(['"])([^'"\r\n]{24,})\1|([A-Za-z0-9._~+/=-]{24,}))\s*(?:#.*)?$"""
)
MENSAGEM_SEGREDO_EXCLUIDO = (
    "possível credencial detectada; arquivo inteiro excluído"
)


# ============================================================
# UTILITÁRIOS
# ============================================================

def obter_git_commit() -> str:
    """Retorna o commit atual, se o projeto estiver em um repositório Git."""
    try:
        resultado = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )

        if resultado.returncode == 0:
            commit = resultado.stdout.strip()
            return commit or "não disponível"

    except (OSError, subprocess.SubprocessError):
        pass

    return "não disponível"


def obter_git_status() -> str:
    """Retorna um resumo do estado do Git."""
    try:
        resultado = subprocess.run(
            ["git", "status", "--short"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )

        if resultado.returncode == 0:
            status = resultado.stdout.strip()
            return status if status else "worktree limpo"

    except (OSError, subprocess.SubprocessError):
        pass

    return "não disponível"


def caminho_relativo(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def diretório_excluído(path: Path) -> bool:
    """Verifica se algum diretório-pai está na lista de exclusão."""
    try:
        relativa = path.relative_to(ROOT)
    except ValueError:
        return True

    return any(
        parte in EXCLUDED_DIRS
        or any(padrao.fullmatch(parte) for padrao in EXCLUDED_DIR_PATTERNS)
        for parte in relativa.parts
    )


def arquivo_permitido(path: Path) -> bool:
    if (
        path.name in EXCLUDED_FILES
        or path.name == ".env"
        or path.name.startswith(".env.")
    ):
        return False

    if path.name in ALLOWED_FILENAMES:
        return True

    return path.suffix.lower() in ALLOWED_EXTENSIONS


def contém_segredo(texto: str) -> bool:
    """Detecta formatos comuns de credencial sem transformar o código."""
    return (
        any(pattern.search(texto) for pattern in SECRET_PATTERNS)
        or _ATRIBUICAO_SEGREDO.search(texto) is not None
    )


def ler_arquivo_seguro(path: Path) -> tuple[str, bool, str | None]:
    """
    Lê um arquivo como UTF-8, evitando que arquivos binários
    ou ilegíveis entrem no bundle.

    Retorna:
        texto original, False, erro
    """

    try:
        tamanho = path.stat().st_size
    except OSError as exc:
        return "", False, f"não foi possível obter tamanho: {exc}"

    if tamanho > MAX_FILE_SIZE:
        return (
            "",
            False,
            f"arquivo excede o limite de {MAX_FILE_SIZE} bytes",
        )

    try:
        dados = path.read_bytes()
    except OSError as exc:
        return "", False, f"erro de leitura: {exc}"

    # Evita incluir binários.
    if b"\x00" in dados:
        return "", False, "arquivo binário detectado"

    try:
        texto = dados.decode("utf-8")
    except UnicodeDecodeError:
        return "", False, "arquivo não é UTF-8"

    if contém_segredo(texto):
        return "", False, MENSAGEM_SEGREDO_EXCLUIDO

    return texto, False, None


def hash_sha256(texto: str) -> str:
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


# ============================================================
# DESCOBERTA DOS ARQUIVOS
# ============================================================

def descobrir_arquivos() -> list[Path]:
    arquivos: list[Path] = []

    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue

        if path == OUTPUT:
            continue

        if diretório_excluído(path):
            continue

        if not arquivo_permitido(path):
            continue

        arquivos.append(path)

    arquivos.sort(
        key=lambda p: caminho_relativo(p).lower()
    )

    return arquivos


# ============================================================
# GERAÇÃO
# ============================================================

def gerar_bundle() -> None:
    agora = dt.datetime.now().astimezone()

    commit = obter_git_commit()
    git_status = obter_git_status()

    arquivos_descobertos = descobrir_arquivos()
    arquivos_incluidos: list[tuple[Path, str]] = []
    arquivos_excluidos_seguranca: list[str] = []
    arquivos_com_erro: list[tuple[str, str]] = []

    for path in arquivos_descobertos:
        texto, _, erro = ler_arquivo_seguro(path)
        if erro == MENSAGEM_SEGREDO_EXCLUIDO:
            arquivos_excluidos_seguranca.append(caminho_relativo(path))
        elif erro is not None:
            arquivos_com_erro.append((caminho_relativo(path), erro))
        else:
            arquivos_incluidos.append((path, texto))

    conteudo: list[str] = []

    conteudo.append("# QUANTUM — AUDIT BUNDLE")
    conteudo.append("")
    conteudo.append("> Arquivo gerado automaticamente para auditoria do projeto QUANTUM.")
    conteudo.append("> Este arquivo NÃO contém a memória pessoal nem os fatos privados do usuário.")
    conteudo.append("")
    conteudo.append("## Metadados")
    conteudo.append("")
    conteudo.append(f"- **Data de geração:** {agora.isoformat(timespec='seconds')}")
    conteudo.append(f"- **Diretório do projeto:** `{ROOT}`")
    conteudo.append(f"- **Git commit:** `{commit}`")
    conteudo.append(f"- **Estado do Git:** `{git_status or 'não disponível'}`")
    conteudo.append(f"- **Arquivos incluídos:** `{len(arquivos_incluidos)}`")
    conteudo.append("")
    conteudo.append("## Regras de exclusão")
    conteudo.append("")
    conteudo.append("Os seguintes tipos de conteúdo são deliberadamente excluídos:")
    conteudo.append("")
    conteudo.append("- `.git/`")
    conteudo.append("- diretórios `.venv*`, `venv*` e `env*`")
    conteudo.append("- caches")
    conteudo.append("- `quantum_memory.jsonl`")
    conteudo.append("- `quantum_facts.json`")
    conteudo.append("- `.env`")
    conteudo.append("- arquivos que contêm formatos de credenciais detectados")
    conteudo.append("- arquivos binários")
    conteudo.append("- arquivos maiores que 1 MB")
    conteudo.append("")
    conteudo.append("---")
    conteudo.append("")
    conteudo.append("# Índice")
    conteudo.append("")

    for indice, (path, _) in enumerate(arquivos_incluidos, start=1):
        conteudo.append(
            f"{indice}. `{caminho_relativo(path)}`"
        )

    conteudo.append("")
    conteudo.append("---")
    conteudo.append("")

    for path, texto in arquivos_incluidos:
        relativa = caminho_relativo(path)

        conteudo.append(f"# FILE: `{relativa}`")
        conteudo.append("")
        conteudo.append(
            f"SHA-256 do conteúdo UTF-8 lido e incluído: `{hash_sha256(texto)}`"
        )
        conteudo.append("")

        # Escolha automática de linguagem.
        extensao = path.suffix.lower()

        linguagem = {
            ".py": "python",
            ".md": "markdown",
            ".json": "json",
            ".toml": "toml",
            ".yaml": "yaml",
            ".yml": "yaml",
            ".ps1": "powershell",
            ".bat": "bat",
            ".ini": "ini",
            ".cfg": "ini",
            ".xml": "xml",
            ".txt": "text",
        }.get(extensao, "text")

        bloco_codigo = f"```{linguagem}\n{texto}"
        if not texto.endswith("\n"):
            bloco_codigo += "\n"
        conteudo.append(bloco_codigo + "```")
        conteudo.append("")
        conteudo.append("---")
        conteudo.append("")

    # Relatório de exclusões.
    conteudo.append("# Relatório de geração")
    conteudo.append("")

    conteudo.append(
        f"- Arquivos descobertos para auditoria: **{len(arquivos_descobertos)}**"
    )
    conteudo.append(
        f"- Arquivos incluídos sem transformação: **{len(arquivos_incluidos)}**"
    )
    conteudo.append(
        f"- Arquivos excluídos por possível credencial: **{len(arquivos_excluidos_seguranca)}**"
    )
    conteudo.append(
        f"- Arquivos ignorados por erro/formato: **{len(arquivos_com_erro)}**"
    )
    conteudo.append("")

    if arquivos_excluidos_seguranca:
        conteudo.append("## Arquivos excluídos por segurança")
        conteudo.append("")
        conteudo.append(
            "Estes arquivos não foram incluídos porque o conteúdo corresponde "
            "a um padrão de credencial. O código não foi reescrito nem "
            "parcialmente mascarado."
        )
        conteudo.append("")
        for arquivo in arquivos_excluidos_seguranca:
            conteudo.append(f"- `{arquivo}`")
        conteudo.append("")

    if arquivos_com_erro:
        conteudo.append("## Arquivos não incluídos")
        conteudo.append("")

        for arquivo, erro in arquivos_com_erro:
            conteudo.append(f"- `{arquivo}` — {erro}")

        conteudo.append("")

    conteudo.append(
        "## Aviso ao auditor"
    )
    conteudo.append("")
    conteudo.append(
        "O conteúdo dos arquivos incluídos é preservado sem transformação. "
        "Arquivos contendo padrões de credenciais, dados privados e estado "
        "local são excluídos. Os hashes SHA-256 identificam o conteúdo exato "
        "incluído no bundle, não todos os arquivos originais do projeto."
    )
    conteudo.append("")

    final = "\n".join(conteudo)

    OUTPUT.write_text(
        final,
        encoding="utf-8",
        newline="\n",
    )

    print("=" * 60)
    print("QUANTUM AUDIT BUNDLE GERADO")
    print("=" * 60)
    print(f"Arquivo : {OUTPUT}")
    print(f"Arquivos: {len(arquivos_incluidos)}")
    print(f"Commit  : {commit}")
    print(f"Tamanho : {OUTPUT.stat().st_size:,} bytes")
    print()

    if arquivos_excluidos_seguranca:
        print(
            f"AVISO: {len(arquivos_excluidos_seguranca)} arquivo(s) "
            "foram excluídos por possível credencial."
        )

    if arquivos_com_erro:
        print(
            f"AVISO: {len(arquivos_com_erro)} arquivo(s) "
            "não foram incluídos."
        )

    print()
    print("Pronto.")


if __name__ == "__main__":
    gerar_bundle()