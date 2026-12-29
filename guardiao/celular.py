"""Autorização pelo celular, com a digital (Etapa 22i, 24/12/2026; escolha do Flavio: "ouvir e usar digital").

Etapa do ciclo: agir. Nível de autonomia: não muda. Cada assinatura vale só para o pedido que está aberto.

O guardião continua SEM rede. Ele monta o texto, sorteia um número de uso único e entrega tudo ao agente, que leva ao celular
e traz a resposta. O agente pode atrasar, perder ou recusar; não consegue autorizar, porque não tem a chave do celular:
- a chave que assina nasce no celular, não sai de lá e só funciona com a digital, a cada uso;
- a parte pública fica em `dados_guardiao/celular.json`, gravada por administrador numa pasta que a conta do Flavio só lê;
- a assinatura cobre o texto inteiro, o número, a validade e o rótulo. Quem confere é este módulo, contra o que ELE montou;
- número velho, prazo vencido, assinatura de outra chave ou pergunta que o guardião não reconhece: nada acontece.
Recusar não precisa de assinatura: recusar nunca é perigoso.

A janela do guardião continua valendo ao mesmo tempo: vale a primeira resposta. O freio vence sempre.
Só biblioteca padrão; lê só `celular.json`; não grava arquivo; não executa nada.
"""

import base64
import binascii
import json
import os
import secrets
import threading
from time import monotonic, time

from guardiao import assinatura
from guardiao import botoes as B

ARQUIVO = "celular.json"
VERSAO = "qa/1"
VALIDADE_S = 120.0
MAX_CORPO = 48 * 1024            # bytes; pedido maior só pela janela
MAX_TENTATIVAS = 5               # assinaturas erradas por pergunta
PREFIXO = "quantum-guardiao/autorizar/1\n"


def _de_b64url(texto, tamanho=None):
    """Bytes de um base64url sem enchimento e na grafia única, ou None."""
    if not isinstance(texto, str) or not texto.isascii():
        return None
    try:
        dados = base64.urlsafe_b64decode(texto + "=" * (-len(texto) % 4))
    except (binascii.Error, ValueError):
        return None
    if base64.urlsafe_b64encode(dados).rstrip(b"=").decode("ascii") != texto:
        return None
    return dados if tamanho is None or len(dados) == tamanho else None


def ler_chaves(pasta):
    """{"assina": bytes, "cifra": str} do celular cadastrado, ou None (sem cadastro, ilegível ou fora do formato)."""
    try:
        with open(os.path.join(pasta, ARQUIVO), encoding="utf-8-sig") as arquivo:
            dados = json.loads(arquivo.read(8192))
    except (OSError, ValueError):
        return None
    if not isinstance(dados, dict) or set(dados) != {"v", "assina", "cifra"} or dados["v"] != VERSAO:
        return None
    assina = _de_b64url(dados["assina"], 65)
    if assina is None or assinatura.ler_publica(assina) is None or _de_b64url(dados["cifra"]) is None:
        return None
    return {"assina": assina, "cifra": dados["cifra"]}


class Celular:
    """Um pedido por vez. `enviar(corpo ou None)` entrega ao agente (None = retirado); `registrar(tipo, dados)` audita."""

    def __init__(self, publica, frase, enviar, registrar, relogio=monotonic, hora=time):
        self._publica = publica
        self._frase = frase
        self._enviar = enviar
        self._registrar = registrar
        self._relogio = relogio
        self._hora = hora
        self._trava = threading.Lock()
        self._pedido = None              # botoes.Pedido da pergunta aberta
        self._responder = None
        self._corpo = None
        self._numero = None
        self._fim = 0.0
        self._tentativas = 0
        self.levado = False              # o pedido aberto está com o celular: a janela do PC só aparece se o Flavio pedir

    # ------------------------------------------------------------------ fio da pergunta (terminal.perguntar)
    def abrir(self, texto, responder):
        pedido = B.interpretar_pergunta(texto, self._frase)
        with self._trava:
            self._pedido, self._responder = pedido, responder
            self._corpo = self._numero = None
            self._tentativas = 0
            self.levado = False
        self.levado = bool(self.tique())

    def tique(self):
        """Manda o pedido, e de novo com outro número quando o anterior vence. Devolve se um pedido foi entregue agora."""
        with self._trava:
            if self._pedido is None or self._tentativas >= MAX_TENTATIVAS or (self._numero is not None and self._relogio() < self._fim):
                return
            numero = secrets.token_hex(16)
            corpo = json.dumps({"v": VERSAO, "n": numero, "ate": int(self._hora() + VALIDADE_S),
                                "passos": self._pedido.passos, "rotulo": self._pedido.rotulo,
                                "texto": B.visivel(self._pedido.corpo)}, ensure_ascii=False, separators=(",", ":"))
            if len(corpo.encode("utf-8")) > MAX_CORPO:
                self._pedido = None              # grande demais: só pela janela
                return
            self._corpo, self._numero, self._fim = corpo, numero, self._relogio() + VALIDADE_S
        return self._enviar(corpo)

    def fechar(self):
        with self._trava:
            enviado = self._corpo is not None
            self._pedido = self._responder = self._corpo = self._numero = None
        if enviado:
            self._enviar(None)

    # ------------------------------------------------------------------ fio de leitura do canal
    def receber(self, numero, texto_assinatura):
        """Resposta trazida pelo agente. `texto_assinatura` None = recusado no celular."""
        with self._trava:
            if self._numero is None or numero != self._numero or self._relogio() >= self._fim:
                return False
            pedido, responder, fim = self._pedido, self._responder, self._fim
            if texto_assinatura is None:
                valor = ""
            else:
                if self._tentativas >= MAX_TENTATIVAS:
                    return False
                bruta = _de_b64url(texto_assinatura, 64)
                if bruta is None or not assinatura.confere(self._publica, (PREFIXO + self._corpo).encode("utf-8"), bruta):
                    self._tentativas += 1
                    if self._tentativas >= MAX_TENTATIVAS:
                        self.levado = False      # o celular não vale mais para este pedido
                    self._registrar("celular_assinatura_recusada", {"tentativa": self._tentativas})
                    return False
                valor = pedido.resposta
            self._numero = None                  # uso único
            self._pedido = None                  # e nada mais sai desta pergunta
        # Sem o registro na auditoria, a autorização não vale.
        if not self._registrar("celular_recusou" if valor == "" else "celular_autorizou", {"numero": numero}) and valor:
            valor = ""
        if valor and self._relogio() >= fim:   # o prazo acabou enquanto a auditoria era gravada
            self.levado = False                # a janela do PC volta a valer
            self._registrar("celular_ignorado", {"numero": numero})
            return False
        valeu = bool(responder(valor))
        if not valeu:                            # a janela respondeu antes, ou o prazo da pergunta acabou
            self._registrar("celular_ignorado", {"numero": numero})
        return valeu
