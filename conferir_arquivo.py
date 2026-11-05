"""T31 (Leva 2): `conferir arquivo <nome>` — SHA-256, tipo pelo conteúdo e alertas de disfarce.

Arquivo que governa o sistema (D14 do desenho `docs/t31_seguranca_malware.md`): é uma LEITURA nova
fora da pasta do programa. Ampliar a pasta, o tamanho ou o que é mostrado amplia o que o QUANTUM lê.

O que faz: lê UM arquivo comum da pasta Downloads do usuário (nome sem subpasta), em modo binário, só
para calcular o SHA-256 e olhar os primeiros bytes. NUNCA mostra o conteúdo, nunca abre o arquivo por
programa, nunca executa, descompacta, move, apaga ou envia nada; não usa rede nem modelo. O hash e os
alertas só aparecem na tela (a auditoria do portão guarda a ação e o nome, nunca o hash).

Travas (D8): nome validado ANTES de qualquer acesso ao disco; pasta Downloads sem atalho, junção ou ponto
de reparse; arquivo comum, sem atalho, junção, ponto de reparse nem hard link; caminho real igual ao
esperado e FORA da pasta do programa (`dados/`, `biblioteca/`, `notas/` ficam fora de alcance); `fstat`
depois do `open` igual ao `lstat` de antes; até 4 GiB.

Só importa a biblioteca padrão, `autorizacao` e `triagem_link` (um teste confere).
"""

import hashlib
import json
import os
import re
import stat
import unicodedata
from urllib.parse import urlsplit

from autorizacao import RISCO_LEITURA, Ferramenta
from triagem_link import CURTO, EXTENSOES_COMPACTADO, EXTENSOES_PROGRAMA, analisar

NOME_FERRAMENTA = "conferir_arquivo"
ORIGEM = "conferir_arquivo"
MAX_NOME = 120
MAX_BYTES = 4 * 1024 * 1024 * 1024
BLOCO = 1024 * 1024
MAX_ZONE = 4096
_REPARSE_POINT = 0x400

# Pasta do programa (os testes trocam). A pasta lida é sempre Downloads do usuário.
PASTA_PROJETO = os.path.dirname(os.path.abspath(__file__))
# Os testes trocam esta constante por uma pasta temporária; None = Downloads de verdade.
PASTA_DOWNLOADS = None

TEXTO_USO = "Use: conferir arquivo <nome do arquivo em Downloads>   (exemplo: conferir arquivo instalador.exe)"
FRASE_FIXA = (
    "O hash é a impressão digital do arquivo. O QUANTUM não sabe se ele é malware: para conferir, copie o SHA-256 "
    "e procure-o no site do VirusTotal pelo navegador. Não envie (upload) documento pessoal: o arquivo enviado "
    "fica disponível para pesquisadores. Para verificar com o antivírus: botão direito no arquivo > Verificar "
    "com o Microsoft Defender."
)

MENSAGENS_ERRO = {
    "nome_invalido": (
        "Nome inválido. Digite só o nome do arquivo que está em Downloads, sem pasta, sem \\ / : * ? \" < > |, "
        "até 120 caracteres."
    ),
    "nao_encontrado": "Não encontrei esse arquivo em Downloads.",
    "pasta_invalida": (
        "A pasta Downloads não pôde ser confirmada (não existe, é atalho ou foi movida). Nada foi lido."
    ),
    "nao_comum": "Isso não é um arquivo comum (pode ser pasta, atalho ou link); nada foi lido.",
    "grande": "O arquivo passa de 4 GiB; nada foi lido.",
    "trocado": "O arquivo mudou enquanto era aberto; nada foi mostrado.",
    "sem_permissao": "Sem permissão para ler esse arquivo.",
    "fora": "O arquivo resolve para fora de Downloads ou para dentro da pasta do QUANTUM; nada foi lido.",
}

_PROIBIDOS_NO_NOME = set('\\/:*?"<>|')
_RESERVADOS = frozenset(
    {"con", "prn", "aux", "nul", "conin$", "conout$"}
    | {f"com{n}" for n in range(0, 10)} | {f"lpt{n}" for n in range(0, 10)}
)


class _Recusa(Exception):
    def __init__(self, codigo):
        super().__init__(codigo)
        self.codigo = codigo


# --------------------------------------------------------------------------
# Nome (validado ANTES de qualquer acesso ao disco)
# --------------------------------------------------------------------------
def nome_valido(nome):
    if not isinstance(nome, str) or not 1 <= len(nome) <= MAX_NOME:
        return False
    if nome != nome.strip() or nome.endswith(".") or nome in (".", ".."):
        return False
    for caractere in nome:
        if caractere in _PROIBIDOS_NO_NOME:
            return False
        if unicodedata.category(caractere)[0] in ("C", "Z") and caractere != " ":
            return False  # controle, invisível, separador de linha/parágrafo
    base = nome.split(".", 1)[0].rstrip(" ").casefold()
    return base not in _RESERVADOS


# --------------------------------------------------------------------------
# Disco (as únicas funções que olham e abrem)
# --------------------------------------------------------------------------
def _pasta_downloads():
    if PASTA_DOWNLOADS is not None:
        return PASTA_DOWNLOADS
    return os.path.join(os.path.expanduser("~"), "Downloads")


def _eh_reparse(info):
    return bool(getattr(info, "st_file_attributes", 0) & _REPARSE_POINT)


def _dentro(pai, filho):
    pai, filho = os.path.normcase(os.path.realpath(pai)), os.path.normcase(os.path.realpath(filho))
    try:
        return os.path.commonpath([pai, filho]) == pai
    except ValueError:
        return False


def _pasta_confirmada():
    """Trava da pasta: devolve (caminho, caminho real esperado) ou levanta _Recusa."""
    pasta = _pasta_downloads()
    try:
        info = os.lstat(pasta)
    except OSError:
        raise _Recusa("pasta_invalida")
    if stat.S_ISLNK(info.st_mode) or _eh_reparse(info) or not stat.S_ISDIR(info.st_mode):
        raise _Recusa("pasta_invalida")
    real = os.path.realpath(pasta)
    absoluto = os.path.abspath(pasta)
    esperado = os.path.join(os.path.realpath(os.path.dirname(absoluto)), os.path.basename(absoluto))
    if os.path.normcase(real) != os.path.normcase(esperado):
        raise _Recusa("pasta_invalida")  # um pedaço do caminho é atalho ou junção
    if _dentro(PASTA_PROJETO, pasta):
        raise _Recusa("fora")  # Downloads dentro da pasta do QUANTUM abriria dados/ e biblioteca/
    return pasta, os.path.normcase(real)


def _abrir_e_calcular(caminho, info):
    """A única abertura do arquivo: binário, bloco a bloco. Devolve (sha256, tamanho, primeiros bytes)."""
    try:
        arquivo_aberto = open(caminho, "rb")  # só leitura binária (a R4 aceita "rb")
    except PermissionError:
        raise _Recusa("sem_permissao")
    except OSError:
        raise _Recusa("nao_encontrado")
    with arquivo_aberto as arquivo:
        atual = os.fstat(arquivo.fileno())
        if (
            (atual.st_dev, atual.st_ino) != (info.st_dev, info.st_ino)
            or atual.st_nlink != 1
            or not stat.S_ISREG(atual.st_mode)
            or atual.st_size != info.st_size
        ):
            raise _Recusa("trocado")
        resumo, lido, inicio = hashlib.sha256(), 0, b""
        while True:
            bloco = arquivo.read(BLOCO)
            if not bloco:
                break
            if not inicio:
                inicio = bloco[:16]
            lido += len(bloco)
            if lido > MAX_BYTES:
                raise _Recusa("grande")
            resumo.update(bloco)
    return resumo.hexdigest(), lido, inicio


def _ler_marca_de_origem(caminho):
    """Fluxo `Zone.Identifier` do mesmo arquivo (até 4 KiB), ou None. Só texto de metadados."""
    try:
        with open(caminho + ":Zone.Identifier", "rb") as fluxo:
            return fluxo.read(MAX_ZONE).decode("utf-8", errors="replace")
    except OSError:
        return None


# --------------------------------------------------------------------------
# Tipo pelo conteúdo, alertas e origem (funções puras)
# --------------------------------------------------------------------------
_ASSINATURAS = (
    (b"MZ", "EXE", "programa do Windows"),
    (b"PK\x03\x04", "ZIP", "ZIP (também .docx, .xlsx, .jar, .apk)"),
    (b"%PDF", "PDF", "PDF"),
    (b"\x89PNG", "PNG", "PNG"),
    (b"\xff\xd8\xff", "JPEG", "JPEG"),
    (b"GIF8", "GIF", "GIF"),
    (b"\xd0\xcf\x11\xe0", "OLE", "documento antigo do Office (pode ter macro)"),
    (b"Rar!", "RAR", "RAR"),
    (b"7z\xbc\xaf\x27\x1c", "7Z", "7-Zip"),
    (b"#!", "SCRIPT", "script"),
)
_ESPERADO = {
    "pdf": {"PDF"}, "png": {"PNG"}, "jpg": {"JPEG"}, "jpeg": {"JPEG"}, "gif": {"GIF"},
    "zip": {"ZIP"}, "docx": {"ZIP"}, "xlsx": {"ZIP"}, "pptx": {"ZIP"}, "jar": {"ZIP"}, "apk": {"ZIP"},
    "docm": {"ZIP"}, "xlsm": {"ZIP"}, "pptm": {"ZIP"}, "rar": {"RAR"}, "7z": {"7Z"},
    "exe": {"EXE"}, "dll": {"EXE"}, "scr": {"EXE"}, "doc": {"OLE"}, "xls": {"OLE"}, "ppt": {"OLE"},
}
_EXTENSOES_MACRO = frozenset({"docm", "xlsm", "pptm", "dotm", "xlam", "xlsb"})
_EXTENSOES_DE_DOCUMENTO = frozenset({
    "pdf", "doc", "docx", "xls", "xlsx", "ppt", "pptx", "txt", "rtf", "odt", "jpg", "jpeg", "png", "gif",
    "mp3", "mp4", "zip", "csv", "html",
})
_ZONAS = {
    "0": "este computador", "1": "rede local", "2": "site confiável",
    "3": "veio da internet", "4": "veio de um site não confiável",
}
_SEGURO_NO_TEXTO = re.compile(r"[^a-z0-9.\-]")


def tipo_pelo_conteudo(inicio):
    """(código, texto) pela assinatura dos primeiros bytes."""
    for assinatura, codigo, texto in _ASSINATURAS:
        if inicio.startswith(assinatura):
            return codigo, texto
    return "?", "tipo não reconhecido"


def _extensoes(nome):
    partes = nome.casefold().split(".")
    return partes[1:] if len(partes) > 1 else []


def alertas_do_arquivo(nome, codigo_tipo, tamanho, zona):
    """Lista (código, texto) F1 a F7, em ordem fixa."""
    extensoes = _extensoes(nome)
    ultima = extensoes[-1] if extensoes else ""
    achados = []
    eh_programa = codigo_tipo == "EXE"
    if eh_programa:
        achados.append(("F1", "é um programa do Windows: só abra se veio do site oficial de quem o fez"))
    por_extensao = ultima in EXTENSOES_PROGRAMA
    if por_extensao:
        achados.append(("F2", "a extensão é de programa ou script"))
    if tamanho > 0:
        esperado = _ESPERADO.get(ultima)
        desencontro = esperado is not None and codigo_tipo not in esperado
        programa_disfarcado = eh_programa and not por_extensao  # começa com MZ, mas o nome não é de programa
        if desencontro or programa_disfarcado:
            achados.append(("F3", "o conteúdo não é o que o nome diz: sinal forte de disfarce, não abra"))
    penultima = extensoes[-2] if len(extensoes) >= 2 else ""
    muitos_espacos = bool(re.search(r" {5,}\.[^.]+$", nome))
    if (penultima in _EXTENSOES_DE_DOCUMENTO and ultima in EXTENSOES_PROGRAMA) or muitos_espacos:
        achados.append(("F4", "nome com duas extensões ou espaços escondendo o fim: truque comum para esconder um programa"))
    if ultima in EXTENSOES_COMPACTADO or codigo_tipo in ("RAR", "7Z") or (codigo_tipo == "ZIP" and ultima == "zip"):
        achados.append(("F5", "pode conter programa; o Defender confere ao abrir; desconfie de compactado com senha"))
    if ultima in _EXTENSOES_MACRO or codigo_tipo == "OLE":
        achados.append(("F6", "documento que pode ter macro: não clique em 'Habilitar conteúdo'"))
    if zona in (3, 4) and (eh_programa or por_extensao):
        achados.append(("F7", "programa baixado da internet"))
    return achados


def interpretar_marca(texto):
    """(zona int ou None, texto do site ou ''). Do HostUrl só o NOME do site, nunca caminho nem parâmetros."""
    if not isinstance(texto, str):
        return None, ""
    zona, host = None, ""
    for linha in texto.splitlines():
        chave, _, valor = linha.partition("=")
        chave, valor = chave.strip().casefold(), valor.strip()
        if chave == "zoneid" and valor.isascii() and valor.isdigit() and len(valor) <= 2 and zona is None:
            zona = int(valor)
        elif chave == "hosturl" and not host:
            try:
                nome = (urlsplit(valor).hostname or "").casefold().rstrip(".")
            except ValueError:
                nome = ""
            try:
                nome = nome.encode("idna").decode("ascii")
            except UnicodeError:
                nome = ""
            host = nome if nome and not _SEGURO_NO_TEXTO.search(nome) and len(nome) <= 80 else ""
    return zona, host


def texto_da_origem(zona, host):
    if zona is None:
        return ("sem marca de origem (o arquivo pode ter sido copiado de um pendrive ou extraído de um compactado)")
    texto = _ZONAS.get(str(zona), f"zona {zona} do Windows")
    if host:
        extras = [CURTO[c] for c, _ in analisar(f"https://{host}/") if c != "L1"]
        texto += f", site: {host}" + (f" ({'; '.join(extras)})" if extras else "")
    return texto


# --------------------------------------------------------------------------
# A ferramenta
# --------------------------------------------------------------------------
def conferir(nome):
    """Dict com o resultado, ou {"erro": codigo}. Nunca levanta por causa do arquivo."""
    if not nome_valido(nome):
        return {"origem": ORIGEM, "erro": "nome_invalido"}
    try:
        pasta, esperado = _pasta_confirmada()
        caminho = os.path.join(pasta, nome)
        try:
            info = os.lstat(caminho)
        except FileNotFoundError:
            raise _Recusa("nao_encontrado")
        except OSError:
            raise _Recusa("sem_permissao")
        if not stat.S_ISREG(info.st_mode) or stat.S_ISLNK(info.st_mode) or _eh_reparse(info) or info.st_nlink != 1 \
                or info.st_ino == 0:
            raise _Recusa("nao_comum")
        if info.st_size > MAX_BYTES:
            raise _Recusa("grande")
        if os.path.normcase(os.path.dirname(os.path.realpath(caminho))) != esperado or _dentro(PASTA_PROJETO, caminho):
            raise _Recusa("fora")
        sha256, tamanho, inicio = _abrir_e_calcular(caminho, info)
        marca = _ler_marca_de_origem(caminho)
    except _Recusa as recusa:
        return {"origem": ORIGEM, "erro": recusa.codigo}
    codigo_tipo, texto_tipo = tipo_pelo_conteudo(inicio)
    zona, host = interpretar_marca(marca) if marca is not None else (None, "")
    return {
        "origem": ORIGEM,
        "nome": nome,
        "tamanho": tamanho,
        "sha256": sha256,
        "tipo": texto_tipo,
        "origem_marca": texto_da_origem(zona, host) if marca is not None else texto_da_origem(None, ""),
        "alertas": [{"codigo": c, "texto": t} for c, t in alertas_do_arquivo(nome, codigo_tipo, tamanho, zona)],
    }


def conferir_arquivo_json(nome):
    return json.dumps(conferir(nome), ensure_ascii=False, separators=(",", ":"))


def linhas_da_tela(resultado):
    """Linhas de texto do resultado do portão, para a tela. Nunca traz conteúdo do arquivo."""
    if "erro" in resultado:
        return [MENSAGENS_ERRO.get(resultado["erro"], "Não consegui conferir esse arquivo.")]
    milhares = f"{resultado['tamanho']:,}".replace(",", ".")
    linhas = [
        f"Arquivo: {resultado['nome']} (Downloads)",
        f"Tamanho: {milhares} bytes",
        f"SHA-256: {resultado['sha256']}",
        f"Tipo pelo conteúdo: {resultado['tipo']}",
        f"Origem: {resultado['origem_marca']}",
    ]
    for alerta in resultado.get("alertas", []):
        linhas.append(f"  ⚠ {alerta['codigo']} {alerta['texto']}")
    linhas.append(FRASE_FIXA)
    return linhas


FERRAMENTA_CONFERIR_ARQUIVO = Ferramenta(
    nome=NOME_FERRAMENTA, risco=RISCO_LEITURA, executar=conferir_arquivo_json,
)
REGISTRO_CONFERIR = {NOME_FERRAMENTA: FERRAMENTA_CONFERIR_ARQUIVO}


_COMANDO = re.compile(r"conferir\s+arquivo\s+(\S.*)", re.IGNORECASE | re.DOTALL)
_COMANDO_QUASE = re.compile(r"conferir\s+arquivo\b.*", re.IGNORECASE | re.DOTALL)


def interpretar_comando(entrada):
    """('arquivo', nome) para `conferir arquivo <nome>`; ('uso', None) para `conferir arquivo` sozinho; None."""
    if not isinstance(entrada, str):
        return None
    texto = entrada.strip()
    achou = _COMANDO.fullmatch(texto)
    if achou:
        nome = achou.group(1).strip()
        if len(nome) >= 2 and nome[0] == nome[-1] and nome[0] in "\"'":
            nome = nome[1:-1].strip()
        return ("arquivo", nome)
    if _COMANDO_QUASE.fullmatch(texto):
        return ("uso", None)
    return None
