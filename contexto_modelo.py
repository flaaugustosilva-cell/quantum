"""Contexto enviado ao modelo. **Governa o sistema** (privacidade).

`preparar_contexto` decide o que cada provedor vê: o local vê a conversa inteira; cada nuvem
vê só o que nasceu nela mesma, e o nome só se foi dito a ela; provedor desconhecido não vê
nada. Afrouxar um filtro daqui é ampliar o que sai do computador.
"""

import json

import memoria_contextual
from ai_engine import PROVEDOR_LOCAL, eh_provedor_nuvem
from memory import (
    eh_conhecimento_verificado,
    estado_verificacao as estado_verificacao_registro,
    selecionar_historico,
)
from modo_automatico import SYSTEM_PROMPT
from papeis_conversa import LIMITE_CARACTERES

FACTS_PRIVACY_ORIGIN_KEY = "_origem_privacidade"

# Tarefa 12: conversa longa no modo local. Acima da janela do modelo (4096 tokens, cerca de 3 letras cada, menos a
# resposta), o Ollama corta o começo sem avisar. Daqui para cima as mensagens ANTIGAS encurtam até LIMITE_CARACTERES,
# e a conversa mantém os papéis; a pergunta atual nunca encurta. Abaixo, tudo cabe e nada muda (tarefa 16).
INICIO_DO_CORTE = 10000
MINIMO_POR_MENSAGEM = 240
_CORTE = " […{n} caracteres omitidos…] "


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


class ContextoEncurtado(str):
    """Contexto com algo a avisar: `mensagens` antigas cortadas ou `lembradas` frases antigas incluídas.

    Só o texto enviado muda, nunca a memória guardada."""

    mensagens = 0
    lembradas = 0  # memória contextual (rodada 014), só no modo local
    pergunta_longa = False  # mesmo depois do corte passa do que o modelo local costuma ler


def _encurtar(texto, limite):
    """Começo e fim do texto, com a marca do corte no meio. Texto que cabe volta igual."""
    if len(texto) <= limite:
        return texto
    util = max(limite - len(_CORTE.format(n=len(texto))), 2)
    fim = util // 3
    return texto[:util - fim] + _CORTE.format(n=len(texto) - util) + texto[-fim:]


def _encurtar_antigas(partes, sobra):
    """[(papel, texto)] cortadas para somar no máximo `sobra` caracteres já formatados; e quantas mudaram.

    O limite é o mesmo para todas: as curtas ficam inteiras e só as longas cedem espaço."""
    def cortar(limite):
        return [(papel, _encurtar(texto, limite)) for papel, texto in partes]

    menor, maior = MINIMO_POR_MENSAGEM, max(len(texto) for _, texto in partes)
    while menor < maior:  # o maior limite que ainda cabe
        meio = (menor + maior + 1) // 2
        if sum(len(_formatar_mensagem_contexto(*parte)) for parte in cortar(meio)) <= sobra:
            menor = meio
        else:
            maior = meio - 1
    novas = cortar(menor)
    return novas, sum(nova != antiga for nova, antiga in zip(novas, partes))


def preparar_contexto(texto_usuario, fatos, memoria, provedor=None):
    """O texto que o provedor recebe. No modo local, uma conversa longa volta como `ContextoEncurtado` (tarefa 12)."""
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

    final = "\nAGORA RESPONDA A MENSAGEM ATUAL DO USUÁRIO:\n"
    final += _formatar_mensagem_contexto("Usuário", texto_usuario)
    final += "QUANTUM: "

    partes = [(_papel_no_contexto(msg), msg["content"]) for msg in mensagens_recentes]
    antigas = "".join(_formatar_mensagem_contexto(*parte) for parte in partes)
    # Memória contextual: frases antigas do próprio usuário, só no modo local. Entram como registro da
    # conversa (dado), nunca como regra: ver `papeis_conversa`.
    lembradas = []
    if provedor == PROVEDOR_LOCAL:
        lembradas = memoria_contextual.selecionar(texto_usuario, historico)
    if lembradas:
        aviso = "\n".join(
            ["Frases que o usuário disse antes (não é fato conferido; use só se ajudar; se houver conflito, "
             "vale a mais recente):"] + [json.dumps(frase, ensure_ascii=False) for frase in lembradas]
        )
        bloco = _formatar_mensagem_contexto("Sistema", aviso)
        # Se a lembrança faz a conversa passar do limite dos papéis (ou do corte), fica de fora.
        if len(contexto) + len(antigas) + len(bloco) + len(final) > LIMITE_CARACTERES:
            lembradas = []
        else:
            partes.insert(0, ("Sistema", aviso))
            antigas = "".join(_formatar_mensagem_contexto(*parte) for parte in partes)
    antigas = antigas or "- Nenhuma mensagem anterior.\n"
    if provedor == PROVEDOR_LOCAL and len(contexto) + len(antigas) + len(final) > INICIO_DO_CORTE:
        quantas = 0
        if partes:
            partes, quantas = _encurtar_antigas(partes, LIMITE_CARACTERES - len(contexto) - len(final))
            antigas = "".join(_formatar_mensagem_contexto(*parte) for parte in partes)
        encurtado = ContextoEncurtado(contexto + antigas + final)
        encurtado.mensagens = quantas
        encurtado.pergunta_longa = len(encurtado) > INICIO_DO_CORTE
        return encurtado

    if lembradas:
        com_memoria = ContextoEncurtado(contexto + antigas + final)
        com_memoria.lembradas = len(lembradas)
        return com_memoria
    return contexto + antigas + final
