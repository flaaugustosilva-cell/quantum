"""Autorização única: um sim do Flavio vale para o pedido inteiro na tela, menos o que não tem volta.

Pedido dele (28/12/2026): "se for um pedido com várias tarefas, eu autorizando uma vez só"; no cartão, "Tudo, menos o que não tem volta".
Desenho em `docs/tela_etapa6_autorizacao_unica.md`.

- O pedido é UMA ação no portão (`pedido_tela`, irreversível), com o objetivo, a janela, os programas citados e os limites. Sem o sim, nada acontece.
- Enquanto ela roda, a `PortaDoPedido` faz o papel do portão para as listas de passos, os envios de nomes e as aberturas DESTE pedido. Cada uma é
  anotada na auditoria antes de acontecer e no fim; se a anotação falhar, ou com o freio dado, nada é feito.
- Apagar, enviar, publicar, instalar, salvar, trocar um texto inteiro e botão desconhecido NÃO passam por ela: a tarefa para, e a ação vai ao
  guardião com o próprio pedido, como sempre foi.

Etapa do ciclo: agir. Nível de autonomia: 3 (pedido autorizado, com limites; nunca delegável).
"""

import json
import time

import porta_acao
from autorizacao import RISCO_LEITURA, Ferramenta
from botoes_tela import NOME_ABRIR, NOME_BARRA, NOME_LER, NOME_TAREFA

NOME_PEDIDO = "pedido_tela"
NOME_ANOTAR = "anotar_pedido_tela"
NOME_PLANEJAR = "enviar_nomes_tela"
MAX_SEGUNDOS_PEDIDO = 600  # do sim até a última ação começar
_LEITURAS = frozenset({NOME_LER, NOME_BARRA})


def _anotar(acao, detalhes):
    return {"anotada": acao}


def registro_da_anotacao():
    """Uma leitura que não lê nada: existe para o portão gravar na auditoria, antes de cada ação do pedido, o que ela é."""
    return {NOME_ANOTAR: Ferramenta(nome=NOME_ANOTAR, risco=RISCO_LEITURA, executar=_anotar)}


def _recusa(erro, estado=porta_acao.ESTADO_NAO_INICIADA):
    return {"executada": False, "resultado": None, "erro": erro, "estado_execucao": estado}


class PortaDoPedido:
    """O que o `AgenteTarefa` usa como porta enquanto o pedido aprovado roda. Vale para um pedido e acaba com ele."""

    def __init__(self, portao, executores, precisa_de_outro_sim, programas, relogio=time.monotonic, conferir=lambda: None):
        """`executores`: {nome: função} das três ações. `precisa_de_outro_sim(argumentos)`: a lista tem algo sem volta?
        `programas`: os nomes que apareceram no pedido aprovado. `conferir`: levanta um erro com Esc, freio ou sem o guardião."""
        self._portao = portao
        self._executores = executores
        self._precisa_de_outro_sim = precisa_de_outro_sim
        self._programas = frozenset(programas)
        self._relogio = relogio
        self._conferir = conferir
        self._limite = relogio() + MAX_SEGUNDOS_PEDIDO
        guardiao_aberto = getattr(portao, "guardiao_aberto", None)
        if guardiao_aberto is not None:  # perdeu o contato com o guardião no meio: as mãos param, como em qualquer ação
            self.guardiao_aberto = guardiao_aberto
        self.separada = None  # argumentos da lista que ficou para um sim só dela

    @property
    def freio_acionado(self):
        return self._portao.freio_acionado

    def propor(self, ferramenta, argumentos=None, motivo="", risco=None):
        if ferramenta in _LEITURAS:
            return self._portao.propor(ferramenta, argumentos, motivo=motivo)
        if ferramenta not in self._executores:
            return _recusa("Fora do que o pedido aprovado cobre.")
        argumentos = json.loads(json.dumps(argumentos or {}))  # daqui em diante vale só esta cópia
        if self._relogio() >= self._limite:
            return _recusa(f"O pedido passou de {MAX_SEGUNDOS_PEDIDO // 60} minutos: peça de novo o que falta.")
        if ferramenta == NOME_ABRIR and argumentos.get("nome") not in self._programas:
            return _recusa("Esse programa não estava no pedido que você autorizou.")
        if ferramenta == NOME_TAREFA and self._precisa_de_outro_sim(argumentos):
            self.separada = argumentos
            return _recusa("Isto não tem volta: precisa de uma autorização só dele.")
        try:
            porta_acao.executar_no_pedido(NOME_TAREFA, self._conferir, {})
        except Exception as erro:  # noqa: BLE001
            return _recusa(str(erro))
        anotada = self._anotar(ferramenta, argumentos)
        if not anotada.get("executada"):
            return _recusa(anotada.get("erro") or "Não consegui gravar a auditoria: nada foi feito.")
        try:
            resultado = porta_acao.executar_no_pedido(ferramenta, self._executores[ferramenta], argumentos)
        except KeyboardInterrupt:
            self._anotar(ferramenta, {"fim": "interrompida"})
            raise
        except Exception as erro:  # noqa: BLE001  (o mesmo que o portão faz: diz o tipo e não repete)
            self._anotar(ferramenta, {"fim": f"erro: {type(erro).__name__}"})
            return _recusa(f"A ferramenta falhou ({type(erro).__name__}). {porta_acao.AVISO_SEM_REPETICAO}", porta_acao.ESTADO_PARCIAL)
        self._anotar(ferramenta, {"fim": self._como_foi(resultado)})
        return {"executada": True, "resultado": resultado, "erro": None, "estado_execucao": porta_acao.ESTADO_CONCLUIDA}

    def _anotar(self, acao, detalhes):
        return self._portao.propor(NOME_ANOTAR, {"acao": acao, "detalhes": detalhes}, motivo="Parte do pedido já autorizado.")

    @staticmethod
    def _como_foi(resultado):
        """O fim da ação, para a auditoria: sem isso ela só diria que a ação começou."""
        if isinstance(resultado, dict) and "total" in resultado:
            return f"{resultado['feitos']} de {resultado['total']} passos"
        if isinstance(resultado, dict) and "feito" in resultado:
            return "programa em frente" if resultado["feito"] == "abrir" else f"não abriu ({resultado['feito']})"
        return "terminou"
