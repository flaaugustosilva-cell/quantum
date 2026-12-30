"""Memória contextual (rodada 014): o que o Flavio disse antes e vale para a pergunta atual.

**Governa o sistema** (privacidade): decide o que entra a mais no contexto do modelo LOCAL.

Etapa do ciclo: aprender. Nível de autonomia: proposta (é um lembrete ao modelo, não uma decisão).

O modelo local só via as 8 últimas mensagens. Aqui saem, do histórico mais antigo que isso,
frases que o próprio Flavio escreveu: preferências sobre o jeito de responder e afirmações dele
sobre o mesmo assunto da pergunta. Sem evidência, não sai nada.

Regras: só mensagens dele (nunca respostas, fontes externas nem registros internos); nada com
dado pessoal ou sensível, ordem, pergunta ou prazo que envelhece; nada é gravado. Módulo puro:
sem disco, sem rede e sem modelo. Quem chama é o `preparar_contexto`, só no ramo local.
"""

import re
import unicodedata

from busca_texto import termos
from compreensao import detectar_ordens
from memory import MAX_MENSAGENS_RECENTES, eh_mensagem_conversacional
from modo_automatico import (
    contem_autoapresentacao,
    contem_dados_sensiveis,
    contem_identificadores_ou_contatos,
    contem_seguranca_cibernetica,
)

MAX_PREFERENCIAS = 2
MAX_DO_ASSUNTO = 2
MAX_TAMANHO = 200
MAX_EXAMINADAS = 2000

# Todos os padrões olham o texto em minúsculas e sem acento.
_JEITO = r"(?:respostas?|explicac\w+|exemplos?|passo a passo|resumos?|formulas?|detalhes?)"
_PREFERENCIA = re.compile(
    r"(?:(?:eu )?prefiro|(?:eu )?(?:quero|gosto de) que (?:voce )?(?:responda|explique|use|mostre)"
    r"|(?:me )?(?:responda|explique|mostre|use) sempre|sempre (?:me )?(?:responda|explique|mostre|use)"
    r"|(?:eu )?gosto (?:muito )?de)\b"
)
_SOBRE_O_JEITO = re.compile(r"\b(?:" + _JEITO + r"|responda|explique|responder|explicar)\b")
# Desfaz as preferências anteriores a ela.
_REVOGACAO = re.compile(
    r"\b(?:esqueca|nao (?:quero|prefiro|precisa|gosto)|pode parar|nao (?:me )?(?:responda|explique|use|mostre))\b"
)
_SOBRE_MIM = re.compile(
    r"\b(?:eu|estou|estudo|estudando|sou|tenho|minha|meu|prefiro|gosto|preciso|vou|curso)\b"
)
_PERGUNTA = re.compile(r"\?\s*$|^(?:o que|que|como|por que|porque|qual|quais|quando|onde|quem|quanto)\b")
_ENVELHECE = re.compile(r"\b(?:hoje|amanha|ontem|agora|neste momento|semana que vem|essa semana|esta semana)\b")
# Palavras de pedido: não dizem o assunto.
_DE_PEDIDO = frozenset(termos(
    "explique explica me diga fale mostre ajuda ajude sobre qual como porque funciona motivo "
    "eu estou estudo estudando sou tenho minha meu prefiro gosto preciso vou quero voce "
    "pode poderia favor entender saber aprender prova aula"
))


def _simples(texto):
    base = unicodedata.normalize("NFD", texto.casefold())
    return " ".join("".join(c for c in base if unicodedata.category(c) != "Mn").split())


def _assunto(texto):
    return {t for t in termos(texto) if t not in _DE_PEDIDO}


def _pode_lembrar(texto, simples):
    if len(texto) > MAX_TAMANHO or _PERGUNTA.search(simples) or _ENVELHECE.search(simples):
        return False
    if contem_autoapresentacao(texto) or contem_identificadores_ou_contatos(texto):
        return False
    if contem_dados_sensiveis(texto) or contem_seguranca_cibernetica(texto):  # senha, chave, token, rede
        return False
    return not detectar_ordens([{"texto": texto}])


def _frases_do_usuario(mensagens):
    """(recentes, antigas): textos do Flavio em uma linha, na ordem em que foram ditos."""
    conversa = [m for m in mensagens if eh_mensagem_conversacional(m)]
    corte = max(len(conversa) - MAX_MENSAGENS_RECENTES, 0)

    def dele(parte):
        return [" ".join(m["content"].split()) for m in parte if m["role"] == "user"]

    return dele(conversa[corte:]), dele(conversa[:corte])[-MAX_EXAMINADAS:]


def selecionar(pergunta, mensagens):
    """Frases antigas do Flavio que valem para `pergunta`, da mais antiga à mais nova; [] sem evidência."""
    try:
        recentes, antigas = _frases_do_usuario(mensagens)
        assunto = _assunto(pergunta)
        # Preferência dita (ou desfeita) nas recentes já está à vista: nenhuma antiga compete com ela.
        ver_preferencias = not any(
            _SOBRE_O_JEITO.search(s) and (_PREFERENCIA.match(s) or _REVOGACAO.search(s))
            for s in map(_simples, recentes)
        )
        vistas = {_simples(t) for t in recentes + [pergunta]}
        preferencias, do_assunto = [], []
        for posicao in range(len(antigas) - 1, -1, -1):  # da mais nova à mais antiga
            texto = antigas[posicao]
            simples = _simples(texto)
            if _SOBRE_O_JEITO.search(simples) and _REVOGACAO.search(simples):
                ver_preferencias = False
                continue
            if simples in vistas or _REVOGACAO.search(simples) or not _pode_lembrar(texto, simples):
                continue
            vistas.add(simples)
            if _PREFERENCIA.match(simples) and _SOBRE_O_JEITO.search(simples):
                if ver_preferencias and len(preferencias) < MAX_PREFERENCIAS:
                    preferencias.append((posicao, texto))
                continue
            if len(do_assunto) < MAX_DO_ASSUNTO and _SOBRE_MIM.search(simples):
                comum = assunto & _assunto(texto)
                if comum and 2 * len(comum) >= len(assunto):
                    do_assunto.append((posicao, texto))
        return [texto for _, texto in sorted(preferencias + do_assunto)]
    except Exception:
        return []  # falha aqui nunca pode parar a conversa: segue sem lembrança
