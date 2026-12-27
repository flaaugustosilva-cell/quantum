"""Servidor do guardião independente (Etapa 02.2, pacote 02.2c).

Desenho: `docs/etapa02_2_guardiao.md`, seções 3.1 a 3.8. Este módulo só cuida do CANAL:
- escuta num pipe local (`AF_PIPE` no Windows; `AF_UNIX` nos outros sistemas), com aperto de mão HMAC nos dois
  sentidos (authkey de 32 bytes, nova a cada início, gravada só para o dono em `dados_guardiao/`);
- só bytes JSON (`send_bytes`/`recv_bytes` + `protocolo.codificar/decodificar`): nada de pickle;
- uma instância por pasta: o pipe é criado ANTES de abrir a auditoria e de trocar a chave, então um segundo
  guardião falha sem mexer no primeiro;
- um agente por vez; a primeira mensagem é `ola`; sessão e contador conferidos nos dois sentidos (3.5);
  quem não autentica ou não manda o `ola` a tempo é desligado;
- `freio` tem prioridade: é atendido no fio de leitura, que nunca espera a execução terminar (3.8);
- cada pedido tem `id`: um `id` já recebido NUNCA é executado de novo, nem depois de reiniciar (os ids vêm
  da auditoria): ou volta o resultado guardado, ou `resultado_indeterminado`; `consultar` depois de queda;
- `inicio_execucao` é gravado (com fsync) ANTES de executar e `resultado` depois; ao iniciar, toda
  execução sem desfecho vira `desfecho_desconhecido`, é mostrada e nunca é repetida (3.7).

O que ele NÃO faz: não decide nem executa nada sozinho. Quem decide e executa é a função `executar`
recebida (na 02.2e: o portão atual, com a aprovação no terminal do guardião e o catálogo fechado).
O `cancelado` passado a ela só retira a pergunta pendente; uma ação já começada termina (3.6).
Sem rede (só o pipe local), sem subprocesso, sem eval.

Limites conhecidos da v0 (tratados na 02.3): o pipe usa o DACL padrão do Windows (3.1); a chave pode ser
lida pelo mesmo usuário (3.2); o canal não é cifrado; `hash_pedido` é SHA-256 sem sal (quem lê a auditoria
pode confirmar um palpite de argumento curto).
"""

import hashlib
import json
import os
import re
import secrets
import threading
import time
from multiprocessing import connection

from guardiao import auditoria as A
from guardiao import protocolo as P
from guardiao import dacl

NOME_GUARDIAO = "guardiao-v0"
RESULTADOS_GUARDADOS = 200     # resultados por id lembrados (para `consultar`); os ids nunca são esquecidos
AUTENTICACOES_PENDENTES = 4    # apertos de mão ao mesmo tempo; acima disso a conexão é fechada
TEMPO_AUTENTICACAO_S = 5.0     # para autenticar e para mandar o `ola`
TEMPO_AVISO_FREIO_S = 0.5      # quanto o freio e o fechamento esperam um agente que não lê o canal
TEMPO_PARADA_S = 2.0           # quanto `parar` espera os fios terminarem de gravar
PASSO_ESPERA_S = 0.1           # de quanto em quanto tempo uma leitura parada confere se o guardião está fechando
RECUSAS_AUDITADAS = 20         # linhas de autenticação recusada por início (depois, só a contagem no fim)


ENDERECO_ISOLADO = r"\\.\pipe\quantum-guardiao-isolado"   # 02.3 (P9)


def endereco_padrao(pasta=A.PASTA_PADRAO):
    """Windows: pipe com o nome do usuário (3.1). Outros sistemas: arquivo de socket na pasta do guardião."""
    if os.name == "nt":
        if os.path.normcase(os.path.abspath(pasta)) == os.path.normcase(os.path.abspath(A.PASTA_ISOLADA)):
            # 02.3 (P9): guardião e agente rodam em contas diferentes; o nome não pode depender do usuário.
            # Quem criar este nome antes é recusado pelo agente (o dono do pipe precisa ser `quantum-exec`).
            return ENDERECO_ISOLADO
        usuario = re.sub(r"[^A-Za-z0-9_-]", "_", os.environ.get("USERNAME", "usuario"))[:40] or "usuario"
        return r"\\.\pipe\quantum-guardiao-" + usuario
    return os.path.join(os.path.abspath(pasta), "guardiao.sock")


def hash_pedido(ferramenta, argumentos):
    """Identifica a ação na auditoria sem gravar os argumentos (que podem ter texto pessoal)."""
    corpo = json.dumps({"ferramenta": ferramenta, "argumentos": argumentos}, ensure_ascii=False, sort_keys=True,
                       separators=(",", ":"))
    return hashlib.sha256(corpo.encode("utf-8")).hexdigest()


def dados_recusa(decisao, erro, estado="nao_iniciada"):
    return {"executada": False, "decisao": decisao, "estado_execucao": estado, "erro": erro,
            "resultado": None, "hash": None, "verificacao": None}


INDETERMINADO_ANTIGO = dados_recusa("resultado_indeterminado",
                                    "este pedido já foi recebido antes e não é repetido; confira", "indeterminada")


class _Conexao:
    """Uma conexão autenticada: sessão e contador do guardião são próprios dela (3.5)."""

    def __init__(self, bruta):
        self.bruta = bruta
        self.sessao = P.nova_sessao()
        self.contador = P.Contador()
        self.envio = threading.Lock()
        self.fechada = False

    def fechar(self):
        # Um envio preso (agente que não lê) não pode impedir o fechamento: fechar é o que o solta.
        presa = self.envio.acquire(timeout=TEMPO_AVISO_FREIO_S)
        try:
            if not self.fechada:
                self.fechada = True
                try:
                    self.bruta.close()
                except Exception:
                    pass
        finally:
            if presa:
                self.envio.release()


def _esperar_dados(bruta, parando, segundos=None):
    """True quando há o que ler; False se o prazo acabou ou o guardião está fechando.

    A leitura fica em passos curtos para o próprio fio dela sair na parada: ninguém fecha o canal por baixo dele."""
    fim = None if segundos is None else time.monotonic() + segundos
    while not parando.is_set():
        resta = PASSO_ESPERA_S if fim is None else min(PASSO_ESPERA_S, fim - time.monotonic())
        if resta <= 0:
            return False
        if bruta.poll(resta):
            return True
    return False


class _Prazo:
    """Embrulho da conexão só para o aperto de mão: leitura com prazo total. Só bytes (nada de recv/send)."""

    def __init__(self, bruta, segundos, parando):
        self._bruta = bruta
        self._parando = parando
        self._fim = time.monotonic() + segundos

    def send_bytes(self, dados):
        self._bruta.send_bytes(dados)

    def recv_bytes(self, maximo):
        resta = self._fim - time.monotonic()
        if resta <= 0 or not _esperar_dados(self._bruta, self._parando, resta):
            raise TimeoutError("aperto de mão demorou demais")
        return self._bruta.recv_bytes(maximo)


def categoria_resposta(texto):
    """O que vai para a auditoria do guardião no lugar da resposta digitada (que pode ser uma frase)."""
    texto = (texto or "").strip()
    if not texto:
        return "vazia"
    if texto.casefold() in ("s", "sim"):
        return "sim"
    if texto.casefold() in ("n", "nao", "não"):
        return "nao"
    return "outra"


class Guardiao:
    """Atende UM agente por vez. `executar(pedido, cancelado)` e `desfazer(pedido, cancelado)` devolvem os
    dados do contrato 2; `recibos()` devolve [{codigo, ferramenta}]; `ao_frear()` é chamado no freio.
    `aprovar(pedido, cancelado)` (02.2e) mostra a pergunta no terminal do guardião e devolve o que o Flavio
    digitou ("" se cancelado, freio ou Ctrl+C: vale como recusa)."""

    def __init__(self, endereco, executar, desfazer, recibos, pasta, familia=None, ao_frear=None, avisar=None,
                 tempo_autenticacao=TEMPO_AUTENTICACAO_S, aprovar=None, sid_cliente=None):
        self.endereco = endereco
        self.familia = familia
        self._aprovar = aprovar or (lambda pedido, cancelado: "")
        self._executar = executar
        self._desfazer = desfazer
        self._recibos = recibos
        self._ao_frear = ao_frear
        self._ao_agente = None                  # 22i: (conexão, id, corpo) que espera o fio do celular
        self._fio_celular = None
        self._tem_envio = threading.Event()
        self.ao_celular = None                  # 22i: `celular.Celular.receber`, quando há celular cadastrado
        self.ao_mostrar = None                  # 22l: `botoes.TerminalBotoes.mostrar`
        self.ao_alertar = lambda: None          # traz a janela escondida, para um aviso importante ser visto
        self._avisar = avisar or (lambda texto: None)
        self._tempo = tempo_autenticacao
        # 1) O pipe primeiro: se já houver um guardião neste endereço, falha aqui sem tocar em nada dele.
        self._listener = connection.Listener(endereco, family=familia)   # sem authkey: o aperto de mão é por conexão
        # 02.3 (P9): com o SID da conta do Flavio, o guardião (dono) libera o canal só para ele (ver dacl.py).
        self.protegido = bool(sid_cliente) and dacl.disponivel() and dacl.liberar_pipe(endereco, sid_cliente)
        if sid_cliente is not None and not self.protegido:
            self._avisar("não consegui liberar o canal para a conta do Flavio (02.3); o agente não vai conectar")
        try:
            # 2) Só então a auditoria (que pode pôr uma linha cortada em quarentena), a recuperação e a chave.
            self.auditoria = A.Auditoria(pasta)
            for aviso in self.auditoria.avisos:     # 22c (M6): quem abre o guardião fica sabendo
                self._avisar("ATENÇÃO, auditoria do guardião: %s" % aviso)
            self._trava = threading.Lock()          # estado compartilhado (resultados, ids, em curso, ativa)
            self.freio = threading.Event()
            self._parando = threading.Event()
            self._resultados = {}                   # id -> dados (ordem de inserção = idade)
            self._ids_recebidos = set()             # todo id que já teve `inicio_execucao` (nunca esquecido)
            self._em_curso = None                   # (id, threading.Event de cancelamento)
            self._ativa = None                      # _Conexao autenticada do agente
            self._pendentes = threading.BoundedSemaphore(AUTENTICACOES_PENDENTES)
            self._recusas = 0
            self.sem_desfecho = []
            self._fio = None
            self._fios = set()                      # conexões, execuções e celular: `parar` espera todos
            self.auditoria.registrar("guardiao_inicio", {"versao": P.VERSAO, "pid": os.getpid()})
            self._recuperar()
            # Aviso que o Flavio precisa ver ao abrir (a janela nasce escondida).
            self.atencao = bool(self.auditoria.avisos or self.sem_desfecho or (sid_cliente is not None and not self.protegido))
            self._chave = secrets.token_bytes(A.TAMANHO_CHAVE)
            # A chave só é gravada depois da auditoria aberta: sem auditoria, o guardião não atende.
            A.gravar_chave(pasta, self._chave)
        except BaseException:
            self._listener.close()
            raise

    # ------------------------------------------------------------------ 3.7: execuções sem desfecho
    def _recuperar(self):
        self._ids_recebidos |= A.pedidos_ja_recebidos(self.auditoria.pasta)
        for item in A.execucoes_sem_desfecho(self.auditoria.pasta):
            self.auditoria.registrar("desfecho_desconhecido", item)
            self.sem_desfecho.append(item)
            self._resultados[item["id"]] = INDETERMINADO_ANTIGO
            self._avisar("execução sem desfecho: %s, pedido %s; confira" % (item["ferramenta"], item["id"][:12]))

    # ------------------------------------------------------------------ ciclo de vida
    def iniciar(self):
        self._fio = threading.Thread(target=self._aceitar, name="guardiao-aceitar", daemon=True)
        self._fio.start()
        return self

    def _novo_fio(self, nome, alvo, *args):
        """Começa um fio que `parar` vai esperar. Depois que a parada começa, nenhum fio novo nasce."""
        with self._trava:
            self._novo_fio_com_trava(nome, alvo, *args)

    def _novo_fio_com_trava(self, nome, alvo, *args):
        if self._parando.is_set():
            raise RuntimeError("o guardião está fechando")
        self._fios = {f for f in self._fios if f.is_alive()}
        fio = threading.Thread(target=alvo, args=args, name=nome, daemon=True)
        fio.start()
        self._fios.add(fio)

    @staticmethod
    def _esperar_fios(fios, segundos):
        fim = time.monotonic() + segundos
        for fio in fios:
            fio.join(max(0, fim - time.monotonic()))
        return [f for f in fios if f.is_alive()]

    def parar(self):
        """Fecha e espera os fios terminarem de gravar. True se tudo terminou; só então `guardiao_fim` é gravado.

        False: algo passou do prazo, por exemplo uma ação já começada. `parar` não a corta, mas o fim do programa pode
        cortar: quem chama avisa o Flavio, e a próxima abertura mostra o desfecho desconhecido (3.7)."""
        with self._trava:
            self._parando.set()
            if self._em_curso:
                self._em_curso[1].set()
            ativa, fios = self._ativa, list(self._fios)
        self._tem_envio.set()
        # Desbloqueia um accept() parado com uma conexão vazia (fechar o socket nem sempre o acorda).
        if self._fio is not None and self._fio.is_alive():
            try:
                connection.Client(self.endereco, family=self.familia).close()
            except Exception:
                pass
            self._fio.join(timeout=TEMPO_PARADA_S)
        vivos = self._esperar_fios(fios, TEMPO_PARADA_S)
        if vivos and ativa is not None:
            ativa.fechar()                          # solta um envio preso (agente que não lê); no Linux não solta: devolve False
            vivos = self._esperar_fios(vivos, TEMPO_AVISO_FREIO_S)
        if vivos:
            # O endereço fica ocupado até este processo sair: um segundo guardião escreveria na mesma auditoria ao mesmo tempo.
            return False
        try:
            self._listener.close()
        except OSError:
            pass
        self._registrar("guardiao_fim", {"recusas_de_autenticacao": self._recusas})
        return True

    def _registrar(self, tipo, dados=None):
        try:
            self.auditoria.registrar(tipo, dados)
            return True
        except A.ErroAuditoria:
            return False

    def acionar_freio(self, origem):
        """3.8: anula o que está pendente, cancela o que está em curso e recusa propostas até reiniciar."""
        primeira = not self.freio.is_set()
        self.freio.set()
        with self._trava:
            if self._em_curso:
                self._em_curso[1].set()
        if self._ao_frear:
            try:
                self._ao_frear()
            except Exception:
                pass
        aviso = None
        if origem != "agente":
            # 02.2e: freio dado no guardião (terminal) vale também na porta do agente: avisa a conexão ativa. Antes da
            # auditoria (disco lento não atrasa a parada) e num fio à parte (agente que não lê o canal não prende a janela).
            with self._trava:
                ativa = self._ativa
            if ativa is not None:
                aviso = threading.Thread(target=self._enviar, args=(ativa, "erro"), kwargs={"id": None, "erro": "freio_acionado"},
                                         name="guardiao-freio", daemon=True)
                aviso.start()
                aviso.join(TEMPO_AVISO_FREIO_S)
        if primeira:
            self._registrar("freio", {"origem": origem})   # o freio vale mesmo se a auditoria falhar

    # ------------------------------------------------------------------ conexões
    def _aceitar(self):
        while not self._parando.is_set():
            try:
                bruta = self._listener.accept()
            except OSError:
                if self._parando.is_set():
                    return
                time.sleep(0.05)
                continue
            if self._parando.is_set():
                bruta.close()
                return
            if not self._pendentes.acquire(blocking=False):
                bruta.close()
                continue
            try:
                self._novo_fio("guardiao-conexao", self._atender, bruta)
            except Exception:
                self._pendentes.release()
                bruta.close()

    def _autenticar(self, bruta):
        # Quem não responde a tempo é desligado: não segura a vaga para sempre (cada leitura espera no máximo
        # o que sobra do prazo; `poll` funciona igual no pipe do Windows e no socket).
        prazo = _Prazo(bruta, self._tempo, self._parando)
        try:
            connection.deliver_challenge(prazo, self._chave)
            connection.answer_challenge(prazo, self._chave)
            return True
        except Exception:
            if self._parando.is_set():
                return False                        # foi o guardião que fechou, não uma recusa
            self._recusas += 1
            if self._recusas <= RECUSAS_AUDITADAS:
                self._registrar("autenticacao_recusada")
            return False

    def _atender(self, bruta):
        try:
            ok = self._autenticar(bruta)
        finally:
            self._pendentes.release()
        if not ok:
            try:
                bruta.close()
            except Exception:
                pass
            return
        con = _Conexao(bruta)
        with self._trava:
            ocupado = self._ativa is not None
            if not ocupado:
                self._ativa = con
        if ocupado:
            self._enviar(con, "erro", id=None, erro="ocupado")
            con.fechar()
            return
        try:
            self._conversar(con)
        finally:
            with self._trava:
                if self._ativa is con:
                    self._ativa = None
                if self._em_curso:
                    self._em_curso[1].set()   # 3.6: queda antes ou durante a aprovação retira a pergunta
            con.fechar()
            self._registrar("desconexao")

    def _enviar(self, con, tipo, **campos):
        with con.envio:
            if con.fechada:
                return False
            try:
                mensagem = P.montar(tipo, con.sessao, con.contador.proximo(), **campos)
                con.bruta.send_bytes(P.codificar(mensagem))
                return True
            except Exception:
                return False

    def _receber(self, con, tempo=None):
        """Uma mensagem validada, ou None se a conexão acabou, demorou ou a mensagem é inválida (auditado)."""
        try:
            try:
                chegou = _esperar_dados(con.bruta, self._parando, tempo)
            except (OSError, EOFError):
                chegou = True                       # canal caído: a leitura abaixo diz como (fim normal ou erro)
            if not chegou:
                if not self._parando.is_set():
                    self._registrar("ola_ausente")
                return None
            dados = con.bruta.recv_bytes(P.MAX_MENSAGEM)
        except EOFError:
            return None
        except OSError:
            # Inclui a mensagem maior que o limite (o Python recusa sem ler o corpo).
            if not con.fechada:
                self._registrar("conexao_encerrada", {"motivo": "leitura_recusada"})
            return None
        try:
            return P.decodificar(dados)
        except P.MensagemInvalida:
            self._registrar("mensagem_invalida")
            self._enviar(con, "erro", id=None, erro="mensagem_invalida")
            return None

    def _conversar(self, con):
        ola = self._receber(con, self._tempo)
        if ola is None:
            return
        if ola["tipo"] != "ola":
            self._registrar("mensagem_invalida")
            self._enviar(con, "erro", id=None, erro="mensagem_invalida")
            return
        sequencia = P.Sequencia(ola["sessao"])
        sequencia.conferir(ola)
        self._registrar("conexao", {"origem": ola["origem"]})
        self._enviar(con, "pronto", guardiao=NOME_GUARDIAO)
        if self.freio.is_set():
            self._enviar(con, "erro", id=None, erro="freio_acionado")   # quem chega depois do freio também para
        while not self._parando.is_set():
            msg = self._receber(con)
            if msg is None:
                return
            problema = sequencia.conferir(msg)
            if problema:
                self._registrar("mensagem_recusada", {"motivo": problema})
                self._enviar(con, "erro", id=msg.get("id"), erro=problema)
                return
            if not self._tratar(con, msg):
                return

    def enviar_ao_celular(self, corpo):
        """22i: entrega ao agente o pedido que ele leva ao celular (None = retirado). O guardião não tem rede."""
        with self._trava:
            ativa, em_curso = self._ativa, self._em_curso
            if ativa is None or em_curso is None:
                return False
            # Vai num fio próprio: um agente que não lê o canal não pode prender a pergunta. Só o último envio interessa.
            self._ao_agente = (ativa, em_curso[0], corpo)
            if self._parando.is_set():
                return False
            if self._fio_celular is None:
                self._novo_fio_com_trava("guardiao-celular", self._levar_ao_agente)
                self._fio_celular = True
        self._tem_envio.set()
        return True

    def _levar_ao_agente(self):
        while not self._parando.is_set():
            self._tem_envio.wait()
            self._tem_envio.clear()
            with self._trava:
                item, self._ao_agente = self._ao_agente, None
            if item is not None:
                self._enviar(item[0], "celular", id=item[1], corpo=item[2])

    def _pedido_aberto(self, pedido_id):
        with self._trava:
            return self._em_curso is not None and self._em_curso[0] == pedido_id and not self._em_curso[1].is_set()

    def _mostrar(self, msg):
        """22l: o Flavio pediu para responder no PC. Só faz aparecer o pedido que já está aberto; não responde nada."""
        if self._pedido_aberto(msg["id"]) and self.ao_mostrar is not None:
            try:
                self.ao_mostrar()
            except Exception:
                pass

    def _do_celular(self, msg):
        if self._pedido_aberto(msg["id"]) and self.ao_celular is not None and not self.freio.is_set():
            try:
                self.ao_celular(msg["numero"], msg["assinatura"])
            except Exception:
                pass                                       # nada foi respondido: a pergunta segue aberta na janela

    def _lista_recibos(self):
        try:
            lista = [{"codigo": r["codigo"], "ferramenta": r["ferramenta"]} for r in self._recibos()]
            P.montar("lista_recibos", P.nova_sessao(), 1, recibos=lista)   # confere formato e tamanho
            return lista
        except Exception:
            return []

    def _tratar(self, con, msg):
        tipo = msg["tipo"]
        if tipo == "freio":
            self.acionar_freio("agente")
            return self._enviar(con, "erro", id=None, erro="freio_acionado")
        if tipo == "do_celular":
            self._do_celular(msg)
            return True                                    # resposta atrasada ou errada não derruba a conexão
        if tipo == "mostrar":
            self._mostrar(msg)
            return True
        if tipo == "recibos":
            return self._enviar(con, "lista_recibos", recibos=self._lista_recibos())
        if tipo == "consultar":
            with self._trava:
                guardado = self._resultados.get(msg["id"])
                em_curso = self._em_curso is not None and self._em_curso[0] == msg["id"]
                antigo = msg["id"] in self._ids_recebidos
            if guardado is None and antigo and not em_curso:
                guardado = INDETERMINADO_ANTIGO
            if guardado is not None:
                return self._enviar(con, "resultado", id=msg["id"], dados=guardado)
            return self._enviar(con, "erro", id=msg["id"], erro="ocupado" if em_curso else "desconhecido_id")
        if tipo in ("propor", "desfazer", "aprovar"):
            return self._comecar(con, msg)
        # `ola` repetido, ou um tipo de resposta enviado pelo agente.
        self._registrar("mensagem_invalida")
        self._enviar(con, "erro", id=msg.get("id"), erro="mensagem_invalida")
        return False

    def _comecar(self, con, msg):
        pedido_id = msg["id"]
        resposta, cancelado = None, None
        with self._trava:
            guardado = self._resultados.get(pedido_id)
            if guardado is not None:
                resposta = ("resultado", guardado)
            elif self._em_curso is not None:
                resposta = ("erro", "ocupado")
            elif pedido_id in self._ids_recebidos:
                resposta = ("resultado", INDETERMINADO_ANTIGO)     # nunca executa um id já recebido
            elif self.freio.is_set():
                resposta = ("erro", "freio_acionado")
            else:
                cancelado = threading.Event()
                self._em_curso = (pedido_id, cancelado)
                self._ids_recebidos.add(pedido_id)
        if resposta is not None:
            if resposta[0] == "resultado":
                return self._enviar(con, "resultado", id=pedido_id, dados=resposta[1])
            return self._enviar(con, "erro", id=pedido_id, erro=resposta[1])
        alvo = self._aprovar_pedido if msg["tipo"] == "aprovar" else self._executar_pedido
        try:
            self._novo_fio("guardiao-execucao", alvo, con, msg, cancelado)
        except Exception:
            dados = dados_recusa("recusada_falha_porta", "o guardião não conseguiu começar")
            self._guardar(pedido_id, dados)
            return self._enviar(con, "resultado", id=pedido_id, dados=dados)
        return True

    def _guardar(self, pedido_id, dados):
        with self._trava:
            self._resultados[pedido_id] = dados
            while len(self._resultados) > RESULTADOS_GUARDADOS:
                del self._resultados[next(iter(self._resultados))]
            if self._em_curso is not None and self._em_curso[0] == pedido_id:
                self._em_curso = None

    def _executar_pedido(self, con, msg, cancelado):
        pedido_id = msg["id"]
        dados = INDETERMINADO_ANTIGO
        try:
            if msg["tipo"] == "propor":
                funcao = self._executar
                marca = {"id": pedido_id, "ferramenta": msg["ferramenta"],
                         "hash_pedido": hash_pedido(msg["ferramenta"], msg["argumentos"])}
            else:
                funcao = self._desfazer
                marca = {"id": pedido_id, "ferramenta": "desfazer", "codigo": msg["codigo"]}
            if not self._registrar("inicio_execucao", marca):
                dados = dados_recusa("recusada_auditoria", "a auditoria do guardião falhou; nada foi feito")
            elif cancelado.is_set() or self.freio.is_set():
                # Freio ou queda entre o pedido e o começo: nada começa (3.8).
                dados = dados_recusa("recusada_freio", "freio acionado ou agente desconectado antes do início")
                self._registrar("resultado", {"id": pedido_id, "decisao": dados["decisao"],
                                              "estado": dados["estado_execucao"]})
            else:
                try:
                    dados = funcao(msg, cancelado)
                    P.montar("resultado", P.nova_sessao(), 1, id=pedido_id, dados=dados)   # confere o formato
                except Exception:
                    # Não dá para saber se algo mudou: indeterminado, sem nova tentativa (contrato 2).
                    dados = dados_recusa("resultado_indeterminado", "falha no guardião durante a ação; confira",
                                         "indeterminada")
                if not self._registrar("resultado", {"id": pedido_id, "decisao": dados["decisao"],
                                                     "estado": dados["estado_execucao"]}):
                    self._avisar("a auditoria falhou depois da ação %s; confira" % pedido_id[:12])
                    self.ao_alertar()
        finally:
            # Sempre libera a vaga, mesmo com SystemExit no executor; o id continua "já recebido".
            self._guardar(pedido_id, dados)
        with self._trava:
            ainda_ligada = self._ativa is con
        if ainda_ligada:   # se caiu, o agente pergunta depois com `consultar`
            self._enviar(con, "resultado", id=pedido_id, dados=dados)

    def _aprovar_pedido(self, con, msg, cancelado):
        """02.2e: a pergunta de aprovação do portão do agente aparece no terminal do guardião (3.5, 3.8).

        A resposta vai presa à sessão, ao `id` (uso único: um `id` nunca é perguntado de novo) e ao hash da
        pergunta mostrada. Freio, queda ou Ctrl+C antes da resposta: texto vazio, que o portão trata como
        recusa. A auditoria guarda só o hash da pergunta e a categoria da resposta, nunca o texto."""
        pedido_id = msg["id"]
        hash_pergunta = P.hash_texto(msg["pergunta"])
        texto = ""
        try:
            marca = {"id": pedido_id, "ferramenta": msg["ferramenta"], "hash_pedido": hash_pergunta,
                     "pedido": "aprovar"}
            if self._registrar("inicio_execucao", marca) and not (cancelado.is_set() or self.freio.is_set()):
                try:
                    texto = self._aprovar(msg, cancelado)
                except BaseException:
                    texto = ""
                if not isinstance(texto, str) or cancelado.is_set() or self.freio.is_set():
                    texto = ""
                texto = texto.strip()
                try:
                    P.montar("resposta", P.nova_sessao(), 1, id=pedido_id, texto=texto, hash=hash_pergunta)
                except P.MensagemInvalida:
                    texto = ""                       # resposta fora do formato: vale como recusa
            if cancelado.is_set() and not self.freio.is_set():
                self._registrar("cancelada_desconexao", {"id": pedido_id})   # 3.6
            if not self._registrar("resultado", {"id": pedido_id, "decisao": "aprovacao", "estado": "concluida",
                                                 "resposta": categoria_resposta(texto)}) and texto:
                texto = ""                           # aprovação que não ficou registrada não vale
                self._avisar("A auditoria falhou: a aprovação não foi enviada. Nada foi feito.")
                self.ao_alertar()
        finally:
            self._guardar(pedido_id, dados_recusa("negada", "pergunta de aprovação: não é repetida"))
        with self._trava:
            ainda_ligada = self._ativa is con
        if ainda_ligada:
            if self.freio.is_set():
                self._enviar(con, "erro", id=pedido_id, erro="freio_acionado")
            else:
                self._enviar(con, "resposta", id=pedido_id, texto=texto, hash=hash_pergunta)
