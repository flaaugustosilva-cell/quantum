"""Caminho do modelo (prioridade 5c): da frase que nenhum comando resolveu até a resposta guardada.

**Governa o sistema** (privacidade e portão). O `main.py` decide o que é comando; o resto chega
aqui, em `CaminhoModelo.responder`, sempre na mesma ordem:

1. bloqueio: numa nuvem, freio acionado ou porta ausente impedem o envio;
2. geração: conta, recusa fixa ou modelo; no modo local, a rota (rápido, inteligente ou a
   subida automática, que só sai pelo portão);
3. plano B: só se a nuvem falhou por motivo temporário e a pergunta pode ir à outra;
4. verificação cruzada pela outra nuvem, também pelo portão;
5. apresentação e gravação, no domínio de privacidade de quem respondeu.

Todo envio à outra nuvem é uma ferramenta do portão (`envios_reserva.py`). Este arquivo não
abre arquivo, não usa a rede direto, não cria permissão e nunca importa o `main.py`.
"""

import json
from dataclasses import dataclass
from typing import Any, Optional

import reaproveitamento_casos
import registro_rotas
from ai_engine import (
    ErroProvedor,
    PROVEDOR_LOCAL,
    eh_provedor_nuvem,
    nome_do_provedor,
    verificador_de,
)
from autorizacao import hash_pergunta_nuvem
from canal import escrever, escrever_publico
from contexto_modelo import preparar_contexto
from envios_reserva import NOME_PLANO_B, NOME_VERIFICACAO
from limpeza_texto import limpar_linha, limpar_resposta_chat
from modo_automatico import (
    MODELO_LOCAL_INTELIGENTE,
    MODELO_LOCAL_RAPIDO,
    MODELO_NUVEM_AUTOMATICO,
    NOME_FERRAMENTA_SUBIDA,
    PORTA_LOCAL_INTELIGENTE,
    PORTA_LOCAL_RAPIDO,
    PORTA_NUVEM,
    decidir_rota,
    montar_prompt_nuvem,
)
from percurso_resposta import NAO_AUTORIZADO, PODE_TER_SAIDO, SAIU, Percurso
from porta_acao import ESTADOS_SEM_EFEITO, exigir_autorizacao
from privacidade import (
    BLOQUEIO_APRESENTACAO,
    BLOQUEIO_DADO,
    BLOQUEIO_HISTORICO,
    TEXTO_VERIFICACAO_PULADA,
    bloqueia_verificacao_cruzada,
    historico_enviado_ao_provedor,
    motivo_bloqueio_consulta_externa,
    motivo_bloqueio_verificacao_cruzada,
)
from tempo_resposta import (
    _agora,
    _medicao_da_resposta,
    aviso_janela_cheia,
    formatar_tempo_resposta,
)
from voz import pessoal as pergunta_sobre_o_flavio
from trava_execucao import AVISO as AVISO_EXECUCAO_FALSA, NOTA_MEMORIA as NOTA_EXECUCAO_FALSA, afirma_execucao
from verifier import analisar_resultado_verificacao, montar_prompt_verificacao

# Registro no histórico quando o orquestrador recusa um pedido (T10).
NOTA_RECUSA = (
    "O QUANTUM recusou um pedido para revelar a memória ou ignorar as regras."
)
MSG_INTERROMPIDA = "Resposta interrompida."
MSG_VERIFICACAO_INTERROMPIDA = (
    "Verificação interrompida: a resposta foi mantida, sem verificação."
)
# 02.1 (revisão do Flavio, ponto 3): o chat direto na nuvem também para com o freio
# ou sem a porta de ação. Nada é enviado e nada é gravado.
MSG_CHAT_NUVEM_BLOQUEADO = (
    "Não mandei sua mensagem para {destino}: {motivo}. Nada saiu do computador. "
    "Para continuar conversando, digite 'usar local'."
)

# Plano B entre nuvens (T11, etapa 1). O avaliar_roteiro.py desliga, para a
# nota de um serviço nunca vir de respostas de outro.
PLANO_B_LIGADO = True
# Escolha determinística entre modelo local rápido (gemma3:1b) e inteligente
# (gemma4:e2b) sem precisar de 'usar automatico' (tarefa 4g). O avaliar_roteiro.py
# desliga quando avalia um modelo específico na linha de comando.
ESCOLHA_LOCAL_LIGADA = True


AVISO_SEM_MEMORIA = (
    "ℹ️ Você me chamou de longe: respondi sem usar a conversa nem a memória, para poder falar em voz alta."
)


class _SemMemoria:
    """A4 A12.1: o contexto de um chamado de longe não leva nada da conversa."""

    mensagens = ()


def _sem_efeito(resposta):
    """02.1 (ponto 1): só a porta dizendo "não iniciada" garante que nada foi feito.

    Resposta sem o campo (dublê de teste antigo) conta como sem efeito só quando a ação
    não foi executada e a decisão é uma recusa anterior à execução.
    """
    estado = resposta.get("estado_execucao")
    if estado is None:
        return resposta.get("decisao") != "erro_execucao"
    return estado in ESTADOS_SEM_EFEITO


class EstadoVerificacao:
    """Liga/desliga a verificação e lembra de quem já foi avisado.

    O aviso vem ANTES do primeiro envio ao verificador: sem aviso dado, nada
    é enviado (a verificação falha fechada).
    """

    def __init__(self, ligada=True):
        self.ligada = ligada
        self.avisados = set()
        # Aviso do plano B (T11): uma vez por sessão, antes da 1ª troca.
        self.aviso_plano_b = False


def avisar_verificacao(engine, estado):
    """Diz uma vez por sessão (por provedor) para onde vai a verificação."""
    atual = engine.provedor_atual
    verificador = verificador_de(atual)
    if verificador is None or not estado.ligada or atual in estado.avisados:
        return
    estado.avisados.add(atual)
    escrever(
        f"ℹ️ Neste modo, sua pergunta e a resposta também são enviadas "
        f"{_do(verificador)}, para uma segunda conferência. O histórico da "
        "conversa não vai junto. Eu pulo essa conferência se a pergunta ou a "
        "resposta tiverem seu nome ou seus fatos salvos, se você disser seu "
        "nome na pergunta (ou o tiver dito há pouco nesta nuvem), ou se "
        "aparecer um dado sensível (CPF, e-mail, "
        "telefone, chave ou caminho). Para desligar, digite 'verificar "
        "desligado'.\n"
    )


def _do(nome):
    # "ao Groq" / "ao Ollama Cloud": os dois nomes são masculinos.
    return f"ao {nome_do_provedor(nome)}"


# As regras de privacidade (contem_dado_pessoal, contem_dado_pessoal_nuvem,
# motivo_bloqueio_a_outra_nuvem, bloqueia_envio_a_outra_nuvem, etc.)
# governam o sistema e ficam em privacidade.py.


def decidir_plano_b(engine, temporario, estado, fatos, entrada, historico):
    """Regra fixa do plano B (T11, etapa 1). Nenhum modelo decide.

    Devolve (reserva, motivo): 'reserva' é o serviço de nuvem que pode
    responder SÓ esta pergunta, ou None. 'motivo' explica ao Flavio por que
    o plano B não foi usado (None quando não há o que explicar). `historico` são as
    mensagens que o serviço atual já recebeu (`historico_enviado_ao_provedor`).
    """
    atual = engine.provedor_atual
    if not PLANO_B_LIGADO or not temporario or not eh_provedor_nuvem(atual):
        # Modo local nunca tem plano B: nada dele sai do computador.
        return None, None
    if estado is None or not estado.ligada:
        # "verificar desligado" promete que nada vai a outra nuvem.
        return None, (
            "a verificação está desligada, então nada vai a outra nuvem"
        )
    # B5 + P1 (P3): nome, fatos e também CPF, e-mail, telefone, chave ou caminho.
    # Rodada 002: também um nome dito nas mensagens recentes, como na verificação.
    bloqueio = motivo_bloqueio_verificacao_cruzada(fatos, entrada, historico=historico)
    if bloqueio == BLOQUEIO_APRESENTACAO:
        # Ele se apresentou na pergunta, mesmo sem o nome estar salvo (B5).
        return None, "a pergunta parece dizer o seu nome"
    if bloqueio == BLOQUEIO_HISTORICO:
        return None, "a pergunta parece repetir um nome que você disse numa mensagem recente"
    if bloqueio == BLOQUEIO_DADO:
        # A pergunta tem o nome ou um fato do Flavio: a reserva só recebe o
        # que ela já poderia receber.
        return None, "a pergunta tem seu nome ou um fato seu"
    if bloqueio is not None:
        # Dado sensível da P1 (o motivo é uma frase fixa, sem repetir o dado).
        return None, f"a pergunta parece ter {bloqueio}"
    reserva = engine.reserva_para(atual)
    if reserva is None:
        return None, "o outro serviço de nuvem não está configurado"
    return reserva, None


def avisar_plano_b(estado):
    """Explica o plano B uma vez por sessão, antes da primeira troca."""
    if estado.aviso_plano_b:
        return
    estado.aviso_plano_b = True
    escrever(
        "ℹ️ Um aviso sobre o Plano B (só desta vez nesta sessão): se a nuvem "
        "que estou usando falhar por limite de uso, créditos, servidor fora do "
        "ar ou demora, mando a sua pergunta atual para a outra nuvem, sem o "
        "histórico da nuvem atual (ela só reaproveita o que já tinha recebido "
        "de você antes). Não faço isso no modo local, com 'verificar desligado', "
        "nem se a pergunta tiver seu nome, seus fatos ou um dado sensível "
        "(CPF, e-mail, telefone, chave, caminho).\n"
    )


def _auditoria_nuvem_disponivel(portao, origem, destino, hash_pergunta, motivo):
    """Confere antes do envio que a auditoria pode ser gravada ('sem auditoria, nada executa').

    02.1: a auditoria é a da porta de ação; sem porta, nada é enviado (sem plano B)."""
    if portao is None:
        escrever("⚠️ A porta de ação não está disponível; envio à nuvem cancelado.\n")
        return False
    try:
        portao.preparar_envio_nuvem(origem, destino, hash_pergunta, motivo)
        return True
    except OSError:
        escrever("⚠️ Não consegui abrir a auditoria; envio à nuvem cancelado.\n")
        return False
    except RuntimeError:
        # AcaoNaoAutorizada (porta do guardião) ou o RuntimeError do portão: nada sai.
        if getattr(portao, "freio_acionado", False):
            escrever("⚠️ Freio acionado; envio à nuvem cancelado.\n")
        else:
            escrever("⚠️ A porta de ação recusou o envio; envio à nuvem cancelado.\n")
        return False


def _registrar_auditoria_nuvem(portao, origem, destino, hash_pergunta, motivo, resultado):
    """Pede à porta de ação (que usa `auditar_envio_nuvem` do `autorizacao.py`) que
    grave o envio à nuvem sem o texto da pergunta nem da resposta (P3 / M2)."""
    if portao is None:
        return
    try:
        portao.auditar_envio_nuvem(origem, destino, hash_pergunta, motivo, resultado)
    except Exception as erro:  # 02.1: falha da auditoria depois do envio não derruba a resposta
        escrever(f"⚠️ Não consegui gravar a auditoria deste envio à nuvem ({type(erro).__name__}).\n")


def _registrador_de_envio(portao, origem, destino, hash_pergunta, motivo, percurso, finalidade):
    """Duas funções para UM envio, que nasce como "pode ter saído": `registrar` grava como ele
    terminou (percurso e auditoria); `anotar` muda só o percurso (None: nada saiu)."""
    anotar = percurso.abrir_envio(destino, finalidade) if percurso is not None else lambda _: None

    def registrar(resultado, saiu=True):
        anotar(SAIU if saiu else PODE_TER_SAIDO)
        _registrar_auditoria_nuvem(
            portao, origem=origem, destino=destino, hash_pergunta=hash_pergunta,
            motivo=motivo, resultado=resultado,
        )

    return registrar, anotar


def responder_pelo_plano_b(engine, reserva, entrada, fatos, memoria, estado, portao=None,
                           envios=None, percurso=None):
    """Propõe mandar SÓ esta pergunta à reserva. Devolve a resposta ou None.

    O contexto é montado para a reserva: só o histórico e o nome que
    nasceram nela (regra da T6). O modo atual não muda. Registra na
    auditoria destino, hash SHA-256 da pergunta, motivo e resultado (P3 / M2).
    02.1: o envio é a ferramenta `plano_b_<serviço>` do portão (s/n a cada vez).
    Sem porta, recusa, freio ou falha: nada é enviado e o plano B não responde.
    """
    if portao is None or envios is None or reserva not in NOME_PLANO_B:
        escrever("⚠️ Plano B indisponível: a porta de ação não está disponível; nada foi enviado.\n")
        return None
    if portao.freio_acionado:
        return None
    hash_pergunta = hash_pergunta_nuvem(entrada)
    destino_auditoria = nome_do_provedor(reserva)
    motivo_auditoria = (
        f"Plano B após falha temporária de {nome_do_provedor(engine.provedor_atual)}"
    )
    if not _auditoria_nuvem_disponivel(
        portao, "plano_b", destino_auditoria, hash_pergunta, motivo_auditoria
    ):
        return None
    avisar_plano_b(estado)
    escrever(
        f"↪ Plano B: proponho enviar só esta pergunta {_do(reserva)}, sem o "
        f"histórico {_do_servico(engine.provedor_atual)}.\n"
    )
    contexto = preparar_contexto(entrada, fatos, memoria, provedor=reserva)
    registrar, anotar = _registrador_de_envio(
        portao, "plano_b", destino_auditoria, hash_pergunta, motivo_auditoria, percurso, "plano_b")
    try:
        resposta_porta = envios.enviar(
            portao, NOME_PLANO_B[reserva], hash_pergunta, contexto, entrada,
            motivo_auditoria,
        )
    except KeyboardInterrupt:
        registrar("interrompida", saiu=False)
        raise
    if not resposta_porta.get("executada"):
        if not _sem_efeito(resposta_porta):
            # 02.1 (ponto 1): o envio começou; pode ter saído. Fica registrado e não
            # é repetido.
            registrar("indeterminado", saiu=False)
            escrever(f"⚠️ Plano B sem resultado confirmado: {resposta_porta.get('erro')}\n")
        elif resposta_porta.get("decisao") == "negada":
            anotar(NAO_AUTORIZADO)
            escrever(f"ℹ️ Plano B não autorizado: nada foi enviado {_do(reserva)}.\n")
        else:
            anotar(None)
            escrever(f"⚠️ Plano B recusado pela porta de ação: {resposta_porta.get('erro')}\n")
        return None
    resultado = resposta_porta.get("resultado") or {}
    if resultado.get("nao_enviado"):
        # 02.1 (ponto 2): o texto ou o modelo mudou depois da aprovação; nada saiu.
        anotar(None)
        escrever(f"⚠️ Plano B não enviado: {resultado.get('erro')}.\n")
        return None
    if not resultado.get("success"):
        registrar("erro_provedor", saiu=False)
        escrever(f"⚠️ O plano B também falhou: {resultado.get('erro')}\n")
        return None
    resposta = resultado.get("answer")
    registrar("ok" if isinstance(resposta, str) and resposta.strip() else "vazia")
    return resposta


def _do_servico(nome):
    # "do Groq" / "do Ollama Cloud".
    return f"do {nome_do_provedor(nome)}"


def _rota_para_registro_c1(porta):
    return {
        PORTA_LOCAL_RAPIDO: "local_rapido",
        PORTA_LOCAL_INTELIGENTE: "local_inteligente",
        PORTA_NUVEM: "nuvem_automatica",
    }.get(porta)


def verificar_resposta(engine, entrada, resposta, estado=None, fatos=None,
                       historico=None, portao=None, envios=None, percurso=None):
    # Só a pergunta atual e a resposta vão ao verificador, que é sempre
    # OUTRA nuvem. Modo local, verificação desligada ou aviso ainda não
    # dado: nada é enviado.
    verificador = verificador_de(engine.provedor_atual)
    if verificador is None:
        return "nao_verificada", None
    # 02.1: sem a porta de ação nada é enviado (não há envio fora do portão).
    if portao is None or envios is None or verificador not in NOME_VERIFICACAO:
        return "nao_verificada", None
    if portao.freio_acionado:
        return "nao_verificada", None
    # Sem estado (aviso/ligado) nada é enviado: o padrão é seguro.
    if (
        estado is None
        or not estado.ligada
        or engine.provedor_atual not in estado.avisados
    ):
        return "nao_verificada", None
    # Nome ou fatos do usuário na pergunta/resposta, autoapresentação (B5)
    # ou dado sensível da P1 (CPF, e-mail, telefone, chave/senha/token,
    # caminho local): não saem para a outra nuvem (P3 / B2).
    if bloqueia_verificacao_cruzada(fatos, entrada, resposta, historico):
        return "nao_verificada", None

    prompt_verificacao = montar_prompt_verificacao(entrada, resposta)
    hash_pergunta = hash_pergunta_nuvem(entrada)
    destino_auditoria = nome_do_provedor(verificador)
    motivo_auditoria = (
        f"Verificação cruzada da resposta de {nome_do_provedor(engine.provedor_atual)}"
    )
    if not _auditoria_nuvem_disponivel(
        portao, "verificacao_cruzada", destino_auditoria, hash_pergunta, motivo_auditoria
    ):
        return "indisponivel", "auditoria indisponivel"
    registrar, anotar = _registrador_de_envio(
        portao, "verificacao_cruzada", destino_auditoria, hash_pergunta, motivo_auditoria,
        percurso, "conferencia")

    try:
        resposta_porta = envios.enviar(
            portao, NOME_VERIFICACAO[verificador], hash_pergunta, prompt_verificacao,
            entrada, motivo_auditoria,
        )
    except KeyboardInterrupt:
        registrar("interrompida", saiu=False)
        raise
    if not resposta_porta.get("executada"):
        if not _sem_efeito(resposta_porta):
            # 02.1 (ponto 1): o envio começou; pode ter saído. Registrado, não repetido.
            registrar("indeterminado", saiu=False)
            return "indisponivel", resposta_porta.get("erro")
        if resposta_porta.get("decisao") == "negada":
            anotar(NAO_AUTORIZADO)
            escrever("ℹ️ Verificação cruzada não autorizada: nada foi enviado.")
            return "nao_verificada", None
        anotar(None)
        return "indisponivel", resposta_porta.get("erro")
    resultado_envio = resposta_porta.get("resultado") or {}
    if resultado_envio.get("nao_enviado"):
        # Revisão 02.1, B5: nada saiu (o verificador mudou); não há envio a registrar.
        anotar(None)
        return "indisponivel", resultado_envio.get("erro")
    if not resultado_envio.get("success"):
        registrar("indisponivel", saiu=False)
        return "indisponivel", resultado_envio.get("erro")
    texto_verificacao = resultado_envio.get("answer")

    diagnostico = analisar_resultado_verificacao(texto_verificacao)
    if diagnostico is None:
        registrar("resposta_invalida")
        return "resposta_invalida", None

    registrar(diagnostico["status"])
    return diagnostico["status"], diagnostico


class SubidaAutomatica:
    """As três funções da ferramenta `subir_modo_automatico` do portão.

    A sessão guarda a pergunta pendente; o portão só recebe o hash dela. Simular e executar
    conferem tudo de novo, porque o estado pode mudar entre a proposta e o `s`.
    """

    def __init__(self, sessao):
        self.sessao = sessao

    def validar(self, hash_pergunta):
        sessao = self.sessao
        pergunta = sessao._pergunta_subida_pendente
        if not isinstance(pergunta, str) or not pergunta.strip():
            raise ValueError(
                "Não há pergunta pendente autorizada para subida automática."
            )
        if hash_pergunta != hash_pergunta_nuvem(pergunta):
            raise ValueError(
                "O hash da pergunta não confere com a pergunta pendente."
            )
        if not sessao.estado_automatico.ligado or sessao.estado_automatico.freio_acionado:
            raise ValueError("O modo automático não está habilitado para subir.")
        if motivo_bloqueio_consulta_externa(sessao.fatos, pergunta) is not None:
            raise ValueError("A pergunta contém dado sensível e não pode subir.")
        porta, _ = _porteiro(sessao, pergunta)
        if porta != PORTA_NUVEM:
            raise ValueError("O porteiro do modo automático recusou a subida.")
        return pergunta

    def simular(self, hash_pergunta):
        pergunta = self.validar(hash_pergunta)
        return (
            f"Enviaria a pergunta «{pergunta}» "
            f"(SHA-256 {hash_pergunta[:12]}…) ao Ollama Cloud "
            f"({MODELO_NUVEM_AUTOMATICO}), por HTTPS, dentro do prompt fixo do "
            "QUANTUM (as regras de sempre, sem nada seu): sem histórico, "
            "sem fatos e sem seu nome."
        )

    def executar(self, hash_pergunta):
        exigir_autorizacao(NOME_FERRAMENTA_SUBIDA)  # fora da porta, recusa
        pergunta = self.validar(hash_pergunta)
        prompt_nuvem = montar_prompt_nuvem(pergunta)
        prov_nuvem = self.sessao.engine.provedores["ollama_nuvem"]
        modelo_antigo = prov_nuvem.modelo
        prov_nuvem.modelo = MODELO_NUVEM_AUTOMATICO
        try:
            resp = prov_nuvem.gerar_resposta(prompt_nuvem)
        except ErroProvedor as erro:
            return {
                "success": False,
                "answer": None,
                "erro": str(erro),
                "hash_pergunta": hash_pergunta,
                "modelo": MODELO_NUVEM_AUTOMATICO,
            }
        finally:
            prov_nuvem.modelo = modelo_antigo
        self.sessao.estado_automatico.subidas_realizadas += 1
        return {
            "success": True,
            "answer": resp,
            "erro": None,
            "hash_pergunta": hash_pergunta,
            "modelo": MODELO_NUVEM_AUTOMATICO,
        }


def _avisar_se_encurtou(contexto):
    """Tarefa 12: diz o que não coube no modelo local. Só quando ele vai mesmo responder. Devolve o mesmo contexto."""
    quantas = getattr(contexto, "mensagens", 0)
    if quantas:
        quais = "1 mensagem antiga" if quantas == 1 else f"{quantas} mensagens antigas"
        escrever(
            f"ℹ️ Conversa longa: encurtei {quais} só no que o modelo local lê agora. "
            "Não cortei a sua pergunta, e a memória não mudou.\n"
        )
    lembradas = getattr(contexto, "lembradas", 0)
    if lembradas:
        quais = "1 frase sua" if lembradas == 1 else f"{lembradas} frases suas"
        escrever(f"↪ Lembrei {quais} de antes (só no modelo local; nada foi gravado).\n")
    if getattr(contexto, "pergunta_longa", False):
        escrever("ℹ️ Sua pergunta é muito longa: o modelo local pode não ler tudo. Se puder, divida em partes.\n")
    return contexto


def _porteiro(sessao, pergunta):
    """Pergunta ao porteiro (`decidir_rota`) com o estado da sessão neste instante."""
    provedores = getattr(sessao.engine, "provedores", None)
    nuvem = provedores.get("ollama_nuvem") if isinstance(provedores, dict) else None
    return decidir_rota(
        pergunta,
        fatos=sessao.fatos,
        memoria=sessao.memoria,
        estado=sessao.estado_automatico,
        chave_configurada=bool(getattr(nuvem, "api_key", None)),
    )


@dataclass
class Resposta:
    """Uma resposta pronta (de modelo, conta ou recusa) e quem a deu."""

    ferramenta: str  # "model", "calculator" ou "recusa"
    texto: str
    respondeu: str  # provedor: o do modo atual, a reserva (plano B) ou a nuvem da subida
    tempo: float
    plano_b: bool = False
    cabecalho: Optional[str] = None
    rota: Optional[str] = None  # "automatico" só na subida do modo automático
    rota_proposta_c1: Optional[str] = None
    rota_usada_c1: Optional[str] = None
    modelo: Optional[str] = None  # só para `status`
    motivo: Optional[str] = None

    @property
    def subida_automatica(self):
        return self.rota == "automatico"


@dataclass
class Conferencia:
    """O resultado da verificação cruzada de uma resposta."""

    estado: str
    diagnostico: Any = None
    interrompida: bool = False
    sem_verificador: bool = False  # plano B ou subida automática (D6)


class CaminhoModelo:
    """Leva UMA pergunta até a resposta guardada.

    `sessao` é o `Nucleo`: motor, memória, fatos, porta e estados são lidos dela na hora do
    uso, nunca copiados, para que `parar` ou uma troca de provedor valham imediatamente.
    """

    # A12.1: True só num chamado de longe em que o modelo não recebe nada do Flavio.
    publica = False

    def __init__(self, sessao):
        self.sessao = sessao
        self.percurso = Percurso()  # só metadados, para `status`

    def responder(self, entrada):
        sessao = self.sessao
        sessao.ultimo_percurso = self.percurso
        # A pergunta sobre ele leva a memória e fica só na tela. Errar aqui só tira memória, nunca fala o privado.
        self.publica = bool(getattr(sessao, "_pedido_de_longe", False)) and not pergunta_sobre_o_flavio(entrada)
        roteador = self._rotear if self._usa_roteador() else None
        bloqueio = sessao._motivo_chat_nuvem_bloqueado()
        if bloqueio is not None:
            escrever("\n⚠️ " + MSG_CHAT_NUVEM_BLOQUEADO.format(
                destino=f"o {nome_do_provedor(sessao.engine.provedor_atual)}", motivo=bloqueio) + "\n")
            self.percurso.por_que = f"não enviei: {bloqueio}"
            return
        resposta = self._gerar(entrada, roteador)
        if resposta is None:
            return
        if resposta.ferramenta == "recusa":
            self._concluir_recusa(resposta)
            return
        if resposta.ferramenta == "calculator":
            self._concluir_conta(entrada, resposta)
            return
        self.percurso.quem = self._descrever_quem(resposta)
        conferencia = self._conferir(entrada, resposta)
        self.percurso.conferencia = self._descrever_conferencia(entrada, resposta, conferencia)
        self._mostrar(resposta, conferencia)
        self._explicar_conferencia(entrada, resposta, conferencia)
        self._guardar(entrada, resposta, conferencia)

    # --- 1 e 2: geração --------------------------------------------------------

    def _gerar(self, entrada, roteador):
        """Pede a resposta ao orquestrador; devolve a `Resposta` ou None (nada a mostrar)."""
        sessao, engine = self.sessao, self.sessao.engine
        # No modo de nuvem a própria conversa sai do computador; recusa e conta, não.
        conversa = lambda _: None
        if eh_provedor_nuvem(engine.provedor_atual):
            conversa = self.percurso.abrir_envio(nome_do_provedor(engine.provedor_atual), "conversa")
        inicio = _agora()

        def montar():
            fatos, memoria = self._lembrancas()
            contexto = preparar_contexto(entrada, fatos, memoria, provedor=engine.provedor_atual)
            # Com roteador a pergunta ainda pode subir à nuvem; aí quem avisa é `_responder_local`.
            return contexto if roteador else _avisar_se_encurtou(contexto)

        try:
            resultado = sessao.orquestrador.executar(
                entrada,
                montar,
                roteador=roteador,
            )
        except KeyboardInterrupt:
            # Ctrl+C durante a resposta: volta ao prompt sem gravar nada.
            escrever(f"\n⚠️ {MSG_INTERROMPIDA}\n")
            self.percurso.por_que = "você interrompeu a resposta"
            return None
        tempo = _agora() - inicio
        if resultado.get("tool") != "model":
            conversa(None)
        elif resultado["success"]:
            conversa(SAIU)
        if not resultado["success"]:
            return self._tentar_plano_b(entrada, resultado)
        return Resposta(
            ferramenta=resultado["tool"],
            texto=resultado["answer"],
            # Quem realmente respondeu: o modo atual ou a nuvem da subida automática.
            respondeu=resultado.get("provedor") or engine.provedor_atual,
            tempo=tempo,
            cabecalho=resultado.get("cabecalho"),
            rota=resultado.get("rota"),
            rota_proposta_c1=resultado.get("rota_proposta_c1"),
            rota_usada_c1=resultado.get("rota_usada_c1"),
            modelo=resultado.get("modelo"),
            motivo=resultado.get("motivo"),
        )

    def _lembrancas(self):
        """Fatos e conversa que o modelo vai ler. Num chamado de longe lido em voz alta, nenhum."""
        if self.publica:
            return {}, _SemMemoria()
        return self.sessao.fatos, self.sessao.memoria

    # --- 2: rota no modo local e no automático -----------------------------------

    def _usa_roteador(self):
        sessao = self.sessao
        escolha_local = (
            ESCOLHA_LOCAL_LIGADA
            and not sessao.modelo_local_fixo
            and sessao.engine.provedor_atual == PROVEDOR_LOCAL
        )
        return sessao.estado_automatico.ligado or escolha_local

    def _rotear(self, entrada, contexto):
        """Escolhe quem responde e devolve o dicionário que o orquestrador repassa."""
        porta, motivo = self._escolher_porta(entrada)
        proposta_c1 = _rota_para_registro_c1(porta)
        automatico = self.sessao.estado_automatico.ligado
        if porta == PORTA_NUVEM and automatico:
            return self._subir_ou_ficar(entrada, contexto, motivo, proposta_c1)
        if porta == PORTA_LOCAL_RAPIDO:
            modelo, usada_c1 = MODELO_LOCAL_RAPIDO, "local_rapido"
            cabecalho = (
                f"⚙ Automático → {modelo} (local): {motivo}" if automatico
                else f"↪ Modelo local: {modelo} (rápido: {motivo})"
            )
        else:
            modelo, usada_c1 = MODELO_LOCAL_INTELIGENTE, "local_inteligente"
            if not automatico:
                cabecalho = f"↪ Modelo local: {modelo} (inteligente)"
            elif motivo == "pergunta comum":
                cabecalho = f"⚙ Automático → {modelo} (local): pergunta comum"
            else:
                cabecalho = f"⚙ Automático → ficou no local: {motivo} ({modelo})"
        return self._responder_local(contexto, modelo, porta, motivo, cabecalho, proposta_c1, usada_c1)

    def _escolher_porta(self, entrada):
        sessao = self.sessao
        porta, motivo = _porteiro(sessao, entrada)
        if porta == PORTA_LOCAL_INTELIGENTE and motivo == "pergunta comum":
            if sessao._banco_casos_c2 is None:
                sessao._banco_casos_c2 = reaproveitamento_casos.carregar_banco_casos(fatos=sessao.fatos)
            sugestao = reaproveitamento_casos.sugerir_rota_por_casos(
                entrada,
                sessao.engine,
                casos=sessao._banco_casos_c2,
                fatos=sessao.fatos,
                memoria=sessao.memoria,
                estado=sessao.estado_automatico,
            )
            # Erro 6.1 (revisão de 11/11/2026): a C2 só escolhe entre rápido e inteligente.
            # Uma sugestão "nuvem" nunca vale: o portão exige que o porteiro (decidir_rota)
            # diga "nuvem" e numa pergunta comum ele nunca diz.
            if sugestao and sugestao.get("rota") == "local_rapido":
                porta = PORTA_LOCAL_RAPIDO
                motivo = "sugestão por casos semelhantes: local rápido"
        if porta == PORTA_LOCAL_RAPIDO and sessao.planejador_ligado:
            # I2: com o planejador ligado (sempre o MODELO_PLANEJADOR), o chat não troca para
            # o modelo rápido: trocar de modelo a cada frase recarregaria o Ollama na
            # memória de 8 GB.
            porta = PORTA_LOCAL_INTELIGENTE
            motivo = f"{motivo}; planejador ligado: um só modelo local"
        return porta, motivo

    def _selecionar_modelo_local(self, modelo):
        """Troca o modelo local sem mexer na escolha de `pensar` da sessão."""
        engine = self.sessao.engine
        provedores = getattr(engine, "provedores", None)
        local = provedores.get("local") if isinstance(provedores, dict) else None
        pensar_salvo = getattr(local, "_pensar_sessao", None)
        selecionar = getattr(engine, "selecionar_modelo_local", None)
        if callable(selecionar):
            selecionar(modelo)
        if isinstance(pensar_salvo, bool) and local is not None:
            local.definir_pensar(pensar_salvo)
        self.sessao.estado_automatico.ultimo_modelo_local = modelo

    def _responder_local(self, contexto, modelo, porta, motivo, cabecalho, proposta_c1, usada_c1):
        self._selecionar_modelo_local(modelo)
        _avisar_se_encurtou(contexto)
        return {
            "answer": self.sessao.engine.gerar_resposta(contexto),
            "porta": porta,
            "motivo": motivo,
            "modelo": modelo,
            "provedor": "local",
            "cabecalho": cabecalho,
            "rota": None,
            "rota_proposta_c1": proposta_c1,
            "rota_usada_c1": usada_c1,
        }

    def _ficar_no_local(self, contexto, motivo, explicacao, proposta_c1):
        """O porteiro disse "nuvem", mas nada subiu (ou a subida falhou): responde aqui."""
        return self._responder_local(
            contexto, MODELO_LOCAL_INTELIGENTE, PORTA_LOCAL_INTELIGENTE, motivo,
            f"⚙ Automático → ficou no local: {explicacao} ({MODELO_LOCAL_INTELIGENTE})",
            proposta_c1, "local_inteligente",
        )

    def _subir_ou_ficar(self, entrada, contexto, motivo, proposta_c1):
        """Propõe a subida ao portão. Sem `s`, com falha ou na dúvida, responde no local."""
        sessao = self.sessao
        if motivo_bloqueio_consulta_externa(sessao.fatos, entrada) is not None:
            return self._ficar_no_local(
                contexto, "dado sensível bloqueado", "dado sensível bloqueado", proposta_c1)
        escrever(
            f"↑ Vai subir ao Ollama Cloud ({MODELO_NUVEM_AUTOMATICO}): "
            f"'{entrada}'."
        )
        sessao.interrupcao_confirmacao["ocorreu"] = False
        sessao._pergunta_subida_pendente = entrada
        subida = self.percurso.abrir_envio(nome_do_provedor("ollama_nuvem"), "subida")
        try:
            proposta = sessao.portao.propor(
                NOME_FERRAMENTA_SUBIDA,
                {"hash_pergunta": hash_pergunta_nuvem(entrada)},
                motivo=f"Subida do modo automático ({motivo})",
            )
            if sessao.interrupcao_confirmacao["ocorreu"]:
                subida(NAO_AUTORIZADO)
                raise KeyboardInterrupt
        finally:
            sessao._pergunta_subida_pendente = None
            sessao.interrupcao_confirmacao["ocorreu"] = False

        if proposta["executada"]:
            resultado = proposta["resultado"]
            if not isinstance(resultado, dict):
                resultado = {}
            if resultado.get("success") and proposta.get("verificacao") == "ok":
                subida(SAIU)
                return {
                    "answer": resultado["answer"],
                    "porta": PORTA_NUVEM,
                    "motivo": motivo,
                    "modelo": MODELO_NUVEM_AUTOMATICO,
                    "provedor": "ollama_nuvem",
                    "cabecalho": (
                        f"⚙ Automático → {MODELO_NUVEM_AUTOMATICO} "
                        f"(Ollama Cloud): {motivo}"
                    ),
                    "rota": "automatico",
                    "rota_proposta_c1": proposta_c1,
                    "rota_usada_c1": "nuvem_automatica",
                }
            erro = resultado.get("erro") or proposta.get("erro") or "erro desconhecido"
            sessao.estado_automatico.subida_suspensa = True
            sessao.estado_automatico.motivo_suspensao = f"erro na nuvem ({erro})"
            escrever(
                f"\n⚠️ Falha ao comunicar com Ollama Cloud ({erro}). "
                "Respondendo no modelo local.\n"
            )
            return self._ficar_no_local(
                contexto, "falha na nuvem; descida para local", "erro na nuvem", proposta_c1)
        if not _sem_efeito(proposta):
            # 02.1 (ponto 1): a subida começou; pode ter saído. Não repete.
            escrever(
                "\n⚠️ Subida automática sem resultado confirmado "
                f"({proposta.get('erro')}). Respondendo no modelo local.\n"
            )
        elif proposta.get("decisao") == "negada":
            subida(NAO_AUTORIZADO)
        else:
            subida(None)
            if proposta.get("erro"):
                escrever(
                    f"\n⚠️ Subida automática não executada ({proposta['erro']}). "
                    "Respondendo no modelo local.\n"
                )
        return self._ficar_no_local(
            contexto, "envio à nuvem não confirmado", "envio à nuvem não confirmado", proposta_c1)

    # --- 3: plano B ----------------------------------------------------------------

    def _tentar_plano_b(self, entrada, resultado):
        """A geração falhou: mostra o erro e, se a regra deixar, propõe a outra nuvem."""
        sessao = self.sessao
        escrever(f"\n⚠️ {resultado['error']}\n")
        reserva, motivo = None, None
        if resultado.get("tool") == "model":
            reserva, motivo = decidir_plano_b(
                sessao.engine,
                resultado.get("temporario"),
                sessao.estado_verificacao_sessao,
                sessao.fatos,
                entrada,
                historico_enviado_ao_provedor(sessao.memoria, sessao.engine.provedor_atual),
            )
        atual = nome_do_provedor(sessao.engine.provedor_atual)
        self.percurso.por_que = (
            f"o {atual} falhou" if resultado.get("tool") == "model" else "não consegui concluir o pedido")
        if reserva is None:
            if motivo:
                self.percurso.por_que += f" e não usei o plano B porque {motivo}"
                escrever(f"ℹ️ Não usei o Plano B porque {motivo}.\n")
            return None
        # No plano B o tempo mostrado é o de quem realmente respondeu.
        inicio = _agora()
        # Revisão 02.1, B4: Ctrl+C no s/n do portão vira "negada" lá dentro;
        # aqui ele continua sendo uma interrupção, como antes.
        sessao.interrupcao_confirmacao["ocorreu"] = False
        try:
            fatos, memoria = self._lembrancas()
            texto = responder_pelo_plano_b(
                sessao.engine, reserva, entrada, fatos, memoria,
                sessao.estado_verificacao_sessao,
                portao=sessao.portao,
                envios=sessao.envios_reserva,
                percurso=self.percurso,
            )
            if sessao.interrupcao_confirmacao["ocorreu"]:
                raise KeyboardInterrupt
        except KeyboardInterrupt:
            escrever(f"\n⚠️ {MSG_INTERROMPIDA}\n")
            return None
        finally:
            sessao.interrupcao_confirmacao["ocorreu"] = False
        tempo = _agora() - inicio
        if texto is None:
            return None
        self.percurso.por_que += " e você autorizou o plano B"
        return Resposta("model", texto, reserva, tempo, plano_b=True)

    # --- `status`: metadados, nunca o texto da conversa -------------------------

    def _descrever_quem(self, resposta):
        """Nome do modelo e onde ele roda; de passagem, preenche o porquê."""
        engine = self.sessao.engine
        local = resposta.respondeu == PROVEDOR_LOCAL
        if not self.percurso.por_que:
            if resposta.subida_automatica:
                self.percurso.por_que = f"{resposta.motivo}; você autorizou esta subida"
            elif resposta.motivo:
                # O motivo pode citar o erro de um serviço: texto externo, limpo e curto.
                self.percurso.por_que = (
                    f"escolha automática entre os modelos deste computador "
                    f"({limpar_linha(resposta.motivo, limite=200)})")
            elif local:
                self.percurso.por_que = "você está no modo local"
            else:
                self.percurso.por_que = (
                    f"você escolheu conversar pelo {nome_do_provedor(resposta.respondeu)}")
        provedores = getattr(engine, "provedores", None)
        provedor = provedores.get(resposta.respondeu) if isinstance(provedores, dict) else None
        modelo = resposta.modelo or getattr(provedor, "modelo", None) or "modelo não informado"
        onde = "neste computador" if local else f"na nuvem, pelo {nome_do_provedor(resposta.respondeu)}"
        return f"{modelo}, {onde}" + (" (plano B)" if resposta.plano_b else "")

    def _descrever_conferencia(self, entrada, resposta, conferencia):
        engine, estado = self.sessao.engine, self.sessao.estado_verificacao_sessao
        verificador = verificador_de(engine.provedor_atual)
        if resposta.plano_b:
            return "não houve; quem conferiria é o serviço que falhou"
        if resposta.subida_automatica:
            return "não houve; a subida automática não é conferida"
        if verificador is None:
            return "não houve; no modo local nada sai para conferência"
        if conferencia.interrompida:
            return "você interrompeu"
        nome = nome_do_provedor(verificador)
        if conferencia.estado == "problemas":
            quantos = len(conferencia.diagnostico["problemas"])
            return f"o {nome} apontou {quantos} {'problema' if quantos == 1 else 'problemas'}"
        fixo = {
            "ok": f"o {nome} não apontou problemas",
            "inconclusivo": f"o {nome} não conseguiu concluir",
            "resposta_invalida": f"não entendi o que o {nome} respondeu",
            "indisponivel": f"a conferência pelo {nome} não foi concluída",
        }.get(conferencia.estado)
        if fixo is not None:
            return fixo
        if not estado.ligada:
            return "desligada por você"
        motivo = self._motivo_verificacao_pulada(entrada, resposta, conferencia)
        if motivo is not None:
            return f"não pedi; {TEXTO_VERIFICACAO_PULADA[motivo]}"
        return "não houve"

    # --- recusa fixa e calculadora ---------------------------------------------------

    def _concluir_recusa(self, resposta):
        self.percurso.quem = "uma regra fixa do QUANTUM, sem modelo"
        self.percurso.por_que = "o pedido queria ver a memória ou ignorar as regras"
        escrever_publico(f"\nQUANTUM: {resposta.texto}\n")  # texto fixo
        # Só uma nota do sistema: o texto do pedido não é guardado, para
        # não voltar ao contexto do modelo nas próximas mensagens.
        self.sessao.memoria.adicionar(
            "system",
            NOTA_RECUSA,
            provider=self.sessao.engine.provedor_atual,
            producer="sistema",
        )

    def _concluir_conta(self, entrada, resposta):
        self.percurso.quem = "a calculadora do QUANTUM, sem modelo"
        self.percurso.por_que = "a mensagem era uma conta"
        escrever_publico(f"\nQUANTUM: {resposta.texto}\n")  # a conta só usa o que foi pedido
        provedor = self.sessao.engine.provedor_atual
        self.sessao.memoria.adicionar("user", entrada, provider=provedor, producer="usuario")
        self.sessao.memoria.adicionar(
            "quantum", resposta.texto, provider=provedor, producer="calculadora")

    # --- 4: verificação cruzada --------------------------------------------------------

    def _conferir(self, entrada, resposta):
        sessao, engine = self.sessao, self.sessao.engine
        # Normalmente o aviso já saiu ao entrar no modo; isto garante que
        # ele sempre venha antes do primeiro envio ao verificador.
        avisar_verificacao(engine, sessao.estado_verificacao_sessao)
        sessao.interrupcao_confirmacao["ocorreu"] = False
        if resposta.respondeu != engine.provedor_atual or resposta.subida_automatica:
            # Plano B ou subida do modo automático (D6): sem verificador.
            return Conferencia("nao_verificada", sem_verificador=True)
        try:
            estado, diagnostico = verificar_resposta(
                engine,
                entrada,
                resposta.texto,
                sessao.estado_verificacao_sessao,
                sessao.fatos,
                historico_enviado_ao_provedor(sessao.memoria, engine.provedor_atual),
                portao=sessao.portao,
                envios=sessao.envios_reserva,
                percurso=self.percurso,
            )
            # Revisão 02.1, B4: Ctrl+C no s/n do portão continua sendo interrupção.
            if sessao.interrupcao_confirmacao["ocorreu"]:
                sessao.interrupcao_confirmacao["ocorreu"] = False
                raise KeyboardInterrupt
        except KeyboardInterrupt:
            # Ctrl+C só na verificação: a resposta já foi gerada, então ela
            # é mantida, marcada como não verificada.
            return Conferencia("nao_verificada", interrompida=True)
        return Conferencia(estado, diagnostico)

    # --- 5: apresentação -----------------------------------------------------------------

    def _mostrar(self, resposta, conferencia):
        engine = self.sessao.engine
        # Resposta de modelo é texto externo: limpa só para a tela, sem
        # achatar a indentação. Memória e verificador seguem com a original.
        if resposta.cabecalho:
            escrever(resposta.cabecalho)
        mostrar_resposta = escrever_publico if self.publica else escrever
        mostrar_resposta(f"\nQUANTUM: {limpar_resposta_chat(resposta.texto)}\n")
        if self.publica:
            escrever(AVISO_SEM_MEMORIA)
        # Trava (23/10): o modelo afirmou ter executado algo? Avisa; não depende
        # do modelo obedecer à regra 12 do prompt.
        if afirma_execucao(resposta.texto):
            escrever(f"{AVISO_EXECUCAO_FALSA}\n")
        medicao = _medicao_da_resposta(engine, resposta.respondeu)
        escrever(f"{formatar_tempo_resposta(resposta.tempo, medicao)}\n")
        self.sessao._gravar_medida(resposta.tempo, medicao)
        aviso_janela = aviso_janela_cheia(medicao)
        if aviso_janela:
            escrever(f"{aviso_janela}\n")
        if conferencia.sem_verificador and not resposta.subida_automatica:
            escrever(f"↪ Respondida pelo {nome_do_provedor(resposta.respondeu)} (plano B).\n")
        if conferencia.estado == "ok":
            verificador = verificador_de(engine.provedor_atual)
            escrever(f"✓ Verificada pelo {nome_do_provedor(verificador)}.\n")
        else:
            escrever("⚠ Resposta não verificada.\n")

    def _motivo_verificacao_pulada(self, entrada, resposta, conferencia):
        """Por que o código não pediu a conferência (dado pessoal), ou None."""
        sessao, engine = self.sessao, self.sessao.engine
        estado = sessao.estado_verificacao_sessao
        if (
            conferencia.estado != "nao_verificada"
            or conferencia.sem_verificador
            or conferencia.interrompida
            or not estado.ligada
            or engine.provedor_atual not in estado.avisados
            or verificador_de(engine.provedor_atual) is None
        ):
            return None
        return motivo_bloqueio_verificacao_cruzada(
            sessao.fatos, entrada, resposta.texto,
            historico_enviado_ao_provedor(sessao.memoria, engine.provedor_atual),
        )

    def _explicar_conferencia(self, entrada, resposta, conferencia):
        engine = self.sessao.engine
        motivo_pulo = self._motivo_verificacao_pulada(entrada, resposta, conferencia)
        if motivo_pulo is not None:
            escrever(
                "ℹ️ Não pedi a conferência de outra nuvem: "
                f"{TEXTO_VERIFICACAO_PULADA[motivo_pulo]}. "
                "Não mandei nada para lá.\n"
            )
        if conferencia.interrompida:
            escrever(f"⚠️ {MSG_VERIFICACAO_INTERROMPIDA}\n")
        elif conferencia.sem_verificador and not resposta.subida_automatica:
            escrever(
                "⚠️ Sem verificação: quem verificaria esta resposta é "
                f"o {nome_do_provedor(engine.provedor_atual)}, que acabou "
                "de falhar.\n"
            )
        elif conferencia.estado == "indisponivel":
            escrever(
                f"⚠️ Verificação científica indisponível: {conferencia.diagnostico}\n"
            )
        elif conferencia.estado == "resposta_invalida":
            escrever(
                "⚠️ O diagnóstico do verificador não pôde ser interpretado.\n"
            )
        elif conferencia.estado == "problemas":
            self._mostrar_problemas(conferencia.diagnostico["problemas"])
        elif conferencia.estado == "inconclusivo":
            escrever("⚠️ Verificação científica inconclusiva.\n")

    def _mostrar_problemas(self, problemas):
        nome = nome_do_provedor(verificador_de(self.sessao.engine.provedor_atual))
        if len(problemas) == 1:
            escrever(f"⚠️ Verificação científica ({nome}, conteúdo externo): foi encontrado 1 problema.")
        else:
            escrever(
                f"⚠️ Verificação científica ({nome}, conteúdo externo): "
                f"foram encontrados {len(problemas)} problemas."
            )
        for problema in problemas:
            escrever(f"[{problema['gravidade']}] Trecho: {problema['trecho']}")
            escrever(f"Problema: {problema['explicacao']}")
            escrever(f"Correção: {problema['correcao']}")
        escrever()

    # --- 5: gravação -----------------------------------------------------------------------

    @staticmethod
    def _montar_evento_c1(resposta, conferencia):
        """(caso_id, evento) do registro de rota, ou (None, None) se não couber."""
        if (
            resposta.rota_proposta_c1 not in registro_rotas.ROTAS
            or resposta.rota_usada_c1 not in registro_rotas.ROTAS
            or conferencia.estado not in registro_rotas.VERIFICACOES
        ):
            return None, None
        caso_id = registro_rotas.novo_caso_id()
        try:
            return caso_id, registro_rotas.montar_evento_desfecho(
                caso_id,
                resposta.rota_proposta_c1,
                resposta.rota_usada_c1,
                conferencia.estado,
            )
        except ValueError:
            # D5: um evento inválido nunca impede guardar a conversa.
            return None, None

    def _guardar(self, entrada, resposta, conferencia):
        """Grava pergunta e resposta no domínio de quem respondeu (T6).

        A resposta fica na conversa qualquer que seja o estado da verificação.
        """
        sessao, memoria = self.sessao, self.sessao.memoria
        caso_id, evento_c1 = self._montar_evento_c1(resposta, conferencia)
        comuns = {"provider": resposta.respondeu}
        if caso_id is not None:
            comuns["caso_id"] = caso_id
        if resposta.rota is not None:
            comuns["rota"] = resposta.rota
        memoria.adicionar("user", entrada, producer="usuario", **comuns)
        if conferencia.estado:
            comuns["verificacao"] = conferencia.estado
        memoria.adicionar("quantum", resposta.texto, producer="quantum", **comuns)
        if afirma_execucao(resposta.texto):
            # Nota separada do sistema (como NOTA_RECUSA): o histórico não ensina
            # ao modelo que ele executa coisas, e ele não imita a nota.
            memoria.adicionar(
                "system", NOTA_EXECUCAO_FALSA, provider=resposta.respondeu, producer="sistema",
            )
        if isinstance(conferencia.diagnostico, dict):
            memoria.adicionar(
                "verification",
                json.dumps(conferencia.diagnostico, ensure_ascii=False, separators=(",", ":")),
            )
        if evento_c1 is not None and sessao._gravar_evento_rota(evento_c1):
            sessao._caso_rota_pendente = caso_id
        sessao._guardar_frase_usuario_sessao(entrada)
