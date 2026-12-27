"""Barreira contra vazamento antes de publicar a Universidade (pacote U1, 12/12/2026).

Confere uma pasta que vai para o repositório PÚBLICO `universidade-pessoal-app`:
- só caminhos da lista permitida;
- nenhum arquivo do núcleo do QUANTUM;
- nenhum padrão de chave, token ou chave privada;
- nenhum e-mail;
- nenhum link para os repositórios privados nem para ambientes de desenvolvimento;
- nenhum arquivo grande demais.

Só lê arquivos. Não usa rede nem subprocesso. Uso: python ferramentas/verificar_vazamento.py <pasta>
Saída 0 = pode publicar; 1 = achou problema (a lista diz qual e onde, sem mostrar o segredo).
"""

import re
import sys
from pathlib import Path

PERMITIDOS_RAIZ = frozenset({
    ".github", ".gitignore", ".nojekyll", "CHANGELOG.md", "README.md", "app", "caderno", "dados",
    "docs", "fonte", "icon-192.png", "icon-512.png", "icon-maskable-512.png", "index.html",
    "manifest.webmanifest", "package.json", "package-lock.json", "sw.js", "teste", "testes", "vendor",
})
IGNORAR = (".git", "node_modules")
TAMANHO_MAXIMO = 2 * 1024 * 1024  # 2 MB por arquivo
# Únicos arquivos não-texto aceitos (o conteúdo deles não é examinado).
EXTENSOES_BINARIAS = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico")

# Nomes de arquivo do núcleo do QUANTUM que nunca podem aparecer no público.
NUCLEO = frozenset({
    "main.py", "ai_engine.py", "autorizacao.py", "porta_acao.py", "envios_reserva.py", "compreensao.py",
    "comandos.py", "botoes_janela.py", "aparencia.py", "versao.py", "SKILL.md", "planejador.py", "test_fichas.py",
    "caminho_modelo.py", "contexto_modelo.py", "percurso_resposta.py", "canal.py", "tempo_resposta.py",
    "memory.py", "auditoria_codigo.py", "percepcao.py", "manifesto_governanca.json", "CLAUDE.md",
    "AGENTS.md", "GEMINI.md", "PROJETO.md", "ESPELHO.json", "portatil.py", ".env",
    "quantum_memory.jsonl", "quantum_facts.json", "requirements-lock.txt",
})

PADROES = (
    ("chave da Groq", re.compile(r"gsk_[A-Za-z0-9]{20,}")),
    ("chave estilo OpenAI", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}")),
    ("token do GitHub", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}")),
    ("chave da AWS", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("chave do Google", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("token do Slack", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}")),
    ("token da Cloudflare", re.compile(r"(?i)cloudflare[^\n]{0,40}[\"'][A-Za-z0-9_-]{40}[\"']")),
    ("chave privada", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("nome de variável de chave do QUANTUM", re.compile(r"\b(?:OLLAMA|GROQ|TAVILY)_API_KEY\b")),
    ("token da ponte", re.compile(r"\bqp1_[A-Za-z0-9_-]{16,}")),
    ("chave da Tavily", re.compile(r"\btvly-[A-Za-z0-9_-]{16,}")),
    ("token JWT", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.")),
    ("cabeçalho com token", re.compile(r"(?i)bearer\s+[A-Za-z0-9._~+/-]{24,}")),
    ("caminho local com nome de usuário", re.compile(r"(?i)[a-z]:\\users\\[a-z0-9._ -]+|/Users/[A-Za-z0-9._-]+/")),
    ("e-mail", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")),
    ("link para repositório privado",
     re.compile(r"(?i)flaaugustosilva-cell/(?:quantum\b|universidade-pessoal(?!-app))")),
    ("ambiente de desenvolvimento", re.compile(r"(?i)github\.dev/|codespaces\.new|\.app\.github\.dev")),
    ("endereço da ponte", re.compile(r"(?i)[a-z0-9-]+\.workers\.dev")),
)


def verificar(pasta):
    """Devolve a lista de problemas (vazia = pode publicar). Nunca devolve o trecho secreto."""
    pasta = Path(pasta)
    problemas = []
    for item in sorted(pasta.rglob("*")):
        relativo = item.relative_to(pasta).as_posix()
        partes = relativo.split("/")
        if any(p in IGNORAR for p in partes):
            continue
        if item.is_symlink():
            problemas.append(f"{relativo}: link simbólico")
            continue
        if partes[0] not in PERMITIDOS_RAIZ:
            problemas.append(f"{relativo}: fora da lista de caminhos permitidos")
            continue
        if not item.is_file():
            continue
        nome = partes[-1].casefold()
        if nome in {n.casefold() for n in NUCLEO} or nome.startswith(".env"):
            problemas.append(f"{relativo}: arquivo do QUANTUM ou de segredo")
        if item.stat().st_size > TAMANHO_MAXIMO:
            problemas.append(f"{relativo}: maior que 2 MB")
            continue
        try:
            texto = item.read_bytes().decode("utf-8")
        except UnicodeDecodeError:
            if not nome.endswith(EXTENSOES_BINARIAS):
                problemas.append(f"{relativo}: arquivo não-texto fora da lista de imagens (conteúdo não examinável)")
            continue  # imagens: só nome, caminho e tamanho são conferidos
        for numero, linha in enumerate(texto.splitlines(), 1):
            for nome, padrao in PADROES:
                if padrao.search(linha):
                    problemas.append(f"{relativo}:{numero}: {nome}")
    return problemas


def main(argumentos):
    if len(argumentos) != 1:
        print(__doc__)
        return 2
    problemas = verificar(argumentos[0])
    for problema in problemas:
        print("VAZAMENTO:", problema)
    print("Nada a bloquear." if not problemas else f"{len(problemas)} problema(s): NÃO publique.")
    return 1 if problemas else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
