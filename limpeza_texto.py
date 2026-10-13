"""Limpeza de texto externo, num só lugar (T23).

Todo texto que vem de fora (pesquisa web, páginas, artigos, verificador,
nomes de processos, experiências) passa por uma destas funções antes de ser
mostrado ou enviado a um modelo. Ter uma só cópia evita que um módulo fique
com uma regra mais fraca do que os outros.

Este arquivo só importa `re` e `unicodedata` (um teste confere): não importa
modelos, rede, memória, portão nem outros módulos do QUANTUM. O
`autorizacao.py` tem uma cópia própria de propósito e NÃO importa este arquivo.

Arquivo que governa o sistema: decide o que chega à tela e ao modelo.
"""

import re
import unicodedata

# Sequências de escape do terminal: CSI (cores, limpar tela...) e OSC (título,
# hyperlink...). A sequência é removida inteira, não só o byte ESC.
PADRAO_ESCAPE_TERMINAL = re.compile(
    r"\x1b\[[0-?]*[ -/]*[@-~]"  # CSI (cores, limpar tela...)
    r"|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)?"  # OSC (título, hyperlink...)
)

# Juntores de largura zero: invisíveis, mas necessários em emojis compostos e
# em algumas escritas (ex.: persa), por isso as telas os preservam.
JUNTORES = frozenset({"\u200c", "\u200d"})


def limpar_linha(texto, limite, reticencias=False):
    """Texto de uma linha só: sem escapes, sem controles, sem invisíveis.

    - lê no máximo `limite * 2` caracteres;
    - remove sequências de escape inteiras (CSI e OSC);
    - controle (Cc, como TAB e quebra de linha) vira espaço;
    - formatação invisível (Cf) some, menos os juntores;
    - junta espaços repetidos e tira os das pontas;
    - corta em `limite` caracteres (com `reticencias=True`, o corte vira
      `limite - 1` caracteres mais "…").
    """
    texto = str(texto)[: limite * 2]
    texto = PADRAO_ESCAPE_TERMINAL.sub("", texto)
    caracteres = []
    for caractere in texto:
        categoria = unicodedata.category(caractere)
        if categoria == "Cc":
            caracteres.append(" ")
        elif categoria == "Cf" and caractere not in JUNTORES:
            continue
        else:
            caracteres.append(caractere)
    limpo = " ".join("".join(caracteres).split())
    if reticencias:
        return limpo[: limite - 1] + "…" if len(limpo) > limite else limpo
    return limpo[:limite]


def limpar_paragrafos(texto, limite):
    """Sanitiza a resposta web preservando parágrafos e listas."""
    texto = texto[:limite * 2]
    texto = texto.replace("\r\n", "\n").replace("\r", "\n")
    texto = texto.replace("\u2028", "\n").replace("\u2029", "\n")
    texto = PADRAO_ESCAPE_TERMINAL.sub("", texto)

    caracteres = []
    for caractere in texto:
        categoria = unicodedata.category(caractere)
        if caractere == "\n" or caractere in JUNTORES:
            caracteres.append(caractere)
        elif categoria == "Cc":
            caracteres.append(" ")
        elif categoria == "Cf":
            continue
        else:
            caracteres.append(caractere)

    linhas = []
    for linha in "".join(caracteres).split("\n"):
        linha = " ".join(linha.split())
        if linha or (linhas and linhas[-1]):
            linhas.append(linha)
    return "\n".join(linhas).strip()[:limite]


# Escapes na resposta do chat. Diferente de PADRAO_ESCAPE_TERMINAL, as sequências
# de texto (OSC, DCS, SOS, PM e APC) acabam no fim da linha quando não têm
# terminador: um `\x1b]0;...` solto não apaga o resto da resposta.
PADRAO_ESCAPE_CHAT = re.compile(
    r"(?:\x1b\[|\x9b)[0-?]*[ -/]*[@-~]"  # CSI, 7 e 8 bits (cores, limpar tela...)
    r"|(?:\x1b[\]PX^_]|[\x90\x98\x9d\x9e\x9f])"  # OSC, DCS, SOS, PM, APC (7 e 8 bits)
    r"[^\x07\x1b\x9c\n]*(?:\x07|\x1b\\|\x9c)?"  # até BEL, ST ou o fim da linha
)


def limpar_resposta_chat(texto):
    """Resposta de modelo pronta para a tela, SEM achatar a indentação.

    - remove sequências de escape inteiras (CSI, OSC, DCS, SOS, PM, APC);
    - `\\r`, `\\r\\n`, U+0085, U+2028, U+2029, VT e FF viram quebra de linha (um
      `\\r` sozinho faria o terminal reescrever a linha);
    - controles (Cc) somem, menos a quebra de linha e o TAB;
    - formatação invisível (Cf, inclusive os controles de direção e as tags
      Unicode) some, menos os juntores de emoji;
    - surrogate solto (Cs), uso privado (Co) e não atribuído (Cn) somem: um
      surrogate solto derrubaria o `print` (como na `limpar_para_modelo`);
    - NÃO junta espaços, NÃO tira o recuo, NÃO mexe nas linhas em branco e
      NÃO corta o tamanho: código e listas saem como o modelo escreveu.
    """
    texto = str(texto)
    texto = texto.replace("\r\n", "\n").replace("\r", "\n")
    for separador in ("\x85", "\x0b", "\x0c", "\u2028", "\u2029"):
        texto = texto.replace(separador, "\n")
    texto = PADRAO_ESCAPE_CHAT.sub("", texto)
    caracteres = []
    for caractere in texto:
        if caractere == "\n" or caractere == "\t" or caractere in JUNTORES:
            caracteres.append(caractere)
            continue
        if unicodedata.category(caractere) in {"Cc", "Cf", "Cs", "Co", "Cn"}:
            continue
        caracteres.append(caractere)
    return "".join(caracteres)


def limpar_para_modelo(texto):
    """Remove controles e caracteres invisíveis; devolve também a contagem."""
    texto = unicodedata.normalize("NFKC", texto)
    limpo = []
    removidos = 0
    marcas = 0
    for caractere in texto:
        codigo = ord(caractere)
        categoria = unicodedata.category(caractere)
        if (
            categoria in {"Cf", "Co", "Cn", "Cs"}
            or 0xFE00 <= codigo <= 0xFE0F
            or 0xE0100 <= codigo <= 0xE01EF
            or codigo in {0x200C, 0x200D}
        ):
            removidos += 1
            marcas = 0
            continue
        if categoria == "Mn":
            if marcas >= 2:
                removidos += 1
                continue
            marcas += 1
        else:
            marcas = 0
        limpo.append(caractere)
    return "".join(limpo), removidos


def caractere_perigoso(caractere):
    """Controle, formatação invisível e seletores de variação."""
    codigo = ord(caractere)
    if 0xFE00 <= codigo <= 0xFE0F or 0xE0100 <= codigo <= 0xE01EF:
        return True
    return unicodedata.category(caractere) in {"Cc", "Cf"}


def tem_invisiveis(texto):
    """True se o texto tem controle (Cc), formatação invisível (Cf) ou espaço.

    Não pega todo invisível: seletores de variação, U+034F, U+3164, U+2800 e
    caracteres de uso privado não são Cc nem Cf. Serve para RECUSAR (links),
    nunca para limpar: limpar um link e aceitá-lo
    mudaria o endereço (o ZWSP some e "exa<ZWSP>mple.com" viraria
    "example.com").
    """
    return any(
        caractere.isspace() or unicodedata.category(caractere) in {"Cc", "Cf"}
        for caractere in str(texto)
    )
