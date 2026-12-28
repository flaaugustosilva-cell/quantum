"""Leva o pedido do guardião ao celular e traz a resposta (Etapa 22i, 24/12/2026; escolha do Flavio).

O guardião não tem rede; quem fala com a ponte é este módulo, no processo do QUANTUM. Ele é só um carteiro:
- o pedido sai CIFRADO para a chave do celular (a ponte e quem a controla não leem);
- a resposta (assinatura da digital, ou "recusado") volta ao guardião, que confere tudo de novo. Nada daqui autoriza;
- se a rede falha, a pergunta continua aberta na janela do guardião. Nada é tentado de novo em segredo.

Só funciona com o celular cadastrado (`dados_guardiao/celular.json`, gravado por administrador) e com este PC já ligado à
ponte (`ferramentas/conta_pc.py`). Destino único: a mesma ponte, rota /v1/guardiao. Não grava nada em disco.
Ciclo: Agir; autonomia: não muda (quem decide é o Flavio, com a digital).
"""

import base64
import json
import os
import secrets
import threading

from guardiao import auditoria as A
from guardiao import celular as C

CAMINHO = "/v1/guardiao"
ENVELOPE = "qe/1"
INTERVALO_S = 2.0
TEMPO_S = 15
DURACAO_S = 125.0                # um pouco mais que a validade dada pelo guardião; depois ele manda outro número
MAX_FALHAS = 5
AVISO_ENVIADO = "📱 O pedido também foi para o celular: use a digital, ou clique em \"Autorizar neste PC\"."
AVISO_FALHOU = "O pedido não chegou ao celular (%s). Clique em \"Autorizar neste PC\" para responder aqui."


class ErroCelular(Exception):
    """Mensagem curta, sem conteúdo do pedido."""


def cifrar(corpo, cifra_b64url):
    """AES-256-GCM com chave nova a cada pedido; a chave vai em RSA-OAEP (SHA-256, MGF1 com SHA-1, o par do Android)."""
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import padding, rsa
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    publica = serialization.load_der_public_key(base64.urlsafe_b64decode(cifra_b64url + "=" * (-len(cifra_b64url) % 4)))
    if not isinstance(publica, rsa.RSAPublicKey) or publica.key_size < 2048:
        raise ValueError("chave do celular fora do formato")
    chave, iv = secrets.token_bytes(32), secrets.token_bytes(12)
    embrulhada = publica.encrypt(chave, padding.OAEP(padding.MGF1(hashes.SHA1()), hashes.SHA256(), None))
    cifrado = AESGCM(chave).encrypt(iv, corpo.encode("utf-8"), ENVELOPE.encode())
    return {"f": ENVELOPE, "k": _b64url(embrulhada), "iv": _b64url(iv), "c": _b64url(cifrado)}


def _b64url(dados):
    return base64.urlsafe_b64encode(dados).rstrip(b"=").decode("ascii")


class Ponte:
    """POST assinado (QP2, a chave que este PC já usa) em /v1/guardiao. `cliente` simulado nos testes."""

    def __init__(self, cliente=None, pasta=None):
        from ferramentas import conta_pc
        self._c = conta_pc
        self._cliente = cliente
        self._pasta = pasta or conta_pc.PASTA_PADRAO

    def chamar(self, corpo):
        import httpx
        # Sem chave neste PC, `carregar_aparelho` criaria uma: aqui nada é criado.
        if not os.path.exists(os.path.join(self._pasta, "aparelho.pem")):
            raise ErroCelular("este PC ainda não está ligado à ponte")
        chave, _nova = self._c.carregar_aparelho(self._pasta)
        url = self._c.ler_ponte(self._pasta)
        if not url:
            raise ErroCelular("este PC ainda não está ligado à ponte")
        bruto = json.dumps(corpo, separators=(",", ":"))
        cabecalhos = {"authorization": self._c.assinar(chave, "POST", CAMINHO, bruto), "origin": self._c.ORIGEM_APP,
                      "content-type": "application/json"}
        try:
            if self._cliente is not None:
                resposta = self._cliente.post(url + CAMINHO, content=bruto.encode(), headers=cabecalhos)
            else:
                with httpx.Client(timeout=TEMPO_S, follow_redirects=False, trust_env=False) as cliente:
                    resposta = cliente.post(url + CAMINHO, content=bruto.encode(), headers=cabecalhos)
        except httpx.HTTPError:
            raise ErroCelular("sem conexão com a ponte") from None
        try:
            dados = json.loads(resposta.content[:65536])
        except ValueError:
            dados = None
        if resposta.status_code != 200 or not isinstance(dados, dict):
            raise ErroCelular("a ponte respondeu %d" % resposta.status_code)
        return dados


class Mensageiro:
    """Um pedido por vez, num fio à parte. `levar` e `retirar` nunca esperam a rede."""

    def __init__(self, avisar=None, ponte=None, pasta=None, intervalo=INTERVALO_S, duracao=DURACAO_S):
        self._avisar = avisar or (lambda texto: None)
        self._ponte = ponte
        # A pasta comum pode ser gravada pelo usuário. Nunca a use como cadastro.
        # Só a ponte injetada de testes admite uma pasta de ensaio.
        ensaio = (ponte is not None and not isinstance(ponte, Ponte) and pasta is not None
                  and os.environ.get("QUANTUM_SUITE_DE_TESTES") == "1")
        self._pasta = pasta if ensaio else (
            A.PASTA_ISOLADA if os.name == "nt" and A.PASTA_PADRAO == A.PASTA_ISOLADA else None
        )
        self._intervalo = intervalo
        self._duracao = duracao
        self._trava = threading.Lock()
        self._fim = None                 # Event do pedido atual
        self._ordem = threading.Lock()   # um pedido velho e atrasado não pode chegar à ponte depois do novo
        self._avisou = set()

    def levar(self, corpo, responder):
        """`responder(numero, assinatura ou None)` entrega ao guardião."""
        fim = threading.Event()
        with self._trava:
            seguinte = self._fim is not None          # número novo da mesma pergunta: não repete o aviso
            if self._fim is not None:
                self._fim.set()
            self._fim = fim
            if not seguinte:
                self._avisou = set()
        threading.Thread(target=self._rodar, args=(corpo, responder, fim), name="celular-guardiao", daemon=True).start()

    def retirar(self):
        with self._trava:
            fim, self._fim = self._fim, None
        if fim is not None:
            fim.set()

    def _dizer(self, texto):
        with self._trava:
            if texto in self._avisou:
                return
            self._avisou.add(texto)
        try:
            self._avisar(texto)
        except Exception:
            pass

    def _rodar(self, corpo, responder, fim):
        numero = None
        pediu = False
        try:
            if self._pasta is None:
                raise ErroCelular("cadastro isolado indisponível")
            chaves = C.ler_chaves(self._pasta)
            if chaves is None:
                raise ErroCelular("celular não cadastrado")
            numero = json.loads(corpo)["n"]
            ponte = self._ponte if self._ponte is not None else Ponte()
            dados = cifrar(corpo, chaves["cifra"])
            with self._ordem:
                if fim.is_set():
                    return                             # já respondido na janela
                pediu = True
                ponte.chamar({"acao": "pedir", "id": numero, "dados": dados})
            self._dizer(AVISO_ENVIADO)
            self._esperar(ponte, numero, responder, fim)
        except ErroCelular as erro:
            self._dizer(AVISO_FALHOU % erro)
        except Exception as erro:                      # nunca derruba o QUANTUM; a janela continua valendo
            self._dizer(AVISO_FALHOU % type(erro).__name__)
        finally:
            if pediu:
                try:
                    ponte.chamar({"acao": "retirar", "id": numero})
                except Exception:
                    pass                               # vence sozinho na ponte

    def _esperar(self, ponte, numero, responder, fim):
        falhas = 0
        for _volta in range(max(1, int(self._duracao / self._intervalo))):
            if fim.wait(self._intervalo):
                return
            try:
                resposta = ponte.chamar({"acao": "buscar", "id": numero}).get("resposta")
                falhas = 0
            except ErroCelular:
                falhas += 1
                if falhas >= MAX_FALHAS:
                    raise
                continue
            if isinstance(resposta, dict) and not fim.is_set():
                assinatura = resposta.get("assinatura")
                if resposta.get("decisao") == "recusado":
                    responder(numero, None)
                    return
                if resposta.get("decisao") == "autorizado" and isinstance(assinatura, str):
                    responder(numero, assinatura)
                    return
