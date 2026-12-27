"""Porta de ação que fala com o guardião independente (Etapa 02.2, pacotes 02.2d e 02.2e).

Mesma interface da `PortaLocal` (`porta_acao.PortaDeAcao`, contrato 2). Dois caminhos (D3):
- ALTERAÇÕES do catálogo fechado do guardião (`FERRAMENTAS_NO_GUARDIAO`, hoje `criar_nota`) e o `desfazer`:
  a decisão, a pergunta e a execução acontecem no OUTRO processo (o guardião), pelo pipe local, só com bytes
  JSON (`guardiao/protocolo.py`). A cognição não muda.
- LEITURAS e TRANSMISSÕES (as demais ferramentas): o portão de sempre roda aqui (v0: o agente executa), mas a
  PERGUNTA de aprovação vai para o terminal do guardião (`aprovar`), e a resposta volta presa à sessão, ao
  pedido e ao hash da pergunta mostrada. Sem guardião, nada que precise de aprovação executa (vale como "não").
  A auditoria dessas ações e dos envios à nuvem continua a de sempre (`autorizacao.py`).

Regras (docs/etapa02_2_guardiao.md, seções 3.5 e 3.6):
- Sem plano B: se o guardião não responde, não autentica ou o canal cai ANTES de o pedido sair, a ação é
  recusada (`recusada_falha_porta`, `nao_iniciada`); nada é feito no processo do agente.
- Depois que o pedido saiu, tempo esgotado ou queda viram `resultado_indeterminado` (`indeterminada`):
  a porta NUNCA repete a ação. `consultar(id)` pergunta depois pelo que aconteceu.
- O freio vale primeiro aqui (a porta recusa tudo daqui em diante, mesmo sem o guardião) e é avisado ao
  guardião, que também para.
- Só `send_bytes`/`recv_bytes` (nada de pickle); a chave do aperto de mão é lida de `dados_guardiao/`.

Limite da v0 (seção 4): leituras e transmissões ainda rodam no processo do agente; a garantia de que nada sai
sem aprovação depende do código do agente (R1) até a 02.3.
"""

import threading
import time
from multiprocessing import connection
from types import MappingProxyType

import porta_acao
from guardiao import dacl
from guardiao import auditoria as A
from guardiao import protocolo as P
from guardiao import servidor as _servidor

TEMPO_RESPOSTA_S = 10.0          # recibos, consultar, ola
TEMPO_ACAO_S = 600.0             # propor/desfazer: inclui o tempo de o Flavio responder no terminal do guardião
TEMPO_FREIO_S = 1.0
TEMPO_CONFERIR_S = 2.0           # conferir se o guardião está aberto (só abre o canal; não pede nada)

# 02.2f (D8): o `main` usa SEMPRE a PortaGuardiao, sem voltar sozinho para a PortaLocal. Só a suíte de testes
# (tests/__init__.py) troca por outra porta aqui, para os milhares de testes do núcleo rodarem sem guardião.
# Um teste confere que nenhum arquivo fora de tests/ atribui este nome.
PORTA_DOS_TESTES = None

AVISO_SEM_GUARDIAO = ("⚠️ O guardião não está aberto: tudo que pede aprovação será recusado até ele abrir. "
                      "Abra ferramentas\\guardiao-isolado.cmd (pede a senha da conta do guardião). "
                      "Sem a conta isolada, rode em outro terminal: python iniciar_guardiao.py")

# Catálogo fechado do que o guardião EXECUTA (iniciar_guardiao.catalogo; um teste confere que são iguais).
FERRAMENTAS_NO_GUARDIAO = frozenset({"criar_nota"})
AVISO_APROVACAO = "⏳ Preciso da sua autorização. Quem pergunta é o guardião: no celular, ou no cartão dele neste PC."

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
    if endereco == ENDERECO_ISOLADO and not (dono_confere(con) and servidor_confere(con)):
        con.close()
        raise ConnectionError("o canal não é do guardião isolado (%s): recusado" % dacl.CONTA_GUARDIAO)
    return con


# 02.3: só o canal do guardião isolado tem dono conferido (os testes e o guardião da 02.2 usam outros nomes).
ENDERECO_ISOLADO = _servidor.ENDERECO_ISOLADO


def dono_confere(con, sid_esperado=None, ler_dono=None):
    """02.3 (P9): se a conta `quantum-exec` existe neste Windows, o pipe precisa pertencer a ela. Assim um guardião
    falso aberto na conta do Flavio (que pode ler a chave) é recusado antes de qualquer mensagem. Sem a conta (ou
    fora do Windows) vale o comportamento da 02.2."""
    if sid_esperado is None:
        if not dacl.disponivel():
            return True
        sid_esperado = dacl.sid_da_conta()
        if sid_esperado is None:
            return True
    try:
        atual = (ler_dono or dacl.dono)(con.fileno())
    except Exception:
        return False
    return atual == sid_esperado


def servidor_confere(con, pid_esperado=None, ler_pid=None):
    """02.3 (P9): o processo do outro lado do pipe precisa ser o guardião registrado na auditoria protegida
    (`guardiao_inicio`, campo `pid`, numa pasta que só `quantum-exec` grava). Assim, uma instância do pipe aberta
    por outro programa da conta do Flavio é recusada mesmo com a chave."""
    if pid_esperado is None:
        if not dacl.disponivel():
            return True
        pid_esperado = A.pid_do_guardiao()
        if pid_esperado is None:
            return False
    try:
        atual = (ler_pid or dacl.pid_do_servidor)(con.fileno())
    except Exception:
        return False
    return atual == pid_esperado


class _Canal:
    """Uma conexão autenticada com o guardião e um fio que entrega cada resposta a quem espera por ela."""

    def __init__(self, endereco, familia, chave, origem, tempo, ao_frear, celular=None):
        self.con = _abrir_conexao(endereco, familia, chave, tempo)
        self.sessao = P.nova_sessao()
        self._contador = P.Contador()
        self._envio = threading.Lock()
        self._esperas = {}               # chave -> _Espera  (id do pedido, "recibos" ou "freio")
        self._trava = threading.Lock()
        self.vivo = True
        self._ao_frear = ao_frear        # função da porta: o freio dado no guardião vale aqui também
        self._celular = celular          # 22i: quem leva o pedido ao celular e traz a resposta (ou None)
        self.no_celular = None           # id do pedido que o guardião mandou ao celular e ainda espera a digital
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
                elif tipo in ("resultado", "resposta"):
                    self._entregar(msg["id"], msg)
                elif tipo == "celular":
                    self._levar_ao_celular(msg["id"], msg["corpo"])
                elif msg["erro"] == "freio_acionado" and msg["id"] is None:
                    self._avisar_freio()
                    self._entregar("freio", msg)
                elif msg["id"] is not None:
                    if msg["erro"] == "freio_acionado":
                        self._avisar_freio()
                    self._entregar(msg["id"], msg)
                else:
                    break                                  # erro sem id (ocupado, mensagem_invalida): o guardião fecha
        except Exception:
            pass
        finally:
            with self._trava:
                self.vivo = False
                esperas = list(self._esperas.values())
            self._levar_ao_celular(None, None)
            self._fechar_con()
            for espera in esperas:                         # quem espera acorda com "sem resposta"
                espera.pronta.set()

    def _levar_ao_celular(self, pedido_id, corpo):
        """22i: só entrega; não espera a rede. A resposta volta com o mesmo `id`, e quem a confere é o guardião."""
        if self._celular is None:
            return
        self.no_celular = pedido_id if corpo is not None else None
        try:
            if corpo is None:
                self._celular.retirar()
            else:
                self._celular.levar(corpo, lambda numero, assinatura: self.enviar(
                    "do_celular", id=pedido_id, numero=numero, assinatura=assinatura))
        except Exception:
            pass

    def _avisar_freio(self):
        try:
            self._ao_frear()
        except Exception:
            pass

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

    def __init__(self, registro, endereco=None, familia=None, pasta=A.PASTA_PADRAO, origem="quantum",
                 tempo_resposta=TEMPO_RESPOSTA_S, tempo_acao=TEMPO_ACAO_S, escrever=print,
                 arquivo_auditoria=porta_acao.ARQUIVO_AUDITORIA, ao_interromper=None,
                 celular=None):
        self._celular = celular              # 22i: `celular_guardiao.Mensageiro`; None = só a janela do guardião
        self._ao_interromper = ao_interromper
        self._ferramentas = MappingProxyType(dict(registro))
        self._saida_tela = escrever
        self._fio_local = threading.local()
        # Portão de sempre para leituras e transmissões; a pergunta vai para o guardião.
        locais = {nome: d for nome, d in self._ferramentas.items() if nome not in FERRAMENTAS_NO_GUARDIAO}
        self._local = porta_acao.PortaLocal(locais, ler_terminal=self._aprovar_no_guardiao,
                                            escrever=self._anotar, arquivo_auditoria=arquivo_auditoria)
        self._pasta = pasta
        self._endereco = endereco
        self._familia = familia
        self._origem = origem
        self._tempo = tempo_resposta
        self._tempo_acao = tempo_acao
        self._canal = None
        self._trava = threading.Lock()       # uma ação por vez (o guardião também só aceita uma)
        self._parada = threading.Event()     # freio: vale aqui na hora, dado aqui ou no guardião
        self._freio_avisado = False          # o guardião já sabe do freio?
        self._esperando = None               # (canal, id) do pedido que espera o Flavio, só para mostrar na janela
        self.ultimo_pedido = None            # id do último pedido enviado (para `consultar` depois)

    # --- canal -----------------------------------------------------------------
    def _conectar(self, tempo=None):
        if self._canal is not None and self._canal.vivo:
            return self._canal
        if self._canal is not None:
            self._canal.fechar()
        endereco = self._endereco or _servidor.endereco_padrao(self._pasta)
        self._canal = _Canal(endereco, self._familia, A.ler_chave(self._pasta), self._origem,
                             self._tempo if tempo is None else tempo, self._freio_vindo_do_guardiao, self._celular)
        return self._canal

    def _freio_vindo_do_guardiao(self):
        """Freio dado no guardião (ou que o guardião confirmou): vale na hora aqui, inclusive para leituras locais
        e envios à nuvem, que passam pelo portão daqui."""
        self._parada.set()
        self._freio_avisado = True
        try:
            self._local.acionar_freio()
        except Exception:
            pass

    def conectar(self):
        """Abre o canal já no início (best effort), para um freio dado no guardião chegar mesmo sem pedido."""
        with self._trava:
            try:
                self._conectar()
                return True
            except Exception:
                return False

    def guardiao_aberto(self):
        """True se o canal autenticado com o guardião está vivo agora. Só lê a memória: não abre nada."""
        canal = self._canal
        return canal is not None and canal.vivo

    def pedido_esperando(self):
        """(onde, id) do pedido que espera o Flavio, com onde = "celular" ou "pc"; ou None. Só lê a memória e informa."""
        esperando = self._esperando
        if esperando is None or not esperando[0].vivo or self._parada.is_set():
            return None
        return ("celular" if esperando[0].no_celular == esperando[1] else "pc"), esperando[1]

    def pode_mostrar_no_pc(self):
        """O guardião desta versão conhece a mensagem `mostrar`? (desenho 22l)"""
        return "mostrar" in P.PEDIDOS

    def mostrar_no_pc(self):
        """Pede ao guardião que mostre o cartão do pedido já aberto. Não leva resposta e não autoriza: quem autoriza
        é o clique do Flavio no cartão do guardião. True se a mensagem saiu."""
        esperando = self._esperando
        if esperando is None or self._parada.is_set() or not self.pode_mostrar_no_pc():
            return False
        try:
            esperando[0].enviar("mostrar", id=esperando[1])
            return True
        except Exception:
            return False

    def conferir_guardiao(self):
        """Tenta abrir o canal se ele não está vivo e devolve `guardiao_aberto()`. Não pede, não aprova e não
        executa nada. Se outra ação está com a trava, não espera por ela. Se o freio já foi dado aqui e o
        guardião ainda não sabe, avisa assim que o canal abre."""
        if self.guardiao_aberto() or not self._trava.acquire(blocking=False):
            return self.guardiao_aberto()
        try:
            self._conectar(tempo=TEMPO_CONFERIR_S)
        except Exception:
            pass
        finally:
            try:
                self._avisar_freio_pendente()     # como em `_acao`: quem tem a trava avisa antes de soltá-la
            finally:
                self._trava.release()
        return self.guardiao_aberto()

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
        self._esperando = (canal, pedido_id)
        try:
            msg = canal.aguardar(pedido_id, espera, self._tempo_acao)
        except BaseException:
            # Ctrl+C (ou outra interrupção) na espera: fecha o canal; o guardião trata a queda como
            # cancelamento e retira a pergunta s/n, para a ação não rodar depois de o agente desistir.
            canal.desistir(pedido_id)
            canal.fechar()
            raise
        finally:
            self._esperando = None
        if msg is None:
            # Fecha o canal: o guardião trata como queda e retira a pergunta. Aberta, ela poderia ser aprovada mais tarde,
            # depois de o QUANTUM já ter desistido.
            canal.desistir(pedido_id)
            canal.fechar()
            return _indeterminado()
        if msg["tipo"] == "resultado":
            dados = dict(msg["dados"])
            if dados["decisao"] == "recusada_freio" and dados["estado_execucao"] == "nao_iniciada":
                self._freio_vindo_do_guardiao()
            return dados
        if msg["erro"] == "freio_acionado":
            self._freio_vindo_do_guardiao()
        decisao = _ERROS_PARA_DECISAO.get(msg["erro"], porta_acao.DECISAO_FALHA_PORTA)
        return _recusa(decisao, "O guardião recusou o pedido (%s); nada foi %s." % (msg["erro"], verbo))

    # --- contrato -----------------------------------------------------------------
    def propor(self, ferramenta, argumentos=None, motivo="", risco=None):
        if not isinstance(ferramenta, str) or ferramenta not in FERRAMENTAS_NO_GUARDIAO:
            return self._propor_local(ferramenta, argumentos, motivo, risco)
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

    # --- leituras e transmissões: portão daqui, pergunta no guardião (02.2e) ------------
    def _propor_local(self, ferramenta, argumentos, motivo, risco):
        if self._parada.is_set():
            with self._trava:
                self._avisar_freio_pendente()
            return self._recusa_freio()
        self._fio_local.ferramenta = ferramenta if isinstance(ferramenta, str) else "?"
        self._fio_local.linhas = []
        try:
            return self._local.propor(ferramenta, argumentos, motivo=motivo, risco=risco)
        finally:
            for linha in self._fio_local.linhas or []:
                self._mostrar(linha)
            self._fio_local.linhas = None

    def _mostrar(self, texto):
        try:
            self._saida_tela(texto)
        except Exception:
            pass

    def _anotar(self, texto):
        """O portão escreve o pedido em linhas e depois pergunta: junta tudo para mostrar no guardião."""
        linhas = getattr(self._fio_local, "linhas", None)
        if linhas is None:
            self._mostrar(texto)
        else:
            linhas.append(str(texto))

    def _aprovar_no_guardiao(self, pergunta):
        """`ler_terminal` do portão daqui: devolve o que o Flavio digitou no guardião, ou "" (recusa).
        Ctrl+C em qualquer ponto avisa o `main` (como o terminal fazia) e sobe para o portão (= não)."""
        try:
            return self._aprovar_no_guardiao_sem_aviso(pergunta)
        except KeyboardInterrupt:
            if self._ao_interromper is not None:
                try:
                    self._ao_interromper()
                except Exception:
                    pass
            raise

    def _aprovar_no_guardiao_sem_aviso(self, pergunta):
        linhas = getattr(self._fio_local, "linhas", None) or []
        self._fio_local.linhas = []
        for linha in linhas:                  # o agente também mostra o que está sendo pedido
            self._mostrar(linha)
        texto = "\n".join(linhas + [str(pergunta)])
        ferramenta = getattr(self._fio_local, "ferramenta", "?")
        if not isinstance(ferramenta, str) or not ferramenta:
            ferramenta = "?"
        self._mostrar(AVISO_APROVACAO)
        if self._parada.is_set():
            return ""
        with self._trava:
            try:
                canal = self._conectar()
                pedido_id = P.novo_id()
                espera = canal._esperar(pedido_id)
            except Exception:
                self._mostrar("O guardião não está disponível: nada foi aprovado.")
                return ""
            try:
                if self._parada.is_set():
                    canal.desistir(pedido_id)
                    return ""
                try:
                    canal.enviar("aprovar", id=pedido_id, ferramenta=ferramenta, pergunta=texto)
                except P.MensagemInvalida:
                    canal.desistir(pedido_id)
                    self._mostrar("O pedido não cabe no formato do guardião: nada foi aprovado.")
                    return ""
                except BaseException as erro:
                    canal.desistir(pedido_id)
                    canal.fechar()
                    if isinstance(erro, KeyboardInterrupt):
                        raise
                    return ""
                self._esperando = (canal, pedido_id)
                try:
                    msg = canal.aguardar(pedido_id, espera, self._tempo_acao)
                except BaseException:
                    canal.desistir(pedido_id)
                    canal.fechar()
                    raise
                finally:
                    self._esperando = None
                if msg is None:
                    # Sem resposta no prazo: fecha o canal; o guardião trata como queda e retira a pergunta,
                    # que não pode ficar aberta segurando a vaga nem receber um "s" pensado para outra.
                    canal.desistir(pedido_id)
                    canal.fechar()
            finally:
                self._avisar_freio_pendente()
        if msg is None:
            self._mostrar("O guardião não respondeu a tempo: nada foi aprovado.")
            return ""
        if msg["tipo"] == "erro" and msg["erro"] == "freio_acionado":
            self._freio_vindo_do_guardiao()
            return ""
        if msg["tipo"] != "resposta" or msg["hash"] != P.hash_texto(texto) or self._parada.is_set():
            return ""
        return msg["texto"]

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
        """Lista {codigo, ferramenta}; None quando o guardião não respondeu (não dá para saber; o `main` avisa)."""
        msg = self._perguntar("recibos", "recibos")
        if msg is not None and msg["tipo"] == "lista_recibos":
            return [dict(r) for r in msg["recibos"]]
        return None

    def acionar_freio(self):
        """Vale aqui na hora, sem depender do guardião; depois avisa o guardião (sem esperar a ação em curso).

        Nunca demora muito mais que TEMPO_FREIO_S. Se não conseguir avisar agora (canal fechado e outra ação
        abrindo a conexão), quem estiver com a trava avisa antes de soltá-la, e o próximo pedido também."""
        self._parada.set()
        try:
            self._local.acionar_freio()
        except Exception:
            pass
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

    # Envios à nuvem já autorizados: auditoria de sempre, pelo portão daqui (o guardião não vê a pergunta).
    def preparar_envio_nuvem(self, origem, destino, hash_pergunta, motivo):
        if self._parada.is_set():
            raise porta_acao.AcaoNaoAutorizada("freio acionado: nada sai")
        self._local.preparar_envio_nuvem(origem, destino, hash_pergunta, motivo)

    def auditar_envio_nuvem(self, origem, destino, hash_pergunta, motivo, resultado="ok"):
        self._local.auditar_envio_nuvem(origem, destino, hash_pergunta, motivo, resultado)

    def ferramentas(self):
        return self._ferramentas

    def fechar(self):
        if self._canal is not None:
            self._canal.fechar()
