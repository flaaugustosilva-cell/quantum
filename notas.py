"""T29: criar uma nota nova em `notas/` (a primeira ferramenta de alteração), reversível.

Arquivo que governa o sistema (D13 do desenho `docs/t29_ferramenta_alteracao.md`): é o único
módulo que cria e apaga arquivo fora dos registros do próprio QUANTUM.

O que este módulo faz:
- `criar_nota` (risco `alteracao_reversivel`, `{"nome", "conteudo"}`): cria UM arquivo novo
  `notas/<nome>.md` com o texto que o Flavio digitou, depois do `sim` do portão;
- `verificar`: confere o arquivo gravado (tamanho e SHA-256) contra o texto APROVADO;
- `reverter`: apaga a nota que esta sessão criou, só se ela ainda for idêntica ao recibo.

O que ele nunca faz: sobrescrever, renomear, mover ou acrescentar a um arquivo; criar pasta;
gravar fora de `notas/` ou em subpasta; apagar algo que não seja a nota do recibo; ler a pasta
`notas/` para mostrar ou enviar; usar o nome digitado como caminho antes de passar pela regra
do nome; mostrar a mensagem de uma exceção; importar rede, modelo, memória ou `main`.

As ÚNICAS funções que escrevem ou apagam são `_criar_exclusivo` e `_apagar_se_igual` (a lista
`GRAVACAO_PERMITIDA` da regra R4 em `auditoria_codigo.py` as nomeia; um teste confere).
Só importa a biblioteca padrão, `autorizacao` e `caminhos_dados`.
"""

import hashlib
import os
import re
import stat
import unicodedata

from autorizacao import RISCO_REVERSIVEL, Ferramenta
import caminhos_dados

NOME_FERRAMENTA = "criar_nota"
COMANDO = "criar nota"
PASTA_NOTAS = "notas"
EXTENSAO = ".md"

MAX_NOME = 40
MAX_CARACTERES = 1500
MAX_LINHAS = 30
MAX_NOTAS_POR_SESSAO = 20

_PADRAO_NOME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,39}", re.ASCII)
_PADRAO_SHA256 = re.compile(r"[0-9a-f]{64}", re.ASCII)
_RESERVADOS = frozenset(
    {"con", "prn", "aux", "nul"}
    | {f"com{n}" for n in "123456789"}
    | {f"lpt{n}" for n in "123456789"}
)
_REPARSE_POINT = 0x400  # FILE_ATTRIBUTE_REPARSE_POINT (atalho/junção do Windows)

TEXTO_USO = "Para criar uma nota, digite exatamente: criar nota <nome>  (ex.: criar nota fotossintese)"


class NotaErro(Exception):
    """Base dos erros da T29. O NOME da classe é o que a auditoria e a tela mostram."""


class PastaNaoExiste(NotaErro):
    pass


class PastaInvalida(NotaErro):
    pass


class NomeInvalido(NotaErro):
    pass


class TextoInvalido(NotaErro):
    pass


class NotaJaExiste(NotaErro):
    pass


class LimiteDeNotas(NotaErro):
    pass


class NotaSumiu(NotaErro):
    pass


class NotaMudou(NotaErro):
    pass


class NotaNaoEhArquivoComum(NotaErro):
    pass


class ReciboInvalido(NotaErro):
    pass


class NotaIncompleta(NotaErro):
    pass


# Frase para cada erro (a tela só mostra estas, nunca a mensagem de uma exceção).
MENSAGENS = {
    "PastaNaoExiste": (
        "A pasta notas não existe. Crie-a você mesmo: no PowerShell, na pasta do QUANTUM, "
        "digite mkdir notas"
    ),
    "PastaInvalida": "A pasta notas é um atalho, uma junção ou não é uma pasta comum; nada foi feito.",
    "NomeInvalido": "Nome de nota inválido.",
    "TextoInvalido": "Texto da nota inválido.",
    "NotaJaExiste": "Já existe um arquivo com esse nome em notas; nada foi criado nem mudado.",
    "LimiteDeNotas": f"Limite de {MAX_NOTAS_POR_SESSAO} notas por sessão; reinicie o QUANTUM para criar mais.",
    "NotaSumiu": "A nota não está mais lá; nada foi apagado.",
    "NotaMudou": (
        "A nota mudou desde que foi criada; nada foi apagado. Se quiser, apague-a você mesmo."
    ),
    "NotaNaoEhArquivoComum": (
        "O item notas/<nome>.md não é um arquivo comum (pode ser um atalho); nada foi apagado."
    ),
    "ReciboInvalido": "O recibo da nota não é válido; nada foi apagado.",
    "NotaIncompleta": (
        "A criação falhou e não consegui remover o arquivo incompleto; confira a pasta notas "
        "e apague-o você mesmo."
    ),
}


def mensagem_do_erro(texto):
    """Frase fixa para o nome de um erro da T29 achado em `texto`, ou None."""
    if not isinstance(texto, str):
        return None
    for nome, frase in MENSAGENS.items():
        if re.search(rf"\b{nome}\b", texto):
            return frase
    return None


# ------------------------------------------------------------
# Nome e forma do texto (D4)
# ------------------------------------------------------------

def nome_valido(nome):
    """True se `nome` (sem extensão) obedece à regra do nome."""
    return (
        isinstance(nome, str)
        and _PADRAO_NOME.fullmatch(nome) is not None
        and nome.casefold() not in _RESERVADOS
    )


def nome_do_comando(digitado):
    """Tira um `.md` opcional do nome digitado. Devolve (nome, None) ou (None, motivo)."""
    if not isinstance(digitado, str) or not digitado:
        return None, "Digite o nome da nota. " + TEXTO_USO
    nome = digitado[:-3] if digitado.casefold().endswith(EXTENSAO) else digitado
    if nome_valido(nome):
        return nome, None
    motivo = (
        f"Nome inválido: use de 1 a {MAX_NOME} letras sem acento, algarismos, - ou _ "
        "(começando por letra ou algarismo), sem barra, ponto, espaço nem dois-pontos; "
        "nomes reservados do Windows (CON, NUL, COM1…) também não valem."
    )
    return None, motivo


# Marcas e letras que o terminal mostra como vazio, mas não são da categoria "C".
_PARECE_INVISIVEL = frozenset("͏ᅟᅠ⠀ㅤﾠ")


def _caractere_proibido(c):
    if c == "\n":
        return False
    categoria = unicodedata.category(c)
    return (
        categoria[0] == "C" or categoria in {"Zl", "Zp"}
        or (categoria == "Zs" and c != " ")  # espaço sem quebra e afins: o hash seria outro
        or c in _PARECE_INVISIVEL
    )


def normalizar_texto(linhas):
    """Forma normal única do texto (D4): recebe uma lista de linhas ou um texto."""
    texto = "\n".join(linhas) if isinstance(linhas, (list, tuple)) else str(linhas)
    texto = texto.replace("\r\n", "\n").replace("\r", "\n")
    partes = [linha.rstrip(" \t") for linha in texto.split("\n")]
    while partes and not partes[0]:
        partes.pop(0)
    while partes and not partes[-1]:
        partes.pop()
    return "\n".join(partes) + "\n" if partes else ""


def problema_no_texto(conteudo):
    """Texto do problema do conteúdo (já devia estar na forma normal), ou None."""
    if not isinstance(conteudo, str) or not conteudo.strip():
        return "O texto da nota está vazio."
    if "\t" in conteudo:
        return "O texto tem tabulação; use espaços (o que aparece na tela precisa ser o que é gravado)."
    if any(_caractere_proibido(c) for c in conteudo):
        return "O texto tem caractere de controle ou invisível; nada foi proposto."
    if normalizar_texto(conteudo) != conteudo:
        return "O texto não está na forma normal (espaço no fim da linha, linha vazia nas pontas ou \\r)."
    if len(conteudo) > MAX_CARACTERES:
        return f"O texto passa de {MAX_CARACTERES} caracteres."
    if conteudo.count("\n") > MAX_LINHAS:
        return f"O texto passa de {MAX_LINHAS} linhas."
    return None


def _sha256(dados):
    return hashlib.sha256(dados).hexdigest()


# ------------------------------------------------------------
# A pasta (D1) e o caminho
# ------------------------------------------------------------

def _eh_reparse(info):
    return bool(getattr(info, "st_file_attributes", 0) & _REPARSE_POINT)


def _pasta():
    return os.path.join(caminhos_dados.pasta_raiz(), PASTA_NOTAS)


def _pasta_confirmada():
    """Devolve (pasta, caminho real esperado) ou levanta o erro da pasta."""
    pasta = _pasta()
    try:
        info = os.lstat(pasta)
    except FileNotFoundError:
        raise PastaNaoExiste()
    except OSError:
        raise PastaInvalida()
    if stat.S_ISLNK(info.st_mode) or _eh_reparse(info) or not stat.S_ISDIR(info.st_mode):
        raise PastaInvalida()
    esperado = os.path.normcase(os.path.join(os.path.realpath(caminhos_dados.pasta_raiz()), PASTA_NOTAS))
    if os.path.normcase(os.path.realpath(pasta)) != esperado:
        raise PastaInvalida()
    return pasta, esperado


def _caminho_da_nota(nome):
    """Único lugar onde nome vira caminho; o nome já passou pela regra."""
    if not nome_valido(nome):
        raise NomeInvalido()
    pasta, esperado = _pasta_confirmada()
    return os.path.join(pasta, nome + EXTENSAO), esperado


def _arquivo_comum(info):
    return (
        stat.S_ISREG(info.st_mode) and not stat.S_ISLNK(info.st_mode)
        and not _eh_reparse(info) and info.st_nlink == 1
    )


def _confirmar_args(nome, conteudo):
    if not nome_valido(nome):
        raise NomeInvalido()
    if problema_no_texto(conteudo) is not None:
        raise TextoInvalido()
    try:
        return conteudo.encode("utf-8")
    except UnicodeEncodeError:
        raise TextoInvalido()


def situacao_antes(nome, criadas=0):
    """Pré-checagem do comando: None se pode seguir, ou a frase do problema. Não escreve."""
    if criadas >= MAX_NOTAS_POR_SESSAO:
        return MENSAGENS["LimiteDeNotas"]
    try:
        caminho, _ = _caminho_da_nota(nome)
        os.lstat(caminho)
    except FileNotFoundError:
        return None
    except NotaErro as erro:
        return MENSAGENS[type(erro).__name__]
    except OSError:
        return MENSAGENS["PastaInvalida"]
    return MENSAGENS["NotaJaExiste"]


# ------------------------------------------------------------
# Leitura conferida (verificação e desfazer)
# ------------------------------------------------------------

def _ler_conferido(nome, limite):
    """Lê a nota sem seguir atalho. Devolve (bytes, info do lstat) ou levanta o erro."""
    caminho, _ = _caminho_da_nota(nome)
    try:
        info = os.lstat(caminho)
    except FileNotFoundError:
        raise NotaSumiu()
    except OSError:
        raise NotaNaoEhArquivoComum()
    if not _arquivo_comum(info):
        raise NotaNaoEhArquivoComum()
    try:
        with open(caminho, "rb") as arquivo:
            atual = os.fstat(arquivo.fileno())
            if ((atual.st_dev, atual.st_ino) != (info.st_dev, info.st_ino)
                    or atual.st_nlink != 1 or not stat.S_ISREG(atual.st_mode)):
                raise NotaMudou()
            dados = arquivo.read(limite + 1)
    except FileNotFoundError:
        raise NotaSumiu()
    except NotaErro:
        raise
    except OSError:
        raise NotaNaoEhArquivoComum()
    return dados, info


# ------------------------------------------------------------
# As duas únicas funções que escrevem ou apagam (R4)
# ------------------------------------------------------------

def _criar_exclusivo(nome, dados, avisar=None):
    """Cria o arquivo NOVO `notas/<nome>.md` com `dados`. Nunca sobrescreve (O_EXCL)."""
    caminho, esperado = _caminho_da_nota(nome)
    try:
        os.lstat(caminho)
    except FileNotFoundError:
        pass
    else:
        raise NotaJaExiste()
    marcas = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    try:
        descritor = os.open(caminho, marcas, 0o600)
    except FileExistsError:
        raise NotaJaExiste()
    identidade = None
    try:
        try:
            info = os.fstat(descritor)
            identidade = (info.st_dev, info.st_ino)
            if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size != 0
                    or os.path.normcase(os.path.dirname(os.path.realpath(caminho))) != esperado):
                raise NotaNaoEhArquivoComum()
            escrito = 0
            while escrito < len(dados):
                escrito += os.write(descritor, dados[escrito:])
            os.fsync(descritor)
        finally:
            os.close(descritor)
    except BaseException as falha:
        # Só apaga o que acabou de ser criado aqui: a mesma identidade do fstat.
        apagou = False
        try:
            atual = os.lstat(caminho)
            if identidade is not None and (atual.st_dev, atual.st_ino) == identidade:
                os.remove(caminho)
                apagou = True
        except OSError:
            pass
        if not apagou:
            # O arquivo existe (o `os.open` deu certo) e não pôde ser removido com segurança.
            if avisar is not None:
                avisar("⚠️ " + MENSAGENS["NotaIncompleta"])
            if isinstance(falha, Exception):
                raise NotaIncompleta() from None
        raise


def _apagar_se_igual(nome, sha256, tamanho):
    """Apaga `notas/<nome>.md` só se ainda for idêntica (tamanho e SHA-256) ao recibo."""
    dados, info = _ler_conferido(nome, tamanho)
    if len(dados) != tamanho or _sha256(dados) != sha256:
        raise NotaMudou()
    caminho, _ = _caminho_da_nota(nome)
    try:
        agora = os.lstat(caminho)
    except OSError:
        raise NotaMudou()
    if (agora.st_dev, agora.st_ino) != (info.st_dev, info.st_ino) or not _arquivo_comum(agora):
        raise NotaMudou()
    os.remove(caminho)


# ------------------------------------------------------------
# A ferramenta do portão
# ------------------------------------------------------------

def simular(nome, conteudo):
    dados = _confirmar_args(nome, conteudo)
    caminho, _ = _caminho_da_nota(nome)
    try:
        os.lstat(caminho)
    except FileNotFoundError:
        pass
    else:
        raise NotaJaExiste()
    linhas = [
        f"Criaria o arquivo NOVO {PASTA_NOTAS}/{nome}{EXTENSAO} (nada existente é tocado).",
        f"Tamanho: {len(dados)} bytes. SHA-256: {_sha256(dados)}",
        "Texto, exatamente como será gravado:",
        "----- início -----",
    ]
    linhas.extend(conteudo[:-1].split("\n"))
    linhas.append("----- fim -----")
    return "\n".join(linhas)


def verificar(args, resultado):
    """Compara o arquivo do disco com o texto APROVADO (não com o que a ferramenta diz)."""
    try:
        esperado = _confirmar_args(args.get("nome"), args.get("conteudo"))
        dados, _ = _ler_conferido(args["nome"], len(esperado))
    except NotaErro as erro:
        return False, MENSAGENS.get(type(erro).__name__, "a nota não confere")
    if len(dados) != len(esperado):
        return False, "o tamanho do arquivo não confere com o texto aprovado"
    if _sha256(dados) != _sha256(esperado):
        return False, "o SHA-256 do arquivo não confere com o texto aprovado"
    return True, f"{PASTA_NOTAS}/{args['nome']}{EXTENSAO} existe; tamanho e SHA-256 conferem."


def _nome_do_recibo(recibo):
    """Valida o recibo e devolve (nome, sha256, tamanho). O caminho é REMONTADO pelo nome."""
    if not isinstance(recibo, dict) or set(recibo) != {"caminho", "sha256", "tamanho"}:
        raise ReciboInvalido()
    caminho, sha256, tamanho = recibo["caminho"], recibo["sha256"], recibo["tamanho"]
    prefixo = PASTA_NOTAS + "/"
    if (not isinstance(caminho, str) or not caminho.startswith(prefixo)
            or not caminho.endswith(EXTENSAO)):
        raise ReciboInvalido()
    nome = caminho[len(prefixo):-len(EXTENSAO)]
    if (not nome_valido(nome) or not isinstance(sha256, str)
            or _PADRAO_SHA256.fullmatch(sha256) is None
            or not isinstance(tamanho, int) or isinstance(tamanho, bool)
            or not 0 < tamanho <= MAX_CARACTERES * 4):
        raise ReciboInvalido()
    return nome, sha256, tamanho


def reverter(recibo):
    nome, sha256, tamanho = _nome_do_recibo(recibo)
    _apagar_se_igual(nome, sha256, tamanho)
    return f"Nota {PASTA_NOTAS}/{nome}{EXTENSAO} apagada (estava como foi criada)."


class EstadoNotas:
    """Conta as notas criadas na sessão (D9). Só na memória."""

    def __init__(self):
        self.criadas = 0


def registro_criar_nota(avisar=None):
    """O registro com a ferramenta `criar_nota` e o contador da sessão.

    `avisar(texto)` mostra na tela o aviso de arquivo incompleto que não pôde ser removido.
    """
    estado = EstadoNotas()

    def simular_nota(nome, conteudo):
        if estado.criadas >= MAX_NOTAS_POR_SESSAO:
            raise LimiteDeNotas()
        return simular(nome, conteudo)

    def executar(nome, conteudo):
        if estado.criadas >= MAX_NOTAS_POR_SESSAO:
            raise LimiteDeNotas()
        dados = _confirmar_args(nome, conteudo)
        _criar_exclusivo(nome, dados, avisar)
        estado.criadas += 1
        caminho = f"{PASTA_NOTAS}/{nome}{EXTENSAO}"
        return {
            "caminho": caminho,
            "recibo": {"caminho": caminho, "sha256": _sha256(dados), "tamanho": len(dados)},
        }

    registro = {
        NOME_FERRAMENTA: Ferramenta(
            nome=NOME_FERRAMENTA, risco=RISCO_REVERSIVEL, executar=executar,
            simular=simular_nota, verificar=verificar, reverter=reverter,
        )
    }
    return registro, estado
