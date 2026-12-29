"""Via opcional. Só o guardião cria o desafio e decide com a chave pública fixada pelo administrador.

Sem cadastro persistente, rede ou acesso ao sensor. O transporte só recebe bytes e devolve assinatura.
A dependência de verificação é carregada exclusivamente ao construir a via no ambiente isolado.
"""
import hashlib
import json
import secrets
import threading

ROTULO = "confirmado pelo Windows Hello (digital ou PIN)"


class Hello:
    def __init__(self, publica_der, assinar, registrar):
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric import rsa
        chave = serialization.load_der_public_key(publica_der)
        if not isinstance(chave, rsa.RSAPublicKey) or chave.key_size < 2048:
            raise ValueError("Cadastro incompatível")
        self._chave = chave
        self._assinar = assinar
        self._registrar = registrar
        self._trava = threading.Lock()
        self._ocupado = False
        self._ocupado_ate = 0.0   # um assinador preso não segura a via depois do prazo do pedido dele
        self._vez = 0
        self._atual = None

    def preparar(self, pergunta, texto, pedido, agora):
        with self._trava:
            if self._ocupado and self._atual is not pergunta and agora < self._ocupado_ate:
                return None   # o Windows Hello ainda está aberto para outro pedido: só os botões
            if self._atual is not pergunta:
                self._atual = pergunta
                self._texto = pergunta.texto
                self._fim = agora + 120
                self._mensagem = json.dumps(
                    ["quantum/hello/1", secrets.token_hex(32), self._fim, texto, pedido.rotulo, pedido.passos],
                    ensure_ascii=False, separators=(",", ":")).encode()
                self._codigo = hashlib.sha256(self._mensagem).hexdigest()[:8].upper()
                self._usado = False
            if self._texto != pergunta.texto or agora >= self._fim or (self._usado and not self._ocupado):
                return None
            return self._codigo

    def solicitar(self, terminal, pergunta, pedido):
        with self._trava:
            agora = terminal._relogio()
            if ((self._ocupado and agora < self._ocupado_ate) or self._atual is not pergunta or self._usado
                    or self._texto != pergunta.texto or agora >= self._fim):
                return
            self._ocupado = self._usado = True
            self._ocupado_ate, self._vez = self._fim, self._vez + 1
            mensagem, texto, fim, vez = self._mensagem, self._texto, self._fim, self._vez
            codigo = self._codigo
        dados = {"via": ROTULO, "codigo": codigo}

        def anotar(tipo):
            try:
                self._registrar(tipo, dados)
            except Exception:  # noqa: BLE001  (anotar o que não valeu nunca muda o que não valeu)
                pass

        def conferir():
            try:
                from cryptography.hazmat.primitives import hashes
                from cryptography.hazmat.primitives.asymmetric import padding
                assinatura = self._assinar(mensagem)
                if type(assinatura) is not bytes:
                    return
                self._chave.verify(assinatura, mensagem, padding.PKCS1v15(), hashes.SHA256())
                if pergunta.pronta.is_set() or terminal._relogio() >= fim or pergunta.texto != texto:
                    anotar("hello_ignorado")
                    return
                if self._registrar("hello_assinatura_valida", dados) is not True:
                    return
                if terminal._fechar_pergunta(pergunta, pedido.resposta, prazo=fim, original=texto):
                    terminal.escrever(ROTULO)
                else:
                    anotar("hello_ignorado")
            except Exception:
                anotar("hello_falhou")
                terminal.escrever("Windows Hello indisponível. Use os botões do guardião.")
            finally:
                with self._trava:
                    if self._vez == vez:
                        self._ocupado = False

        try:
            threading.Thread(target=conferir, daemon=True).start()
        except RuntimeError:
            with self._trava:
                self._ocupado = False
            terminal.escrever("Windows Hello indisponível. Use os botões do guardião.")
