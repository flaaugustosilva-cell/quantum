"""Modo de ensino da conversa e a frase que diz qual modelo responde (27/12/2026).

Módulo puro: só texto e reconhecimento de frases; sem disco, sem rede e sem modelo.

- O bloco abaixo entra no contexto só com o modo ligado. O `SYSTEM_PROMPT`, que foi medido, não muda.
- O nome do modelo vem do sistema (`AIEngine.status`), nunca do que o modelo diz de si mesmo.
Desenho e como testar: docs/modo_de_ensino.md.
"""

import re

from comandos import sem_acentos

# Texto fixo, sem dado do usuário: pode ir a qualquer provedor escolhido para a conversa.
BLOCO_ENSINO = (
    "MODO DE ENSINO LIGADO. Você é um professor paciente e o usuário é seu aluno. "
    "Estas orientações valem mais que as outras sobre como responder:\n"
    "A. Se ainda não souber o que o aluno já conhece do assunto, comece perguntando isso, sem dar a aula.\n"
    "B. Faça só UMA pergunta ou atividade por resposta, no fim, e espere. Nunca mande lista de exercícios.\n"
    "C. Ensine uma ideia por vez, nesta ordem: exemplo do dia a dia, depois o conceito, depois a fórmula.\n"
    "D. Só use fórmula ou termo técnico depois de explicar em palavras simples o que cada parte significa.\n"
    "E. Quando o aluno responder, diga se está certo e por quê. Se errou, descubra onde a dúvida começou e "
    "explique de outro jeito, com um exemplo novo.\n"
    "F. Escreva pouco: no máximo dois parágrafos curtos antes da pergunta.\n\n"
)

MSG_LIGADO = (
    "🎓 Modo de ensino ligado, só até você fechar: vou uma ideia por vez, com uma pergunta de cada vez. "
    'Para parar, escreva "fim da aula".'
)
MSG_DESLIGADO = "🎓 Modo de ensino desligado: voltei às respostas normais."

_COMANDO = re.compile(r"ensinar\s+(des)?ligad[oa]")
_FIM = re.compile(
    r"fim\s+d[ae]\s+aula|(?:pode\s+)?(?:(?:pare|para|parar)\s+de\s+ensinar|(?:pare|parar)\s+(?:com\s+)?a\s+aula|"
    r"(?:encerrar?|encerre|terminar?|termine|acabar?|acabe)\s+a\s+aula)|acabou\s+a\s+aula|chega\s+de\s+aula"
)
# Só pedidos claros, no começo da frase. "Ensina" sem "me" ou "como se ensina" são conversa.
_PEDIDO = re.compile(
    r"(?:quantum\W+)?(?:(?:voce\s+)?(?:pode|consegue)\s+me\s+ensinar|me\s+ensin[ae]|"
    r"(?:eu\s+)?quero\s+(?:aprender|estudar|uma\s+aula)|vamos\s+(?:aprender|estudar)|"
    r"me\s+(?:de|da)\s+uma\s+aula)\b.*",
    re.DOTALL,
)
# Quem pede uma fonte quer a ferramenta, não a aula: segue o caminho de sempre.
_FONTE = re.compile(r"\b(?:pesquis|procur|busc|wikipedia|artigos?\b)|https?://")


def _limpar(entrada):
    return sem_acentos(entrada).strip(" \t\r\n.!?") if isinstance(entrada, str) else ""


def interpretar_comando(entrada, ligado=False):
    """True para ligar, False para desligar, None se a frase não for nenhum dos dois.

    `ligado`: "fim da aula" e parecidas só valem com a aula em andamento.
    """
    texto = _limpar(entrada)
    comando = _COMANDO.fullmatch(texto)
    if comando:
        return not comando.group(1)
    return False if ligado and _FIM.fullmatch(texto) else None


def eh_pedido_de_aula(entrada):
    texto = _limpar(entrada)
    return _PEDIDO.fullmatch(texto) is not None and not _FONTE.search(texto)


def texto_modelo(status, local, automatico=False, outro_local=None):
    """Quem responde agora, em português simples, com os dados do sistema."""
    onde = "neste computador, sem internet" if local else "na internet"
    texto = f"Quem responde aqui é o modelo {status['modelo']}, pelo {status['provedor']}, {onde}."
    if not status["ativo"]:
        texto += f" Agora ele não está disponível: {status['motivo']}"
    if automatico:
        texto += " No modo automático isso pode mudar a cada pergunta, e à internet só vai com o seu sim; o nome aparece junto da resposta."
    elif outro_local and outro_local != status["modelo"]:
        texto += f" Conforme a pergunta, pode responder o {outro_local}; o nome aparece junto da resposta."
    return texto + " Essa informação vem do sistema, não do modelo."
