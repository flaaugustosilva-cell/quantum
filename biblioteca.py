"""Item 10: ler arquivos de texto da pasta fixa `biblioteca/` (só leitura).

Arquivo que governa o sistema (D5): é a primeira ferramenta cujo conteúdo lido do
disco pode chegar a um modelo (só o `analisar` local, ver `main.py`). O desenho está
em `docs/item10_biblioteca.md`; as regras que governam ficam no `PROJETO.md`.

O que este módulo faz:
- `listar_biblioteca` (risco `leitura`, sem argumentos): nome e tamanho dos arquivos
  que podem ser lidos, sem abrir nenhum;
- `ler_biblioteca` (risco `leitura`, `{"nome", "parte"}`): uma parte (até 4.000
  caracteres e 6.000 bytes) de UM arquivo `.txt` ou `.md` do primeiro nível;
- `buscar_biblioteca` (item 18, risco `leitura`, `{"consulta"}`): procura palavras nos
  mesmos arquivos, com as mesmas travas, e devolve só nome, parte e um trecho curto.

O que ele nunca faz: criar, mudar, mover ou apagar algo; ler fora da pasta; seguir
atalho, junção ou hard link; transformar o nome digitado em caminho (o nome só é
COMPARADO com a lista feita por `_listar`); mostrar a mensagem de uma exceção (ela pode
trazer bytes do arquivo); importar rede, modelo, memória ou `main`. Só `_listar` lista
pasta e só `_abrir_sem_ler_se_trocado` abre arquivo (os testes conferem pela árvore do
código e espionam as duas).
"""

import difflib
import json
import os
import re
import stat
import unicodedata

import busca_texto
from autorizacao import RISCO_LEITURA, Ferramenta
from limpeza_texto import PADRAO_ESCAPE_TERMINAL, limpar_linha, limpar_para_modelo

NOME_LISTAR = "listar_biblioteca"
NOME_LER = "ler_biblioteca"
NOME_BUSCAR = "buscar_biblioteca"
ORIGEM = "biblioteca"

EXTENSOES = (".txt", ".md")
MAX_BYTES_ARQUIVO = 1024 * 1024
# Os mesmos limites do `analisar` (compreensao.LIMITE_FONTE_*; um teste confere).
LIMITE_PARTE_CARACTERES = 4000
LIMITE_PARTE_BYTES = 6000
MAX_PARTES = 300
MAX_NOME = 120
MAX_NA_LISTA = 200
MAX_FORA_NA_LISTA = 30
# Item 18: limites de uma busca.
MAX_CONSULTA = 120
MAX_TERMOS = 8
MAX_ARQUIVOS_BUSCA = 300
MAX_BYTES_BUSCA = 10 * 1024 * 1024
MAX_RESULTADOS = 5

_PASSAGENS_DE_PONTO_FIXO = 4
_PALAVRAS_DE_BUSCA = ("buscar", "busca")
_REPARSE_POINT = 0x400  # FILE_ATTRIBUTE_REPARSE_POINT (atalho/junção do Windows)
_RESERVADOS = frozenset(
    {"CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$"}
    | {f"COM{n}" for n in "123456789¹²³"}
    | {f"LPT{n}" for n in "123456789¹²³"}
)
# Todo espaço Unicode e os caracteres invisíveis que vêm em texto colado.
_INVISIVEL = r"\u00ad\u034f\u061c\u180e\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufe00-\ufe0f\ufeff"
_INVISIVEIS = re.compile(rf"[{_INVISIVEL}]+")
_ESPACO = rf"[\s{_INVISIVEL}]+"
_ESPACOS = re.compile(_ESPACO)
_BORDAS = re.compile(rf"^{_ESPACO}|{_ESPACO}$")
_PADRAO_PARTE = re.compile(r"(?P<nome>.+?)\s+parte\s+(?P<n>[0-9]{1,3})", re.IGNORECASE)

MOTIVOS = {
    "nao_existe": (
        "A pasta biblioteca não existe. Crie-a você mesmo: no PowerShell, na pasta "
        "do QUANTUM, digite mkdir biblioteca e coloque nela arquivos .txt ou .md."
    ),
    "pasta_invalida": (
        "A pasta biblioteca é um atalho, uma junção ou não é uma pasta comum; "
        "nada foi lido."
    ),
    "nao_achado": "Não achei esse arquivo na biblioteca. Veja os nomes com: biblioteca",
    "ambiguo": (
        "Mais de um arquivo tem esse nome sem a extensão. Digite o nome com a "
        "extensão (ex.: biblioteca nota.md). Veja os nomes com: biblioteca"
    ),
    "nome_invalido": (
        "Nome inválido: use de 1 a 120 caracteres imprimíveis, sem / \\ ou :. "
        "Veja os nomes com: biblioteca"
    ),
    "trocado": "O arquivo mudou enquanto era aberto; nada foi lido. Tente de novo.",
    "grande": "Arquivo grande demais (o limite é 1 MB); nada foi lido.",
    "nao_utf8": (
        "O arquivo não é texto UTF-8. Salve-o como UTF-8 (no Bloco de Notas: "
        "Salvar como, Codificação: UTF-8) e tente de novo."
    ),
    "vazio": "O arquivo está vazio (ou só tem caracteres invisíveis).",
    "muitas_partes": "O arquivo tem partes demais (o limite é 300); nada foi lido.",
    "erro_leitura": "Não consegui ler o arquivo; nada foi mostrado.",
    "parte_fora": "Essa parte não existe.",
    "consulta_invalida": (
        "Diga o que procurar, com até 8 palavras (120 caracteres). "
        "Exemplo: biblioteca buscar vulcões e terremotos"
    ),
}


class _Recusa(Exception):
    def __init__(self, motivo, **extras):
        super().__init__(motivo)
        self.motivo = motivo
        self.extras = extras


# ------------------------------------------------------------
# Nomes
# ------------------------------------------------------------

def _sem_acento(texto):
    base = unicodedata.normalize("NFD", texto)
    return "".join(c for c in base if unicodedata.category(c) != "Mn")


def _chave(texto):
    return unicodedata.normalize("NFC", texto).casefold()


def _reservado(nome):
    return nome.split(".", 1)[0].rstrip(" ").upper() in _RESERVADOS


def nome_aceito(nome):
    """Trava 4: o nome de um arquivo da biblioteca (já sem a conferência de extensão)."""
    if not isinstance(nome, str) or not 1 <= len(nome) <= MAX_NOME:
        return False
    if not nome.isprintable():
        return False
    if any(c in nome for c in '/\\:'):
        return False
    if nome.startswith((".", "~$")) or nome.endswith((".", " ")):
        return False
    if _sem_acento(nome).casefold().startswith("quantum_"):
        return False
    return not _reservado(nome)


def _tem_extensao(nome):
    return nome.casefold().endswith(EXTENSOES)


def _nome_para_tela(nome):
    """Só para a tela: nunca códigos de terminal, e `?` no que não imprime."""
    visivel = "".join(c if c.isprintable() else "?" for c in str(nome))
    return limpar_linha(visivel, MAX_NOME)


def _nome_no_comando(nome):
    """O nome como se digita: entre aspas se começar com `buscar`, que é a busca."""
    visivel = _nome_para_tela(nome)
    primeira = _sem_acento(visivel.partition(" ")[0]).casefold()
    return f'"{visivel}"' if primeira in _PALAVRAS_DE_BUSCA else visivel


def argumentos_validos(nome, parte):
    """O mesmo formato que a ferramenta exige; o `main.py` confere antes do portão."""
    return (
        isinstance(nome, str)
        and 1 <= len(nome) <= MAX_NOME
        and nome.isprintable()
        and type(parte) is int
        and 1 <= parte <= MAX_PARTES
    )


def consulta_valida(consulta):
    """O formato da busca (item 18); o `main.py` confere antes do portão."""
    return (
        isinstance(consulta, str)
        and 2 <= len(consulta) <= MAX_CONSULTA
        and consulta.isprintable()
        and 1 <= len(busca_texto.termos(consulta)) <= MAX_TERMOS
    )


def _separar_palavra(texto):
    """A primeira palavra e o resto. Texto colado traz tabulação, espaço não separável ou caractere invisível:
    todos separam como o espaço comum, para o comando local não passar por conversa e ir à nuvem."""
    partes = _ESPACOS.split(_BORDAS.sub("", texto), maxsplit=1)
    return partes[0], partes[1] if len(partes) > 1 else ""


def interpretar_comando(entrada):
    """Reconhece `biblioteca ...` (D8) e palavras parecidas.

    Devolve None (não é este comando), ("listar",), ("ler", nome, parte),
    ("buscar", consulta) ou ("parecido", palavra) para uma palavra parecida com `biblioteca` (erro de
    digitação): nunca vai a modelo.
    """
    texto = str(entrada).strip()
    if not texto:
        return None
    primeira, resto = _separar_palavra(texto)
    palavra = _sem_acento(primeira).casefold().strip(".,;:!?\"'")
    if not palavra:
        return None
    if palavra != "biblioteca":
        # O hífen invisível de página ou PDF pode vir no MEIO da palavra: sem ele, o comando continua local.
        limpo = _INVISIVEIS.sub("", texto)
        if limpo != texto:
            return interpretar_comando(limpo) or interpretar_comando(_INVISIVEIS.sub(" ", texto))
        if difflib.SequenceMatcher(None, palavra, "biblioteca").ratio() >= 0.8:
            return ("parecido", primeira)
        return None
    if not resto:
        return ("listar",)
    # Item 18. Um arquivo chamado "buscar algo.md" ainda abre com o nome entre aspas.
    segunda, consulta = _separar_palavra(resto)
    if _sem_acento(segunda).casefold() in _PALAVRAS_DE_BUSCA:
        return ("buscar", _ESPACOS.sub(" ", consulta))
    parte = 1
    achado = _PADRAO_PARTE.fullmatch(resto)
    if achado:
        resto, parte = achado.group("nome").strip(), int(achado.group("n"))
    if len(resto) >= 2 and resto[0] == resto[-1] and resto[0] in "\"'":
        resto = resto[1:-1].strip()
    return ("ler", resto, parte)


# ------------------------------------------------------------
# Disco (as únicas funções que listam e abrem)
# ------------------------------------------------------------

# A pasta é FIXA: não há argumento, variável de ambiente nem configuração que a troque.
# (Os testes trocam esta constante por uma pasta temporária.)
PASTA_PROJETO = os.path.dirname(os.path.abspath(__file__))


def _pasta():
    return os.path.join(PASTA_PROJETO, "biblioteca")


def _raiz_real():
    return os.path.realpath(PASTA_PROJETO)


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


def _eh_reparse(info):
    return bool(getattr(info, "st_file_attributes", 0) & _REPARSE_POINT)


def _abrir_sem_ler_se_trocado(caminho, info):
    """A única abertura de arquivo (os testes espionam esta função).

    Pode abrir, nunca lê o que não for o mesmo arquivo: `fstat` antes do `read`.
    Lê no máximo 1 MB + 1 byte.
    """
    with open(caminho, "rb") as arquivo:
        atual = os.fstat(arquivo.fileno())
        if (
            (atual.st_dev, atual.st_ino) != (info.st_dev, info.st_ino)
            or atual.st_nlink != 1
            or not stat.S_ISREG(atual.st_mode)
            or atual.st_size > MAX_BYTES_ARQUIVO
        ):
            raise _Recusa("trocado")
        return arquivo.read(MAX_BYTES_ARQUIVO + 1)


def _pasta_confirmada():
    """Trava 1: devolve o caminho real da pasta, ou levanta _Recusa."""
    pasta = _pasta()
    try:
        info = os.lstat(pasta)
    except FileNotFoundError:
        raise _Recusa("nao_existe")
    except OSError:
        raise _Recusa("pasta_invalida")
    if stat.S_ISLNK(info.st_mode) or _eh_reparse(info) or not stat.S_ISDIR(info.st_mode):
        raise _Recusa("pasta_invalida")
    esperado = os.path.normcase(os.path.join(_raiz_real(), "biblioteca"))
    if os.path.normcase(os.path.realpath(pasta)) != esperado:
        raise _Recusa("pasta_invalida")
    return pasta, esperado


def _classificar(pasta, esperado):
    """Trava 2 a 7: (aceitos, fora). Não abre nenhum arquivo.

    aceitos: [(nome, info do lstat)], por nome; fora: [(nome, motivo em texto)].
    """
    aceitos, fora = [], []
    try:
        itens = _listar(pasta)
    except OSError:
        raise _Recusa("pasta_invalida")
    for nome, atalho, eh_pasta, eh_arquivo in itens:
        if atalho:
            fora.append((nome, "atalho, não lido"))
        elif eh_pasta:
            fora.append((nome, "subpasta, não lida"))
        elif not eh_arquivo:
            fora.append((nome, "não é arquivo comum, não lido"))
        elif not _tem_extensao(nome):
            fora.append((nome, "tipo não lido"))
        elif not nome_aceito(nome):
            fora.append((nome, "nome não aceito, não lido"))
        else:
            caminho = os.path.join(pasta, nome)
            try:
                info = os.lstat(caminho)
            except OSError:
                fora.append((nome, "sem permissão, não lido"))
                continue
            if (
                not stat.S_ISREG(info.st_mode) or stat.S_ISLNK(info.st_mode)
                or _eh_reparse(info) or info.st_nlink != 1
            ):
                fora.append((nome, "atalho, não lido"))
            elif info.st_ino == 0:
                fora.append((nome, "disco sem número de arquivo, não lido"))
            elif os.path.normcase(os.path.dirname(os.path.realpath(caminho))) != esperado:
                fora.append((nome, "fora da biblioteca, não lido"))
            elif info.st_size > MAX_BYTES_ARQUIVO:
                fora.append((nome, "grande demais (mais de 1 MB), não lido"))
            else:
                aceitos.append((nome, info))
    aceitos.sort(key=lambda item: _chave(item[0]))
    fora.sort(key=lambda item: _chave(item[0]))
    return aceitos, fora


def _achar(aceitos, digitado):
    """O nome digitado só é COMPARADO com a lista; nunca vira caminho."""
    if not isinstance(digitado, str) or not digitado.strip() or len(digitado) > MAX_NOME:
        raise _Recusa("nome_invalido")
    if not digitado.isprintable() or any(c in digitado for c in '/\\:'):
        raise _Recusa("nome_invalido")
    alvo = _chave(digitado.strip())
    iguais = [item for item in aceitos if _chave(item[0]) == alvo]
    if len(iguais) == 1:
        return iguais[0]
    if len(iguais) > 1:
        raise _Recusa("ambiguo")
    sem_extensao = [
        item for item in aceitos if _chave(os.path.splitext(item[0])[0]) == alvo
    ]
    if len(sem_extensao) == 1:
        return sem_extensao[0]
    raise _Recusa("ambiguo" if sem_extensao else "nao_achado")


# ------------------------------------------------------------
# Texto e partes
# ------------------------------------------------------------

def _limpar_texto(texto):
    """Texto final: o MESMO que a tela mostra e que o `analisar` envia.

    \\r\\n vira \\n; saem os códigos de terminal e os controles (menos \\n e \\t);
    depois `limpar_para_modelo` (invisíveis e NFKC) até o texto não mudar mais (o NFKC
    pode juntar o que um invisível separava). Devolve (texto, removidos).
    """
    texto = texto.replace("\r\n", "\n").replace("\r", "\n")
    # NEL, LS e PS quebram linha na tela (splitlines) mas não no modelo: viram \n.
    for separador in ("\x85", "\u2028", "\u2029"):
        texto = texto.replace(separador, "\n")
    removidos = 0
    sem_escape = PADRAO_ESCAPE_TERMINAL.sub("", texto)
    removidos += len(texto) - len(sem_escape)
    mantidos = []
    for caractere in sem_escape:
        if unicodedata.category(caractere) == "Cc" and caractere not in "\n\t":
            removidos += 1
        else:
            mantidos.append(caractere)
    texto = "".join(mantidos)
    for _ in range(_PASSAGENS_DE_PONTO_FIXO):
        limpo, contagem = limpar_para_modelo(texto)
        removidos += contagem
        if limpo == texto:
            break
        texto = limpo
    return texto, removidos


def dividir_em_partes(texto):
    """Partes de até 4.000 caracteres e 6.000 bytes; o corte cai no fim de linha
    se ele estiver na segunda metade. Juntar as partes devolve o texto inteiro."""
    partes = []
    posicao = 0
    while posicao < len(texto):
        fim = min(posicao + LIMITE_PARTE_CARACTERES, len(texto))
        usados = 0
        for indice in range(posicao, fim):
            usados += len(texto[indice].encode("utf-8"))
            if usados > LIMITE_PARTE_BYTES:
                fim = indice
                break
        if fim < len(texto):
            quebra = texto.rfind("\n", posicao + (fim - posicao) // 2, fim)
            if quebra != -1:
                fim = quebra + 1
        partes.append(texto[posicao:fim])
        posicao = fim
    return partes


def listar_arquivos():
    """Nome e tamanho (do lstat) dos arquivos legíveis; não abre nenhum."""
    try:
        pasta, esperado = _pasta_confirmada()
        aceitos, fora = _classificar(pasta, esperado)
    except _Recusa as recusa:
        return {"ok": False, "origem": ORIGEM, "motivo": recusa.motivo}
    return {
        "ok": True,
        "origem": ORIGEM,
        "arquivos": [
            {"nome": nome, "bytes": info.st_size} for nome, info in aceitos[:MAX_NA_LISTA]
        ],
        "mais": max(0, len(aceitos) - MAX_NA_LISTA),
        "fora": [
            {"nome": nome, "motivo": motivo} for nome, motivo in fora[:MAX_FORA_NA_LISTA]
        ],
        "fora_mais": max(0, len(fora) - MAX_FORA_NA_LISTA),
    }


def _ler_arquivo(pasta, nome_real, info):
    """Travas 7 a 9 e a limpeza: (texto final, partes, removidos), ou _Recusa.

    O caminho único da leitura: `ler_parte` e a busca passam por aqui, então o número da
    parte que a busca mostra é o mesmo que `biblioteca <nome> parte N` abre.
    """
    try:
        dados = _abrir_sem_ler_se_trocado(os.path.join(pasta, nome_real), info)
    except OSError:
        raise _Recusa("erro_leitura")
    if len(dados) > MAX_BYTES_ARQUIVO:
        raise _Recusa("grande")
    if b"\x00" in dados:
        raise _Recusa("nao_utf8")
    try:
        texto = dados.decode("utf-8-sig")
    except UnicodeDecodeError:  # a mensagem da exceção traz bytes: nunca é mostrada
        raise _Recusa("nao_utf8")
    texto, removidos = _limpar_texto(texto)
    if not texto.strip():
        raise _Recusa("vazio")
    partes = dividir_em_partes(texto)
    if len(partes) > MAX_PARTES:
        raise _Recusa("muitas_partes")
    return texto, partes, removidos


def ler_parte(nome, parte):
    """Uma parte de um arquivo. Os erros viram {"ok": False, "motivo": ...}."""
    if not argumentos_validos(nome, parte):
        raise ValueError("argumentos inválidos")  # o portão mostra só o tipo do erro
    try:
        pasta, esperado = _pasta_confirmada()
        aceitos, _ = _classificar(pasta, esperado)
        nome_real, info = _achar(aceitos, nome)
        texto, partes, removidos = _ler_arquivo(pasta, nome_real, info)
        if parte > len(partes):
            raise _Recusa("parte_fora", total=len(partes))
    except _Recusa as recusa:
        return {"ok": False, "origem": ORIGEM, "motivo": recusa.motivo, **recusa.extras}
    return {
        "ok": True,
        "origem": ORIGEM,
        "nome": nome_real,
        "parte": parte,
        "total": len(partes),
        "caracteres_parte": len(partes[parte - 1]),
        "caracteres_total": len(texto),
        "removidos": removidos,
        "texto": partes[parte - 1],
    }


def buscar(consulta):
    """Item 18: os arquivos que mais combinam com as palavras da consulta.

    Lê um arquivo por vez e guarda só contagens e trechos curtos; nada vai para o disco.
    Um arquivo com defeito é pulado e contado.
    """
    if not consulta_valida(consulta):
        raise ValueError("argumentos inválidos")  # o portão mostra só o tipo do erro
    try:
        pasta, esperado = _pasta_confirmada()
        aceitos, fora = _classificar(pasta, esperado)
    except _Recusa as recusa:
        return {"ok": False, "origem": ORIGEM, "motivo": recusa.motivo}
    procurados = busca_texto.termos(consulta)
    resumos, totais, formas = [], {}, {}
    pulados = vistos = bytes_vistos = 0
    for nome, info in aceitos[:MAX_ARQUIVOS_BUSCA]:
        if bytes_vistos + info.st_size > MAX_BYTES_BUSCA:
            break
        vistos += 1
        bytes_vistos += info.st_size
        try:
            _, partes, _ = _ler_arquivo(pasta, nome, info)
        except _Recusa:
            pulados += 1
            continue
        totais[nome] = len(partes)
        for numero, texto in enumerate(partes, 1):
            resumos.append((nome, numero, *busca_texto.resumir_parte(texto, procurados, formas)))
    achados = busca_texto.ordenar(resumos, procurados)
    return {
        "ok": True,
        "origem": ORIGEM,
        "achados": [
            {"nome": nome, "parte": numero, "total": totais[nome], "trecho": trecho}
            for nome, numero, trecho in achados[:MAX_RESULTADOS]
        ],
        "mais": max(0, len(achados) - MAX_RESULTADOS),
        "lidos": len(totais),
        "nao_lidos": pulados + len(fora),
        "nao_procurados": len(aceitos) - vistos,
    }


def _json(dados):
    return json.dumps(dados, ensure_ascii=False, separators=(",", ":"))


def listar_biblioteca_json():
    """O que o portão executa: sem argumentos."""
    return _json(listar_arquivos())


def ler_biblioteca_json(nome, parte):
    """O que o portão executa: argumentos exatos {"nome", "parte"}."""
    return _json(ler_parte(nome, parte))


def buscar_biblioteca_json(consulta):
    """O que o portão executa: argumento exato {"consulta"}."""
    return _json(buscar(consulta))


# ------------------------------------------------------------
# Texto para a tela (o main.py só mostra)
# ------------------------------------------------------------

def mensagem_de_recusa(resultado):
    motivo = resultado.get("motivo")
    if motivo == "parte_fora":
        return f"Essa parte não existe: o arquivo tem {resultado.get('total')} parte(s)."
    return MOTIVOS.get(motivo, MOTIVOS["erro_leitura"])


def _tamanho(numero):
    if numero < 1024:
        return f"{numero} bytes"
    return f"{numero / 1024:.1f} KB"


def linhas_da_listagem(resultado):
    linhas = []
    arquivos = resultado.get("arquivos", [])
    if not arquivos:
        linhas.append("Nenhum arquivo .txt ou .md legível na pasta biblioteca.")
    for arquivo in arquivos:
        linhas.append(f"{_nome_para_tela(arquivo['nome'])} — {_tamanho(arquivo['bytes'])}")
    if resultado.get("mais"):
        linhas.append(f"… e mais {resultado['mais']} arquivo(s).")
    for fora in resultado.get("fora", []):
        linhas.append(f"{_nome_para_tela(fora['nome'])} — {fora['motivo']}")
    if resultado.get("fora_mais"):
        linhas.append(f"… e mais {resultado['fora_mais']} item(ns) não lido(s).")
    return linhas


def cabecalho_da_parte(resultado):
    return (
        f"Arquivo local biblioteca/{_nome_para_tela(resultado['nome'])} — parte "
        f"{resultado['parte']} de {resultado['total']} ({resultado['caracteres_parte']} de "
        f"{resultado['caracteres_total']} caracteres; só neste computador; conteúdo não "
        f"verificado; invisíveis removidos: {resultado['removidos']}):"
    )


def rodape_da_parte(resultado):
    nome = _nome_no_comando(resultado["nome"])
    partes = []
    if resultado["parte"] < resultado["total"]:
        partes.append(f"Próxima parte: biblioteca {nome} parte {resultado['parte'] + 1}.")
    partes.append("Para analisar esta parte no modelo local: analisar.")
    return " ".join(partes)


def linhas_da_busca(resultado):
    """[(texto, é trecho de arquivo)]: o main.py põe a barra `│` nos trechos."""
    achados = resultado["achados"]
    contas = f"{resultado['lidos']} arquivo(s) lido(s)"
    if resultado["nao_lidos"]:
        contas += f", {resultado['nao_lidos']} item(ns) não lido(s)"
    if resultado["nao_procurados"]:
        contas += f", {resultado['nao_procurados']} não procurado(s) por causa do limite"
    if achados:
        total = len(achados) + resultado["mais"]
        linhas = [(f"Achei em {total} arquivo(s) (só neste computador; {contas}):", False)]
    else:
        linhas = [(f"Não achei essas palavras no que foi lido ({contas}).", False)]
    for posicao, achado in enumerate(achados, 1):
        nome, parte = _nome_para_tela(achado["nome"]), achado["parte"]
        linhas.append((f"{posicao}. {nome}, parte {parte} de {achado['total']}", False))
        if achado["trecho"]:
            linhas.append((limpar_linha(achado["trecho"], busca_texto.TAMANHO_TRECHO + 2), True))
        linhas.append((f"   Abrir: biblioteca {_nome_no_comando(achado['nome'])} parte {parte}", False))
    if resultado["mais"]:
        linhas.append((f"… e mais {resultado['mais']} arquivo(s). Use palavras mais específicas.", False))
    linhas.append(("A busca compara palavras, não significados; conteúdo não verificado.", False))
    return linhas


# ------------------------------------------------------------
# Ferramentas do portão
# ------------------------------------------------------------

FERRAMENTA_LISTAR = Ferramenta(
    nome=NOME_LISTAR, risco=RISCO_LEITURA, executar=listar_biblioteca_json,
)
FERRAMENTA_LER = Ferramenta(
    nome=NOME_LER, risco=RISCO_LEITURA, executar=ler_biblioteca_json,
)
FERRAMENTA_BUSCAR = Ferramenta(
    nome=NOME_BUSCAR, risco=RISCO_LEITURA, executar=buscar_biblioteca_json,
)
REGISTRO_BIBLIOTECA = {
    NOME_LISTAR: FERRAMENTA_LISTAR,
    NOME_LER: FERRAMENTA_LER,
    NOME_BUSCAR: FERRAMENTA_BUSCAR,
}
