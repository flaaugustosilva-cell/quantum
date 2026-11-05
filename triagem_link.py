"""T31 (Leva 1): triagem de link por regras fixas, só alerta, nunca "seguro".

Arquivo que governa o sistema (D14 do desenho `docs/t31_seguranca_malware.md`): decide o que
aparece na simulação do `ler` e na tela sobre um link.

`triar(url)` é função pura: olha só o TEXTO do link. Sem rede, sem DNS, sem disco, sem
modelo. Não abre nem baixa nada. Os alertas informam; a decisão continua com o Flavio.
Este módulo só importa a biblioteca padrão e `autorizacao` (um teste confere).
"""

import ipaddress
import json
import re
from urllib.parse import parse_qsl, unquote, urlsplit

from autorizacao import RISCO_LEITURA, Ferramenta

NOME_FERRAMENTA = "triar_link"
ORIGEM = "triagem_link"
MAX_URL = 2048

TEXTO_USO = "Use: checar link <link completo>   (exemplo: checar link https://exemplo.org/pagina)"
FRASE_FIXA = (
    "A triagem só olha o texto do link; ela não sabe a reputação do site. "
    "Sem alerta não quer dizer que o site é seguro."
)
TEXTO_SEM_ALERTA = "Nenhum alerta das regras fixas."
TEXTO_LINK_SENSIVEL = (
    "Este link tem dado de acesso (usuário, senha ou chave): não o abra nem o envie a ninguém."
)
TEXTO_LINK_ESCONDIDO = "O link tem caractere escondido: não o abra."
TEXTO_LINK_PESSOAL = (
    "O link parece ter dado pessoal ou chave (CPF, e-mail, telefone, senha ou nome salvo): "
    "não o envie a ninguém. Nada foi registrado."
)
# Nomes de parâmetro que costumam levar acesso; vale para a consulta e para o fragmento (#...).
_NOMES_SENSIVEIS = (
    "key", "token", "senha", "password", "passwd", "pwd", "pass", "secret", "chave", "sig",
    "signature", "auth", "session", "code", "jwt", "otp", "credential", "bearer",
)

ENCURTADORES = frozenset({
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd", "ow.ly", "buff.ly", "rebrand.ly",
    "cutt.ly", "shorturl.at", "tiny.cc", "rb.gy", "s.id", "encurtador.com.br", "l1nq.com",
})
_PEDACOS_DE_DOMINIO = frozenset({"com", "net", "org", "gov", "edu", "br"})
EXTENSOES_PROGRAMA = frozenset({
    "exe", "msi", "bat", "cmd", "com", "scr", "pif", "ps1", "vbs", "vbe", "js", "jse", "wsf",
    "wsh", "hta", "cpl", "jar", "lnk", "reg", "dll", "appx", "msix", "apk",
})
EXTENSOES_COMPACTADO = frozenset({"zip", "rar", "7z", "iso", "img", "vhd", "vhdx"})
_PARTES_NUMERICAS = re.compile(r"(?:0x[0-9a-f]+|\d+)(?:\.(?:0x[0-9a-f]+|\d+)){0,3}")
_CODIGO_PERCENTUAL = re.compile(r"%[0-9a-fA-F]{2}")
_SEGURO_NO_TEXTO = re.compile(r"[^a-z0-9.\-]")

# Texto curto de cada código (para a simulação do `ler`).
CURTO = {
    "L1": "sem cadeado (http)",
    "L2": "endereço é um número",
    "L3": "nome do site com letras especiais",
    "L4": "link encurtado",
    "L5": "nome imita outro domínio",
    "L6": "porta fora do comum",
    "L7": "baixa programa ou script",
    "L8": "baixa arquivo compactado",
    "L9": "domínio parece nome de arquivo",
    "L10": "tem outro link dentro",
    "L11": "muitos códigos %xx",
}

_TEXTOS = {
    "L1": "sem cadeado (http): o que você digitar no site pode ser lido no caminho",
    "L2": "o endereço é um número, não um nome de site",
    "L4": "link encurtado: não dá para ver o destino real antes de abrir",
    "L6": "porta fora do comum",
    "L7": "o link baixa um programa ou script",
    "L8": "o link baixa um arquivo compactado, que pode conter programa",
    "L9": "o domínio parece nome de arquivo",
    "L10": "o link pode mandar você para outro site",
    "L11": "o link tem muitos códigos que escondem o texto",
}


def _ascii_seguro(texto):
    return _SEGURO_NO_TEXTO.sub("?", texto.casefold())


def _forma_ascii(host):
    try:
        return host.encode("idna").decode("ascii")
    except UnicodeError:
        return host.encode("ascii", "backslashreplace").decode("ascii")


def _eh_numero(host):
    if _PARTES_NUMERICAS.fullmatch(host):
        return True
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False


def _extensao(caminho):
    ultimo = unquote(caminho).rsplit("/", 1)[-1].strip().casefold()
    if "." not in ultimo:
        return ""
    return ultimo.rsplit(".", 1)[-1]


def _tem_link_em_parametro(consulta):
    for _, valor in parse_qsl(consulta, keep_blank_values=True):
        texto = unquote(valor).casefold()
        if "http://" in texto or "https://" in texto:
            return True
    return False


def fragmento_sensivel(url):
    """True se a consulta ou o fragmento do link tem parâmetro com nome de acesso."""
    try:
        partes = urlsplit(url)
    except ValueError:
        return False
    for trecho in (partes.query, partes.fragment):
        for nome, _ in parse_qsl(trecho, keep_blank_values=True):
            if any(palavra in nome.casefold() for palavra in _NOMES_SENSIVEIS):
                return True
    return False


def analisar(url):
    """Lista de (código, texto) na ordem fixa L1 a L11. Texto que não é link dá lista vazia."""
    if not isinstance(url, str) or not url or len(url) > MAX_URL:
        return []
    try:
        partes = urlsplit(url)
        host = (partes.hostname or "").casefold().rstrip(".")
        try:
            porta = partes.port
        except ValueError:
            porta = -1
    except ValueError:
        return []
    if not host:
        return []

    achados = []
    if partes.scheme.casefold() == "http":
        achados.append(("L1", _TEXTOS["L1"]))
    if _eh_numero(host):
        achados.append(("L2", _TEXTOS["L2"]))
    forma_ascii = _forma_ascii(host)
    if any(ord(c) > 127 for c in host) or any(
        rotulo.startswith("xn--") for rotulo in host.split(".")
    ):
        achados.append((
            "L3",
            "o nome do site tem letras especiais; pode imitar outro site: "
            f"{_ascii_seguro(forma_ascii)}",
        ))
    sem_www = host[4:] if host.startswith("www.") else host
    if host in ENCURTADORES or sem_www in ENCURTADORES:
        achados.append(("L4", _TEXTOS["L4"]))
    rotulos = forma_ascii.split(".")
    if not _eh_numero(host) and len(rotulos) > 2 and any(
        r in _PEDACOS_DE_DOMINIO for r in rotulos[:-2]
    ):
        verdadeiro = _ascii_seguro(".".join(rotulos[-2:]))
        achados.append((
            "L5", f"o nome imita outro domínio; o site de verdade é {verdadeiro}",
        ))
    if porta is not None and porta not in (80, 443):
        achados.append(("L6", _TEXTOS["L6"]))
    extensao = _extensao(partes.path)
    if extensao in EXTENSOES_PROGRAMA:
        achados.append(("L7", _TEXTOS["L7"]))
    elif extensao in EXTENSOES_COMPACTADO:
        achados.append(("L8", _TEXTOS["L8"]))
    if rotulos[-1] in ("zip", "mov"):
        achados.append(("L9", _TEXTOS["L9"]))
    if _tem_link_em_parametro(partes.query):
        achados.append(("L10", _TEXTOS["L10"]))
    ascii_codificado = [c for c in _CODIGO_PERCENTUAL.findall(url) if int(c[1:], 16) < 0x80]
    if len(ascii_codificado) >= 10 or "%25" in url:
        achados.append(("L11", _TEXTOS["L11"]))
    return achados


def triar(url):
    """Só os códigos, em ordem fixa."""
    return tuple(codigo for codigo, _ in analisar(url))


def linha_simulacao(url):
    """Linha da simulação do `ler` (e da janela de autorização)."""
    achados = analisar(url)
    if not achados:
        return "Triagem local do link: nenhum alerta das regras fixas (não quer dizer que é seguro)"
    return "Triagem local do link: " + "; ".join(
        f"{codigo} {CURTO[codigo]}" for codigo, _ in achados
    )


def linhas_da_tela(resultado):
    """Linhas de texto do resultado do portão, para a tela (o `main.py` só as mostra)."""
    linhas = ["Triagem local do link (regras fixas; nada foi enviado):"]
    achados = resultado.get("alertas", [])
    if not achados:
        linhas.append(f"  {TEXTO_SEM_ALERTA}")
    for alerta in achados:
        linhas.append(f"  ⚠ {alerta['codigo']} {alerta['texto']}")
    linhas.append(FRASE_FIXA)
    return linhas


def linha_alertas_das_fontes(links):
    """Linha 'Alertas nos links acima' para uma lista de (rótulo, link); vazia se não há alerta."""
    partes = []
    for rotulo, link in links:
        try:
            achados = analisar(link)
        except Exception:  # link vindo da internet nunca derruba a exibição da fonte
            continue
        if achados:
            partes.append(f"{rotulo}, " + " e ".join(CURTO[c] for c, _ in achados))
    if not partes:
        return ""
    return (
        "Alertas nos links acima: " + "; ".join(partes)
        + " (sem alerta não quer dizer que o link é seguro)"
    )


_COMANDO = re.compile(r"checar\s+link\s+(\S+)", re.IGNORECASE)
_COMANDO_QUASE = re.compile(r"checar\s+link\b.*", re.IGNORECASE | re.DOTALL)


def interpretar_comando(entrada):
    """('link', texto) para `checar link <link>`; ('uso', None) para formas incompletas; None."""
    if not isinstance(entrada, str):
        return None
    texto = entrada.strip()
    achou = _COMANDO.fullmatch(texto)
    if achou:
        return ("link", achou.group(1))
    if _COMANDO_QUASE.fullmatch(texto):  # sem limite de tamanho: nunca vai ao modelo
        return ("uso", None)
    return None


def triar_link_json(url):
    """O que o portão executa. O `main.py` valida o link ANTES de propor."""
    if (
        not isinstance(url, str) or not url or len(url) > MAX_URL
        or any(c.isspace() for c in url)
    ):
        raise ValueError("link inválido")
    return json.dumps(
        {
            "origem": ORIGEM,
            "alertas": [{"codigo": c, "texto": t} for c, t in analisar(url)],
        },
        ensure_ascii=False, separators=(",", ":"),
    )


FERRAMENTA_TRIAR_LINK = Ferramenta(
    nome=NOME_FERRAMENTA, risco=RISCO_LEITURA, executar=triar_link_json,
)
REGISTRO_TRIAGEM = {NOME_FERRAMENTA: FERRAMENTA_TRIAR_LINK}
