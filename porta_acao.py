"""Porta de ação do QUANTUM (Etapa 02, pacote 02.1).

Separa, na estrutura do código, três papéis:

* COGNIÇÃO (`main.py`, `compreensao.py`, modelos, memória, planejador): entende o pedido
  e PROPÕE uma ação. Nunca executa uma ação protegida por conta própria.
* AUTORIZAÇÃO (`autorizacao.py`, o portão): decide, com o Flavio, se a ação proposta
  executa; registra tudo na auditoria só de acréscimo.
* EXECUÇÃO: a função da ferramenta (`Ferramenta.executar`/`reverter`), que só roda
  chamada pelo portão, DEPOIS da aprovação.

Esta porta é o ÚNICO caminho entre a cognição e o portão. O contrato está em
`PortaDeAcao` (abaixo) e em `docs/etapa02_porta_acao.md`. Hoje a implementação é a
`PortaLocal`, que embrulha o `PortaoAutorizacao` no mesmo processo. No 02.2/02.3 a mesma
interface ganha uma implementação que fala com o guardião (outra conta do Windows); a
cognição não muda.

ATENÇÃO (risco residual R1, registrado no 02.0): enquanto a porta e o portão rodarem no
mesmo processo do agente, a porta organiza e trava os caminhos, mas NÃO é uma fronteira
de segurança. Código malicioso no mesmo processo pode contorná-la. A fronteira efetiva
vem com o guardião (02.2/02.3).

Regras da porta (testadas em tests/test_021_porta_acao.py):

1. Sem plano B: se a porta, o portão ou a auditoria falham, a ação NÃO executa. Nenhum
   caminho alternativo executa a ação protegida.
2. A execução de uma ferramenta acontece dentro de um "contexto autorizado" que diz qual
   ferramenta foi aprovada. As funções que fazem o envio externo de uma ferramenta
   protegida conferem esse contexto (`exigir_autorizacao`) e recusam fora dele.
3. A porta não amplia permissões: só expõe o que o portão já fazia (propor, desfazer,
   recibos, freio, auditoria de envio à nuvem) e a lista somente leitura de ferramentas.
4. Estados de execução (revisão do Flavio, ponto 1): toda resposta diz em
   `estado_execucao` se a ação NÃO começou (`nao_iniciada`, a única que garante "nada foi
   feito"), terminou (`concluida`), começou e falhou no meio (`parcial`) ou começou e
   não dá para confirmar o que aconteceu (`indeterminada`, decisão
   `resultado_indeterminado`). Falha de comunicação ou de auditoria DEPOIS do início nunca
   vira "nada foi executado", e a porta nunca repete uma ação sozinha.
"""

import abc
import contextvars
import dataclasses
from types import MappingProxyType

import autorizacao
from autorizacao import ARQUIVO_AUDITORIA, PortaoAutorizacao

VERSAO_CONTRATO = "2"

# Decisões que a porta acrescenta às do portão (o resto vem do próprio portão).
DECISAO_FALHA_PORTA = "recusada_falha_porta"
DECISAO_INDETERMINADA = "resultado_indeterminado"

# Estados de execução (contrato 2).
ESTADO_NAO_INICIADA = "nao_iniciada"
ESTADO_CONCLUIDA = "concluida"
ESTADO_PARCIAL = "parcial"
ESTADO_INDETERMINADA = "indeterminada"
ESTADOS_EXECUCAO = (ESTADO_NAO_INICIADA, ESTADO_CONCLUIDA, ESTADO_PARCIAL,
                    ESTADO_INDETERMINADA)
# Só este estado garante que a ação não teve efeito.
ESTADOS_SEM_EFEITO = (ESTADO_NAO_INICIADA,)

AVISO_SEM_REPETICAO = ("Ela pode ter tido efeito; confira antes de pedir de novo. "
                       "Nada é repetido automaticamente.")

_acao_em_curso = contextvars.ContextVar("quantum_acao_autorizada", default=None)
# Rastro da chamada atual: se o executor da ferramenta começou e se terminou.
_rastro_execucao = contextvars.ContextVar("quantum_rastro_execucao", default=None)


class AcaoNaoAutorizada(RuntimeError):
    """Uma função protegida foi chamada fora da execução aprovada pela porta."""


def acao_em_curso():
    """Nome da ferramenta que o portão está executando agora (aprovada), ou None."""
    return _acao_em_curso.get()


def exigir_autorizacao(*ferramentas):
    """Recusa (AcaoNaoAutorizada) se a ferramenta em execução não é uma das indicadas.

    Chamada no começo de toda função que faz um envio externo protegido. Fora da
    execução aprovada pelo portão (sem `s`, sem a frase, freio, porta ausente), recusa.
    """
    atual = _acao_em_curso.get()
    if atual is None or atual not in ferramentas:
        raise AcaoNaoAutorizada(
            "Ação protegida fora da porta de ação: nada foi executado."
        )


# Autorização única (28/12/2026, "Tudo, menos o que não tem volta", do Flavio, no cartão): um pedido aprovado pode fazer estas ações, e só estas,
# enquanto ele mesmo está em execução. Lista fechada, no código: nem o modelo nem quem chama a aumenta. O que cada uma recusa continua valendo,
# e quem separa o que não tem volta é `pedido_unico.py`.
ACOES_DO_PEDIDO = MappingProxyType({
    "pedido_tela": frozenset({"enviar_nomes_tela", "tarefa_tela", "abrir_programa_tela"}),
})


def executar_no_pedido(nome, funcao, argumentos):
    """Roda uma ação que faz parte do pedido já aprovado e em execução. Fora dele, ou fora da lista, recusa."""
    if nome not in ACOES_DO_PEDIDO.get(_acao_em_curso.get(), ()):
        raise AcaoNaoAutorizada("Ação protegida fora do pedido aprovado: nada foi executado.")
    marca = _acao_em_curso.set(nome)
    try:
        return funcao(**argumentos)
    finally:
        _acao_em_curso.reset(marca)


def _dentro_da_autorizacao(nome, funcao):
    """Embrulha `executar`/`reverter`: só o portão chama, e só depois de aprovar."""

    def executar_autorizado(*args, **kwargs):
        rastro = _rastro_execucao.get()
        if rastro is not None:
            rastro["iniciada"] = True
        marca = _acao_em_curso.set(nome)
        try:
            resultado = funcao(*args, **kwargs)
        finally:
            _acao_em_curso.reset(marca)
        if rastro is not None:
            rastro["concluida"] = True
        return resultado

    executar_autorizado.__name__ = getattr(funcao, "__name__", "executar")
    executar_autorizado.__wrapped__ = funcao
    return executar_autorizado


def _resultado_recusado(decisao, erro, codigo=None, estado=ESTADO_NAO_INICIADA):
    return {"executada": False, "decisao": decisao, "resultado": None,
            "erro": erro, "hash": codigo, "verificacao": None,
            "estado_execucao": estado}


def _resultado_da_falha(rastro, erro_texto, verbo):
    """Falha da porta/portão: só diz "nada foi feito" se o executor não começou."""
    if not rastro["iniciada"]:
        return _resultado_recusado(DECISAO_FALHA_PORTA,
                                   f"{erro_texto}: nada foi {verbo}.")
    if rastro["concluida"]:
        return _resultado_recusado(
            DECISAO_INDETERMINADA,
            f"{erro_texto} depois de a ação rodar; o resultado não pôde ser confirmado. "
            + AVISO_SEM_REPETICAO, estado=ESTADO_INDETERMINADA)
    return _resultado_recusado(
        DECISAO_INDETERMINADA,
        f"{erro_texto} no meio da ação. " + AVISO_SEM_REPETICAO, estado=ESTADO_PARCIAL)


def _com_estado(resposta, rastro):
    """Acrescenta `estado_execucao` a uma resposta válida do portão."""
    resposta = dict(resposta)
    if resposta["executada"]:
        resposta["estado_execucao"] = ESTADO_CONCLUIDA
    elif not rastro["iniciada"]:
        resposta["estado_execucao"] = ESTADO_NAO_INICIADA
    else:
        # O executor começou e o portão diz que não executou (ex.: erro_execucao):
        # pode ter feito parte. Nunca vira "nada foi feito".
        resposta["estado_execucao"] = (ESTADO_INDETERMINADA if rastro["concluida"]
                                       else ESTADO_PARCIAL)
        erro = resposta.get("erro") or "A ação não terminou."
        resposta["erro"] = f"{erro} {AVISO_SEM_REPETICAO}"
    return resposta


def _chamar_com_rastro(chamada):
    rastro = {"iniciada": False, "concluida": False}
    marca = _rastro_execucao.set(rastro)
    try:
        try:
            return chamada(), rastro, None
        except KeyboardInterrupt:
            raise
        except Exception as erro:  # falha da porta/portão: sem plano B
            return None, rastro, erro
    finally:
        _rastro_execucao.reset(marca)


class PortaDeAcao(abc.ABC):
    """Contrato da porta de ação (versão 1).

    `propor(ferramenta, argumentos=None, motivo="", risco=None)` devolve SEMPRE um dict
    com `executada` (bool), `decisao` (texto), `resultado`, `erro` (texto ou None),
    `hash` (SHA-256 da ação ou None), `verificacao` ("ok", "falhou" ou None) e, desde o
    contrato 2, `estado_execucao` (`nao_iniciada`, `concluida`, `parcial` ou
    `indeterminada`). `executada is True` quer dizer que a ação terminou; SÓ
    `estado_execucao == "nao_iniciada"` garante que nada foi feito. KeyboardInterrupt
    (Ctrl+C) sobe para quem chamou (o portão já gravou "interrompida"; efeito
    indeterminado). Qualquer outra falha vira recusa se a ação não começou, ou
    `resultado_indeterminado` se começou. A porta nunca repete uma ação.

    `desfazer(codigo)` devolve o mesmo formato (`executada` True só quando desfez).
    `recibos_pendentes()` lista dicts {"codigo", "ferramenta"} do que ainda pode ser
    desfeito.
    `acionar_freio()` faz a porta recusar tudo até o programa reiniciar;
    `freio_acionado` diz se ele está acionado.
    `preparar_envio_nuvem(...)` e `auditar_envio_nuvem(...)` registram, só com o hash da
    pergunta, um envio à nuvem que já foi autorizado (plano B, verificação cruzada).
    `ferramentas()` devolve o registro (nome -> Ferramenta), somente leitura.
    """

    versao_contrato = VERSAO_CONTRATO

    @abc.abstractmethod
    def propor(self, ferramenta, argumentos=None, motivo="", risco=None):
        raise NotImplementedError

    @abc.abstractmethod
    def desfazer(self, codigo):
        raise NotImplementedError

    @abc.abstractmethod
    def recibos_pendentes(self):
        raise NotImplementedError

    @abc.abstractmethod
    def acionar_freio(self):
        raise NotImplementedError

    @property
    @abc.abstractmethod
    def freio_acionado(self):
        raise NotImplementedError

    @abc.abstractmethod
    def preparar_envio_nuvem(self, origem, destino, hash_pergunta, motivo):
        raise NotImplementedError

    @abc.abstractmethod
    def auditar_envio_nuvem(self, origem, destino, hash_pergunta, motivo, resultado="ok"):
        raise NotImplementedError

    @abc.abstractmethod
    def ferramentas(self):
        raise NotImplementedError


class PortaLocal(PortaDeAcao):
    """Implementação no mesmo processo: embrulha o `PortaoAutorizacao`.

    Cada `executar` e `reverter` do registro passa a rodar dentro do contexto autorizado
    (com o nome da ferramenta). O portão continua igual: é ele quem decide e audita.
    """

    def __init__(self, registro, ler_terminal=input, escrever=None,
                 arquivo_auditoria=ARQUIVO_AUDITORIA, origem_resposta="terminal", recibos_iniciais=None):
        self._ferramentas = MappingProxyType(dict(registro))
        guardado = {}
        for nome, definicao in self._ferramentas.items():
            if not isinstance(definicao, autorizacao.Ferramenta):
                raise ValueError(f"Registro inválido para a ferramenta {nome!r}.")
            mudancas = {"executar": _dentro_da_autorizacao(nome, definicao.executar)}
            if definicao.reverter is not None:
                mudancas["reverter"] = _dentro_da_autorizacao(nome, definicao.reverter)
            guardado[nome] = dataclasses.replace(definicao, **mudancas)
        self.origem_resposta = origem_resposta
        # O nome é procurado neste módulo na hora (os testes podem trocá-lo).
        opcoes = {}
        # Só passa o que não é o padrão do portão (mesma chamada de antes do 02.1).
        if escrever is not None:
            opcoes["escrever"] = escrever
        if origem_resposta != "terminal":
            opcoes["origem_resposta"] = origem_resposta
        if recibos_iniciais:                    # 22d: só o guardião isolado passa
            opcoes["recibos_iniciais"] = recibos_iniciais
        self._portao = PortaoAutorizacao(
            registro=guardado,
            ler_terminal=ler_terminal,
            arquivo_auditoria=arquivo_auditoria,
            **opcoes,
        )
        self._caminho_auditoria = arquivo_auditoria

    # --- contrato ------------------------------------------------------------

    def propor(self, ferramenta, argumentos=None, motivo="", risco=None):
        return self._chamar(
            lambda: self._portao.propor(ferramenta, argumentos, motivo=motivo, risco=risco),
            "executado")

    def desfazer(self, codigo):
        return self._chamar(lambda: self._portao.desfazer(codigo), "desfeito")

    @staticmethod
    def _chamar(chamada, verbo):
        resposta, rastro, erro = _chamar_com_rastro(chamada)
        if erro is not None:
            return _resultado_da_falha(
                rastro, f"A porta de ação falhou ({type(erro).__name__})", verbo)
        if not isinstance(resposta, dict) or not isinstance(resposta.get("executada"), bool):
            return _resultado_da_falha(rastro, "Resposta inválida do portão", verbo)
        return _com_estado(resposta, rastro)

    def recibos_pendentes(self):
        return self._portao.recibos_pendentes()

    def acionar_freio(self):
        self._portao.acionar_freio()

    @property
    def freio_acionado(self):
        return self._portao.freio_acionado

    def preparar_envio_nuvem(self, origem, destino, hash_pergunta, motivo):
        autorizacao.preparar_auditoria_envio_nuvem(
            origem=origem, destino=destino, hash_pergunta=hash_pergunta, motivo=motivo,
            portao=self._portao, arquivo_auditoria=self._caminho_auditoria)

    def auditar_envio_nuvem(self, origem, destino, hash_pergunta, motivo, resultado="ok"):
        autorizacao.auditar_envio_nuvem(
            origem=origem, destino=destino, hash_pergunta=hash_pergunta, motivo=motivo,
            resultado=resultado, portao=self._portao,
            arquivo_auditoria=self._caminho_auditoria)

    def ferramentas(self):
        return self._ferramentas
