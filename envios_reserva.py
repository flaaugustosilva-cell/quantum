"""Plano B e verificação cruzada como ferramentas do portão (Etapa 02, pacote 02.1).

Até a v1.51.2 esses dois envios à OUTRA nuvem saíam fora do portão: o consentimento era
o `verificar ligado` e o aviso dado uma vez por sessão. No 02.1 cada envio vira uma
ferramenta `leitura_externa` do portão, com destino fixo, simulação (o que sai e para
onde) e o `s`/`n` do Flavio, como a subida do modo automático (P3). A finalidade
cognitiva continua a mesma: o plano B responde a pergunta quando a nuvem atual falha; a
verificação cruzada confere a resposta. O texto enviado é o MESMO de antes.

Etapas do ciclo: agir (envio) e verificar. Nível de autonomia: 2 (proposta com
confirmação a cada envio). A delegação por sessão ("verificar sem perguntar") fica para o
pacote 02.4, junto com as autorizações delegadas.

Sem a porta (ou com recusa, freio ou falha), nada é enviado: o plano B não responde e a
resposta fica "não verificada". Não existe caminho alternativo.
"""

import contextvars
import hashlib

from autorizacao import RISCO_LEITURA_EXTERNA, Ferramenta
from provedores import nome_do_provedor, verificador_de

SERVICOS = ("groq", "ollama_nuvem")
NOME_PLANO_B = {"groq": "plano_b_groq", "ollama_nuvem": "plano_b_ollama_nuvem"}
NOME_VERIFICACAO = {
    "groq": "verificacao_cruzada_groq",
    "ollama_nuvem": "verificacao_cruzada_ollama_nuvem",
}
MAX_PERGUNTA_NA_TELA = 300

# Qual envio está esperando a decisão do portão agora (só leitura, para a tela e os
# testes saberem que o s/n pedido é de um plano B ou de uma verificação cruzada).
_envio_em_proposta = contextvars.ContextVar("quantum_envio_reserva", default=None)


def envio_em_proposta():
    """Nome da ferramenta de plano B/verificação que está no portão agora, ou None."""
    return _envio_em_proposta.get()


def _texto_curto(texto, limite=MAX_PERGUNTA_NA_TELA):
    texto = " ".join(str(texto).split())
    return texto if len(texto) <= limite else texto[: limite - 1] + "…"


class EnviosReserva:
    """Guarda o envio pendente (só na memória) e cria as quatro ferramentas.

    `enviar(...)` deixa o texto exato pendente, pede ao portão (pela porta) e limpa a
    pendência no fim. O `executar` de cada ferramenta só manda o texto pendente se a
    ferramenta e o hash da pergunta forem os aprovados.
    """

    def __init__(self, engine):
        self._engine = engine
        self._pendente = None

    # --- uso pela cognição -----------------------------------------------------

    def enviar(self, porta, ferramenta, hash_pergunta, texto, pergunta, motivo):
        self._pendente = {
            "ferramenta": ferramenta, "hash": hash_pergunta,
            "texto": texto, "pergunta": pergunta,
        }
        marca = _envio_em_proposta.set(ferramenta)
        try:
            return porta.propor(ferramenta, {"hash_pergunta": hash_pergunta}, motivo=motivo)
        finally:
            _envio_em_proposta.reset(marca)
            self._pendente = None

    # --- ferramentas -------------------------------------------------------------

    def _pendente_de(self, ferramenta, hash_pergunta):
        pendente = self._pendente
        if (pendente is None or pendente["ferramenta"] != ferramenta
                or pendente["hash"] != hash_pergunta):
            raise ValueError("Não há envio pendente igual ao aprovado.")
        return pendente

    def _simular(self, ferramenta, servico, tipo):
        def simular(hash_pergunta):
            pendente = self._pendente_de(ferramenta, hash_pergunta)
            texto = pendente["texto"]
            resumo = hashlib.sha256(texto.encode("utf-8")).hexdigest()[:12]
            destino = nome_do_provedor(servico)
            if tipo == "plano_b":
                o_que = ("a sua pergunta, dentro do contexto do QUANTUM para esse serviço "
                         "(regras fixas e só o histórico que nasceu nele; sem o histórico "
                         "da nuvem que falhou)")
                # Revisão 02.1, M1: o contexto da reserva pode levar o que já nasceu nela.
                fecho = ("Pode levar o histórico e o nome que você já tinha dado a esse "
                         "mesmo serviço; nada da outra nuvem nem da memória geral.")
            else:
                o_que = ("a sua pergunta e a resposta recebida, dentro do pedido fixo de "
                         "verificação (sem histórico)")
                fecho = "Sem nome, fatos nem memória."
            return (
                f"Enviaria ao {destino}, por HTTPS, {o_que}. Pergunta: "
                f"«{_texto_curto(pendente['pergunta'])}» (SHA-256 {hash_pergunta[:12]}…). "
                f"Mensagem completa: {len(texto)} caracteres, SHA-256 {resumo}…. "
                f"{fecho}"
            )
        return simular

    def _executar_plano_b(self, ferramenta, servico):
        def executar(hash_pergunta):
            pendente = self._pendente_de(ferramenta, hash_pergunta)
            # O ErroProvedor vira resultado (o portão registra "ok": a ação rodou).
            from ai_engine import ErroProvedor
            try:
                resposta = self._engine.gerar_resposta_em(servico, pendente["texto"])
            except ErroProvedor as erro:
                return {"success": False, "answer": None, "erro": str(erro)}
            return {"success": True, "answer": resposta, "erro": None}
        return executar

    def _executar_verificacao(self, ferramenta, servico):
        def executar(hash_pergunta):
            pendente = self._pendente_de(ferramenta, hash_pergunta)
            from ai_engine import ErroProvedor
            if verificador_de(self._engine.provedor_atual) != servico:
                # O verificador mudou entre a proposta e a execução: não envia.
                return {"success": False, "answer": None, "nao_enviado": True,
                        "erro": "o verificador não é o serviço aprovado"}
            try:
                texto = self._engine.verificar_com_outra_nuvem(pendente["texto"])
            except ErroProvedor as erro:
                return {"success": False, "answer": None, "erro": str(erro)}
            return {"success": True, "answer": texto, "erro": None}
        return executar

    @staticmethod
    def _conferencia(servico):
        destino = nome_do_provedor(servico)

        def verificar(_args, resultado):
            if isinstance(resultado, dict) and resultado.get("success"):
                return True, f"resposta recebida do {destino}"
            return False, f"o {destino} não respondeu"
        return verificar

    def registro(self):
        registro = {}
        for servico in SERVICOS:
            destino = nome_do_provedor(servico)
            for nomes, tipo, executar in (
                (NOME_PLANO_B, "plano_b", self._executar_plano_b),
                (NOME_VERIFICACAO, "verificacao", self._executar_verificacao),
            ):
                nome = nomes[servico]
                registro[nome] = Ferramenta(
                    nome=nome,
                    risco=RISCO_LEITURA_EXTERNA,
                    executar=executar(nome, servico),
                    simular=self._simular(nome, servico, tipo),
                    destino=destino,
                    verificar=self._conferencia(servico),
                )
        return registro
