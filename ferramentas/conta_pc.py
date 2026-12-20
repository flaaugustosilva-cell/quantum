"""P6 (20/12/2026) — o PC lê a cópia central dos estudos, SÓ LEITURA.

Decisão do Flavio (cartão de 20/12): "Só leitura por agora". Este programa:
- é rodado pelo próprio Flavio no terminal (`python ferramentas/conta_pc.py`); o QUANTUM não o chama sozinho;
- baixa da ponte privada (rota GET /v1/cofre) o bloco cifrado que o celular enviou e o decifra NA MEMÓRIA
  com o código da conta, que é digitado a cada uso e nunca é gravado;
- mostra só o resumo dos estudos (o mesmo "resumo" que o backup do app já traz) e NÃO grava o conteúdo;
- NUNCA envia cópia: não existe POST aqui (teste de fonte garante).

Grava só em `dados/conta/` (autorizado no cartão): `aparelho.pem` (chave privada ECDSA P-256 deste PC, que
assina os pedidos; revogar = tirar a impressão de TOKENS_SHA256 na Cloudflare) e `ponte.json` (endereço da ponte).

Formato igual ao do app (universidade/app/conta.js): código de 32 caracteres → PBKDF2-SHA256 310 mil, sal
"quantum-conta/1" → AES-GCM 256 com dado adicional "qc/1"; gzip opcional. Assinatura QP2 igual à da ponte.
Ciclo: Perceber/Compreender; autonomia nível 0 (o Flavio roda e lê).
"""
import base64
import getpass
import gzip
import hashlib
import json
import os
import secrets
import time

FORMATO = "qc/1"
SAL = b"quantum-conta/1"
ITERACOES = 310000
ALFABETO = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
ORIGEM_APP = "https://flaaugustosilva-cell.github.io"  # a ponte só atende o endereço do app
CAMINHO_COFRE = "/v1/cofre"
PASTA_PADRAO = os.path.join("dados", "conta")
TEMPO_S = 20
MAX_RESPOSTA = 6 * 1024 * 1024


class ErroConta(Exception):
    """Erro com mensagem já pronta para o Flavio (sem segredo dentro)."""


def b64url(dados):
    return base64.urlsafe_b64encode(dados).rstrip(b"=").decode("ascii")


def de_b64url(texto):
    return base64.urlsafe_b64decode(texto + "=" * (-len(texto) % 4))


# ------------------------------------------------------------------ código e chave
def normalizar(codigo):
    texto = "".join(c for c in str(codigo or "").upper() if c.isalnum())
    return texto.replace("O", "0").replace("I", "1")


def codigo_valido(codigo):
    n = normalizar(codigo)
    return len(n) == 32 and all(c in ALFABETO for c in n)


def derivar_chave(codigo):
    if not codigo_valido(codigo):
        raise ErroConta("Código da conta inválido: são 32 letras e números, em 8 grupos de 4.")
    return hashlib.pbkdf2_hmac("sha256", normalizar(codigo).encode("ascii"), SAL, ITERACOES, 32)


def decifrar(bloco, chave):
    from cryptography.exceptions import InvalidTag
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    if not isinstance(bloco, dict) or bloco.get("f") != FORMATO:
        raise ErroConta("A cópia central está num formato desconhecido.")
    try:
        claro = AESGCM(chave).decrypt(de_b64url(bloco["iv"]), de_b64url(bloco["c"]), FORMATO.encode())
    except (InvalidTag, KeyError, ValueError, TypeError):
        raise ErroConta("A cópia central foi criada com outro código. Confira o código da conta.") from None
    if bloco.get("z"):
        claro = gzip.decompress(claro)
    return claro.decode("utf-8")


# ------------------------------------------------------------------ aparelho (chave que assina)
def carregar_aparelho(pasta=PASTA_PADRAO):
    """Lê a chave deste PC; cria uma na primeira vez (só em `pasta`)."""
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    arquivo = os.path.join(pasta, "aparelho.pem")
    if os.path.exists(arquivo):
        with open(arquivo, "rb") as f:
            chave = serialization.load_pem_private_key(f.read(), password=None)
        if not isinstance(chave, ec.EllipticCurvePrivateKey) or chave.curve.name != "secp256r1":
            raise ErroConta("O arquivo da chave deste PC não é uma chave P-256.")
        return chave, False
    os.makedirs(pasta, exist_ok=True)
    chave = ec.generate_private_key(ec.SECP256R1())
    pem = chave.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
    fd = os.open(arquivo, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(pem)
    return chave, True


def publica_crua(chave):
    from cryptography.hazmat.primitives import serialization
    return chave.public_key().public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)


def impressao(chave):
    return hashlib.sha256(publica_crua(chave)).hexdigest()


def texto_assinado(metodo, caminho, segundos, hash_corpo, nonce):
    return f"qp2\n{metodo}\n{caminho}\n{segundos}\n{nonce}\n{hash_corpo}"


def assinar(chave, metodo, caminho, corpo="", agora=None):
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature
    segundos = str(int(agora if agora is not None else time.time()))
    nonce = b64url(secrets.token_bytes(16))
    texto = texto_assinado(metodo, caminho, segundos, hashlib.sha256(corpo.encode()).hexdigest(), nonce)
    r, s = decode_dss_signature(chave.sign(texto.encode(), ec.ECDSA(hashes.SHA256())))
    assinatura = r.to_bytes(32, "big") + s.to_bytes(32, "big")
    return f"QP2 {b64url(publica_crua(chave))}.{segundos}.{nonce}.{b64url(assinatura)}"


# ------------------------------------------------------------------ ponte (só GET)
def ler_ponte(pasta=PASTA_PADRAO):
    try:
        with open(os.path.join(pasta, "ponte.json"), encoding="utf-8") as f:
            return json.load(f).get("url")
    except (OSError, ValueError, AttributeError):
        return None


def url_valida(url):
    from urllib.parse import urlsplit
    try:
        u = urlsplit(str(url).strip())
    except ValueError:
        return None
    if u.scheme != "https" or not u.hostname or u.username or u.password or u.query or u.fragment or u.port:
        return None
    return f"https://{u.hostname}"


def gravar_ponte(url, pasta=PASTA_PADRAO):
    os.makedirs(pasta, exist_ok=True)
    with open(os.path.join(pasta, "ponte.json"), "w", encoding="utf-8") as f:
        json.dump({"url": url}, f)


MENSAGENS = {
    "nao_autorizado": "Este PC ainda não está autorizado na ponte. Ponha a impressão abaixo em TOKENS_SHA256 na Cloudflare.",
    "hora_errada": "O relógio do PC está diferente da hora certa. Acerte a data e a hora automáticas.",
    "ponte_desligada": "A ponte está desligada (PONTE_LIGADA).",
    "cofre_sem_configuracao": "A cópia central ainda não foi ligada na ponte (KV COFRE).",
    "limite": "Muitas leituras seguidas. Espere um minuto.",
}


def baixar(url, chave, cliente=None):
    """GET /v1/cofre assinado. Devolve o registro {versao, em, dados} ou None se ainda não há cópia."""
    import httpx
    cabecalhos = {"authorization": assinar(chave, "GET", CAMINHO_COFRE), "origin": ORIGEM_APP}
    try:
        if cliente is None:
            with httpx.Client(timeout=TEMPO_S, follow_redirects=False, trust_env=False) as c:
                r = c.get(url + CAMINHO_COFRE, headers=cabecalhos)
        else:
            r = cliente.get(url + CAMINHO_COFRE, headers=cabecalhos)
    except httpx.HTTPError:
        raise ErroConta("Não consegui falar com a ponte (sem internet?).") from None
    if len(r.content) > MAX_RESPOSTA:
        raise ErroConta("Resposta grande demais da ponte.")
    try:
        corpo = r.json()
    except ValueError:
        corpo = {}
    if r.status_code != 200:
        raise ErroConta(MENSAGENS.get(corpo.get("erro"), f"A ponte respondeu {r.status_code}."))
    return corpo.get("cofre")


# ------------------------------------------------------------------ resumo (só na tela)
def resumir(texto_backup):
    try:
        backup = json.loads(texto_backup)
    except ValueError:
        raise ErroConta("A cópia central não tem um backup legível.") from None
    if not isinstance(backup, dict) or not isinstance(backup.get("registros"), dict):
        raise ErroConta("A cópia central não tem um backup legível.")
    linhas = [f"Cópia criada em: {backup.get('criadoEm', '?')}"]
    resumo = backup.get("resumo") if isinstance(backup.get("resumo"), dict) else {}
    for area in sorted(backup["registros"]):
        partes = resumo.get(area) if isinstance(resumo.get(area), dict) else {}
        detalhe = ", ".join(f"{k}: {v}" for k, v in partes.items() if isinstance(v, (int, float, str)))
        linhas.append(f"- {area}" + (f" ({detalhe})" if detalhe else ""))
    return linhas


def main(entrada=input, senha=getpass.getpass, mostrar=print, pasta=PASTA_PADRAO, cliente=None):
    try:
        chave, nova = carregar_aparelho(pasta)
        mostrar(f"Impressão deste PC: {impressao(chave)}")
        if nova:
            mostrar("Chave nova criada. Ponha a impressão acima em TOKENS_SHA256 na ponte (Cloudflare) antes de ler.")
        url = ler_ponte(pasta)
        if not url:
            url = url_valida(entrada("Endereço da ponte (https://...): "))
            if not url:
                raise ErroConta("Endereço inválido: use https:// e só o domínio.")
            gravar_ponte(url, pasta)
        registro = baixar(url, chave, cliente)
        if not registro:
            mostrar("Ainda não há cópia central. Crie a conta no celular primeiro.")
            return 0
        codigo = senha("Código da conta (não aparece ao digitar): ")
        texto = decifrar(registro.get("dados"), derivar_chave(codigo))
        mostrar(f"Versão {registro.get('versao')} · enviada em {registro.get('em')}")
        for linha in resumir(texto):
            mostrar(linha)
        mostrar("Nada foi gravado nem enviado. O conteúdo só existiu na memória.")
        return 0
    except ErroConta as erro:
        mostrar(str(erro))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
