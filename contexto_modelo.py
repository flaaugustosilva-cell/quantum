"""Contexto enviado ao modelo. **Governa o sistema** (privacidade).

`preparar_contexto` decide o que cada provedor vê: o local vê a conversa inteira; cada nuvem
vê só o que nasceu nela mesma, e o nome só se foi dito a ela; provedor desconhecido não vê
nada. Afrouxar um filtro daqui é ampliar o que sai do computador.
"""

import json

from ai_engine import PROVEDOR_LOCAL, eh_provedor_nuvem
from memory import (
    eh_conhecimento_verificado,
    estado_verificacao as estado_verificacao_registro,
    selecionar_historico,
)
from modo_automatico import SYSTEM_PROMPT

FACTS_PRIVACY_ORIGIN_KEY = "_origem_privacidade"


def _papel_no_contexto(msg):
    """Identifica quem falou e, para o QUANTUM, quanto confiar na resposta."""
    if msg["role"] == "user":
        return "Usuário"
    if msg["role"] != "quantum":
        return "Sistema"

    produtor = msg.get("producer", msg.get("source"))
    if produtor == "calculadora":
        return "QUANTUM (calculadora)"
    if produtor == "memoria":
        return "QUANTUM (memória)"
    if eh_conhecimento_verificado(msg):
        return "QUANTUM (verificada)"
    if estado_verificacao_registro(msg) == "problemas":
        return "QUANTUM (contestada pelo verificador; não confiável)"
    # Inclui registros antigos sem metadados de verificação.
    return "QUANTUM (não verificada)"


def _formatar_mensagem_contexto(papel, conteudo):
    linhas = conteudo.splitlines() or [""]
    mensagem = f"- {papel}: {linhas[0]}\n"
    return mensagem + "".join(f"  │ {linha}\n" for linha in linhas[1:])


def preparar_contexto(texto_usuario, fatos, memoria, provedor=None):
    nome_usuario = fatos.get("usuario", {}).get("nome")
    nome_quantum = fatos.get("quantum", {}).get("nome", "QUANTUM")
    origens_fatos = fatos.get(FACTS_PRIVACY_ORIGIN_KEY, {})
    if not isinstance(origens_fatos, dict):
        origens_fatos = {}

    # Privacidade: o que cada provedor pode ver.
    if provedor == PROVEDOR_LOCAL:
        # Nada sai do computador: pode usar tudo.
        historico = memoria.mensagens
        fato_usuario_permitido = bool(nome_usuario)
    elif eh_provedor_nuvem(provedor):
        # Cada serviço de nuvem só vê o que nasceu nele mesmo. O filtro
        # vem ANTES da janela de mensagens recentes.
        historico = [
            mensagem for mensagem in memoria.mensagens
            if isinstance(mensagem, dict)
            and mensagem.get("provider") == provedor
        ]
        fato_usuario_permitido = (
            bool(nome_usuario)
            and origens_fatos.get("usuario.nome") == provedor
        )
    else:
        # Provedor não informado ou desconhecido: seguro por padrão,
        # sem histórico e sem nome.
        historico = []
        fato_usuario_permitido = False

    contexto = SYSTEM_PROMPT + "\n\n"
    contexto += "MEMÓRIA ESTRUTURADA:\n"
    if fato_usuario_permitido:
        # O nome é dado fornecido pelo usuário, delimitado como string JSON.
        nome_usuario = json.dumps(nome_usuario, ensure_ascii=False)
    else:
        nome_usuario = "desconhecido"
    contexto += f"- Nome do usuário: {nome_usuario}\n"
    contexto += f"- Nome do assistente: {nome_quantum}\n\n"

    contexto += "HISTÓRICO RECENTE:\n"
    mensagens_recentes = selecionar_historico(historico)

    if mensagens_recentes:
        for msg in mensagens_recentes:
            contexto += _formatar_mensagem_contexto(
                _papel_no_contexto(msg),
                msg["content"],
            )
    else:
        contexto += "- Nenhuma mensagem anterior.\n"

    contexto += "\nAGORA RESPONDA A MENSAGEM ATUAL DO USUÁRIO:\n"
    contexto += _formatar_mensagem_contexto("Usuário", texto_usuario)
    contexto += "QUANTUM: "

    return contexto
