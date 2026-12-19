"""Porta de ação que fala com o guardião independente (Etapa 02.2, pacote 02.2d).

Mesma interface da `PortaLocal` (`porta_acao.PortaDeAcao`, contrato 2), mas a decisão e a execução das
ações que alteram o sistema acontecem no OUTRO processo (o guardião, `guardiao/servidor.py`), pelo pipe
local, só com bytes JSON (`guardiao/protocolo.py`). A cognição não muda.

Regras (docs/etapa02_2_guardiao.md, seções 3.5 e 3.6):
- Sem plano B: se o guardião não responde, não autentica ou o canal cai ANTES de o pedido sair, a ação é
  recusada (`recusada_falha_porta`, `nao_iniciada`); nada é feito no processo do agente.
- Depois que o pedido saiu, tempo esgotado ou queda viram `resultado_indeterminado` (`indeterminada`):
  a porta NUNCA repete a ação. `consultar(id)` pergunta depois pelo que aconteceu.
- O freio vale primeiro aqui (a porta recusa tudo daqui em diante, mesmo sem o guardião) e é avisado ao
  guardião, que também para.
- Só `send_bytes`/`recv_bytes` (nada de pickle); a chave do aperto de mão é lida de `dados_guardiao/`.

Ainda NÃO passam pelo guardião (pendência registrada para a 02.2e): a auditoria dos envios à nuvem
(`preparar_envio_nuvem`/`auditar_envio_nuvem`) usa as funções recebidas em `envio_nuvem`, e `ferramentas()`
devolve o registro recebido, só para leitura (nomes, riscos e descrições para o planejador).
"""

import threading
import time
from multiprocessing import connection
from types import MappingProxyType

import porta_acao
from guardiao import auditoria as A
from guardiao import protocolo as P
from guardiao import servidor as _servidor

TEMPO_RESPOSTA_S = 10.0          # recibos, consultar, ola
TEMPO_ACAO_S = 600.0             # propor/desfazer: inclui o tempo de o Flavio responder no terminal do guardião
TEMPO_FREIO_S = 1.0

AVISO_INDETERMINADO = ("O guardião não confirmou o que aconteceu. " + porta_acao.AVISO_SEM_REPETICAO)
_ERROS_PARA_DECISAO = {
    "freio_acionado": "recusada_freio",
    "ferramenta_desconhecida": "recusada_desconhecida",
}


def _recusa(decisao, erro):
    return porta_acao._resultado_recusado(decisao, erro)


def _indeterminado(erro=AVISO_INDETERMINADO):
    return porta_acao._resultado_recusado(porta_acao.DECISAO_INDETERMINADA, erro,
                                          estado=porta_acao.ESTADO_INDETERMINADA)


class _Espera:
    def __init__(self):
        self.pronta = threading.Event()
        self.mensagem = None


def _abrir_conexao(endereco, familia, chave, tempo):
    """`connection.Client` não tem tempo limite: abre num fio auxiliar e desiste depois de `tempo`.

    Se a conexão completar depois da desistência, o próprio fio auxiliar a fecha. Nada sai antes do `ola`,
    então desistir aqui nunca deixa um pedido pela metade."""
    caixa = {}
    trava = threading.Lock()
    pronta = threading.Event()

    def abrir():
        try:
            con = connection.Client(endereco, family=familia, authkey=chave)
        except Exception:
            con = None
        with trava:
            if caixa.get("desistiu"):
                if con is not None:
                    con.close()
                return
            caixa["con"] = con
        pronta.set()

    threading.Thread(target=abrir, name="porta-guardiao-abrir", daemon=True).start()
    pronta.wait(tempo)
    with trava:
        con = caixa.get("con")
        if con is None:
            caixa["desistiu"] = True
            raise ConnectionError("o guardião não respondeu ao aperto de mão")
    return con


class _Canal:
    """Uma conexão autenticada com o guardião e um fio que entrega cada resposta a quem espera por ela."""

    def __init__(self, endereco, familia, chave, origem, tempo, ao_frear):
        self.con = _abrir_conexao(endereco, familia, chave, tempo)
        self.sessao = P.nova_sessao()
        self._contador = P.Contador()
        self._envio = threading.Lock()
        self._esperas = {}               # chave -> _Espera  (id do pedido, "recibos" ou "freio")
        self._trava = threading.Lock()
        self.vivo = True
        self._ao_frear = ao_frear        # Event da porta: o freio dado no guardião vale aqui também
        self._seq_guardiao = None
        try:
            espera = self._esperar("ola")
            self.enviar("ola", origem=origem)
        except Exception:
            self.fechar()
            raise
        self._fio = threading.Thread(target=self._ler, name="porta-guardiao", daemon=True)
        self._fio.start()
        resposta = self.aguardar("ola", espera, tempo)
        if resposta is None or resposta["tipo"] != "pronto":
            self.fechar()
            raise ConnectionError("o guardião não aceitou a conexão")

    def desistir(self, chave):
        with self._trava:
            self._esperas.pop(chave, None)

    def _esperar(self, chave):
        espera = _Espera()
        with self._trava:
            if not self.vivo:            # o leitor já terminou: ninguém acordaria esta espera
                raise ConnectionError("canal com o guardião fechado")
            self._esperas[chave] = espera
        return espera

    def enviar(self, tipo, **campos):
        with self._envio:
            self.con.send_bytes(P.codificar(P.montar(tipo, self.sessao, self._contador.proximo(), **campos)))

    def aguardar(self, chave, espera, tempo):
        espera.pronta.wait(tempo)
        with self._trava:
            self._esperas.pop(chave, None)
        return espera.mensagem

    def _entregar(self, chave, msg):
        with self._trava:
            espera = self._esperas.get(chave)
        if espera is not None:           # resposta sem ninguém esperando (atrasada): descartada
            espera.mensagem = msg
            espera.pronta.set()

    def _ler(self):
        try:
            while True:
                msg = P.decodificar(self.con.recv_bytes(P.MAX_MENSAGEM))
                if self._seq_guardiao is None:
                    self._seq_guardiao = P.Sequencia(msg["sessao"])
                if self._seq_guardiao.conferir(msg) is not None:
                    break                                  # resposta repetida ou fora de ordem: canal não confiável
                tipo = msg["tipo"]
                if tipo == "pronto":
                    self._entregar("ola", msg)
                elif tipo == "lista_recibos":
                    self._entregar("recibos", msg)
                elif tipo == "resultado":
                    self._entregar(msg["id"], msg)
                elif msg["erro"] == "freio_acionado" and msg["id"] is None:
                    self._ao_frear.set()
                    self._entregar("freio", msg)
                elif msg["id"] is not None:
                    if msg["erro"] == "freio_acionado":
                        self._ao_frear.set()
                    self._entregar(msg["id"], msg)
                else:
                    break                                  # erro sem id (ocupado, mensagem_invalida): o guardião fecha
        except Exception:
            pass
        finally:
            with self._trava:
                self.vivo = False
                esperas = list(self._esperas.values())
            self._fechar_con()
            for espera in esperas:                         # quem espera acorda com "sem resposta"
                espera.pronta.set()

    def _fechar_con(self):
        try:
            self.con.close()
        except Exception:
            pass

    def fechar(self):
        with self._trava:
            self.vivo = False
        self._fechar_con()


class PortaGuardiao(porta_acao.PortaDeAcao):
    """Cliente do guardião com o contrato 2 da porta."""

    def __init__(self, registro, endereco=None, familia=None, pasta=A.PASTA_PADRAO, envio_nuvem=None,
                 origem="quantum", tempo_resposta=TEMPO_RESPOSTA_S, tempo_acao=TEMPO_ACAO_S):
        self._ferramentas = MappingProxyType(dict(registro))
        self._pasta = pasta
        self._endereco = endereco
        self._familia = familia
        self._origem = origem
        self._tempo = tempo_resposta
        self._tempo_acao = tempo_acao
        self._envio_nuvem = envio_nuvem
        self._canal = None
        self._trava = threading.Lock()       # uma ação por vez (o guardião também só aceita uma)
        self._parada = threading.Event()     # freio: vale aqui na hora, dado aqui ou no guardião
        self._freio_avisado = False          # o guardião já sabe do freio?
        self.ultimo_pedido = None            # id do último pedido enviado (para `consultar` depois)

    # --- canal -----------------------------------------------------------------
    def _conectar(self, tempo=None):
        if self._canal is not None and self._canal.vivo:
            return self._canal
        if self._canal is not None:
            self._canal.fechar()
        endereco = self._endereco or _servidor.endereco_padrao(self._pasta)
        self._canal = _Canal(endereco, self._familia, A.ler_chave(self._pasta), self._origem,
                             self._tempo if tempo is None else tempo, self._parada)
        return self._canal

    def _mandar_freio(self, canal):
        """Avisa o guardião do freio e espera a confirmação por no máximo TEMPO_FREIO_S."""
        try:
            espera = canal._esperar("freio")
            canal.enviar("freio")
            if canal.aguardar("freio", espera, TEMPO_FREIO_S) is not None:
                self._freio_avisado = True
        except Exception:
            pass

    def _avisar_freio_pendente(self):
        """Com a trava presa: se o freio foi dado aqui e o guardião ainda não sabe, avisa agora."""
        if not self._parada.is_set() or self._freio_avisado:
            return
        try:
            canal = self._conectar(tempo=TEMPO_FREIO_S)
        except Exception:
            return
        self._mandar_freio(canal)

    def _recusa_freio(self):
        return _recusa("recusada_freio", "Freio acionado: nada é executado até reiniciar.")

    def _acao(self, tipo, verbo, **campos):
        if self._parada.is_set():
            with self._trava:
                self._avisar_freio_pendente()
            return self._recusa_freio()
        with self._trava:
            try:
                return self._acao_com_trava(tipo, verbo, campos)
            finally:
                self._avisar_freio_pendente()

    def _acao_com_trava(self, tipo, verbo, campos):
        try:
            canal = self._conectar()
            pedido_id = P.novo_id()
            espera = canal._esperar(pedido_id)
        except Exception:
            return _recusa(porta_acao.DECISAO_FALHA_PORTA,
                           "O guardião não está disponível; nada foi %s." % verbo)
        if self._parada.is_set():
            # Freio dado enquanto a conexão abria: o pedido não sai (o `finally` de `_acao` avisa o guardião).
            canal.desistir(pedido_id)
            return self._recusa_freio()
        try:
            canal.enviar(tipo, id=pedido_id, **campos)
        except P.MensagemInvalida:
            canal.desistir(pedido_id)
            return _recusa("recusada_argumentos", "O pedido não segue o formato aceito pelo guardião.")
        except Exception:
            # O pedido não saiu inteiro: o guardião não executa uma mensagem incompleta.
            canal.desistir(pedido_id)
            canal.fechar()
            return _recusa(porta_acao.DECISAO_FALHA_PORTA,
                           "O canal com o guardião caiu antes do pedido; nada foi %s." % verbo)
        self.ultimo_pedido = pedido_id
        try:
            msg = canal.aguardar(pedido_id, espera, self._tempo_acao)
        except BaseException:
            # Ctrl+C (ou outra interrupção) na espera: fecha o canal; o guardião trata a queda como
            # cancelamento e retira a pergunta s/n, para a ação não rodar depois de o agente desistir.
            canal.desistir(pedido_id)
            canal.fechar()
            raise
        if msg is None:
            return _indeterminado()
        if msg["tipo"] == "resultado":
            dados = dict(msg["dados"])
            if dados["decisao"] == "recusada_freio" and dados["estado_execucao"] == "nao_iniciada":
                self._parada.set()
                self._freio_avisado = True
            return dados
        if msg["erro"] == "freio_acionado":
            self._parada.set()
            self._freio_avisado = True
        decisao = _ERROS_PARA_DECISAO.get(msg["erro"], porta_acao.DECISAO_FALHA_PORTA)
        return _recusa(decisao, "O guardião recusou o pedido (%s); nada foi %s." % (msg["erro"], verbo))

    # --- contrato -----------------------------------------------------------------
    def propor(self, ferramenta, argumentos=None, motivo="", risco=None):
        try:
            argumentos = dict(argumentos or {})
        except (TypeError, ValueError):
            return _recusa("recusada_argumentos", "Os argumentos precisam ser pares nome: valor.")
        definicao = self._ferramentas.get(ferramenta)
        efeitos = {"le": False, "processa": "nenhum", "transmite": None}
        if definicao is not None and getattr(definicao, "risco", None) in ("leitura_externa", "irreversivel_ou_rede"):
            efeitos = {"le": False, "processa": "nenhum", "transmite": "externo"}
        return self._acao("propor", "executado", ferramenta=ferramenta, argumentos=argumentos,
                          motivo=str(motivo or ""), efeitos=efeitos, risco=risco)

    def desfazer(self, codigo):
        return self._acao("desfazer", "desfeito", codigo=str(codigo))

    def _perguntar(self, chave, tipo, **campos):
        """Pergunta que não executa nada (consultar, recibos). Sem resposta no prazo, fecha o canal para
        uma resposta atrasada não ser entregue à pergunta seguinte."""
        with self._trava:
            try:
                canal = self._conectar()
                espera = canal._esperar(chave)
                canal.enviar(tipo, **campos)
            except Exception:
                return None
            msg = canal.aguardar(chave, espera, self._tempo)
            if msg is None:
                canal.fechar()
            return msg

    def consultar(self, pedido_id):
        """Depois de um resultado indeterminado: pergunta ao guardião o que aconteceu (nunca executa)."""
        msg = self._perguntar(pedido_id, "consultar", id=pedido_id)
        if msg is not None and msg["tipo"] == "resultado":
            return dict(msg["dados"])
        return None

    def recibos_pendentes(self):
        # Sem resposta devolve [] como a PortaLocal; distinguir "nada a desfazer" de "não sei" fica para a 02.2f.
        msg = self._perguntar("recibos", "recibos")
        if msg is not None and msg["tipo"] == "lista_recibos":
            return [dict(r) for r in msg["recibos"]]
        return []

    def acionar_freio(self):
        """Vale aqui na hora, sem depender do guardião; depois avisa o guardião (sem esperar a ação em curso).

        Nunca demora muito mais que TEMPO_FREIO_S. Se não conseguir avisar agora (canal fechado e outra ação
        abrindo a conexão), quem estiver com a trava avisa antes de soltá-la, e o próximo pedido também."""
        self._parada.set()
        canal = self._canal
        if canal is not None and canal.vivo:
            self._mandar_freio(canal)
            return
        if not self._trava.acquire(timeout=TEMPO_FREIO_S):
            return
        try:
            self._avisar_freio_pendente()
        finally:
            self._trava.release()

    @property
    def freio_acionado(self):
        return self._parada.is_set()

    def preparar_envio_nuvem(self, origem, destino, hash_pergunta, motivo):
        if self._envio_nuvem is None:
            raise porta_acao.AcaoNaoAutorizada("auditoria de envio à nuvem indisponível nesta porta")
        self._envio_nuvem.preparar(origem, destino, hash_pergunta, motivo)

    def auditar_envio_nuvem(self, origem, destino, hash_pergunta, motivo, resultado="ok"):
        if self._envio_nuvem is None:
            raise porta_acao.AcaoNaoAutorizada("auditoria de envio à nuvem indisponível nesta porta")
        self._envio_nuvem.auditar(origem, destino, hash_pergunta, motivo, resultado)

    def ferramentas(self):
        return self._ferramentas

    def fechar(self):
        if self._canal is not None:
            self._canal.fechar()
