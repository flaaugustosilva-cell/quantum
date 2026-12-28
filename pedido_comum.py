"""Pedidos do dia a dia, falados ou digitados, sem o Flavio precisar saber o comando.

"Que horas são?", "abra o Chrome", "abra o Bloco de Notas e escreva lista de compras". Regras fixas, sem modelo e sem rede: ou a frase inteira
combina com uma delas, ou segue o caminho de sempre. Traduzir não autoriza: o que mexe na tela passa pelo mesmo pedido no guardião.
"""

import re

from comandos import sem_acentos

_DIAS = ("segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo")
_MESES = ("janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro")

_CORTESIA = re.compile(r"^(?:(?:por favor|quantum)\b[\s,]*)*(?:(?:voce\s+)?(?:pode|poderia|consegue)\s+(?=\w+r\b))?|[\s,]*\bpor favor$")
_HORAS = re.compile(r"(?:me\s+(?:diga|fale)\s+)?(?:que\s+horas?\s+(?:sao|e)(?:\s+agora)?|as\s+horas|a\s+hora(?:\s+certa)?|qual\s+(?:e\s+)?a\s+hora(?:\s+agora)?)")
_DATA = re.compile(r"(?:me\s+(?:diga|fale)\s+)?(?:que\s+dia\s+(?:e|da\s+semana\s+e)(?:\s+hoje)?|hoje\s+e\s+que\s+dia|qual\s+(?:e\s+)?a\s+data(?:\s+de\s+hoje)?|a\s+data\s+de\s+hoje|que\s+data\s+e\s+hoje)")
_ABRIR = re.compile(r"(?:abr[aei]r?)\s+(?:(?:o|a|os|as)\s+)?(?:(?:programa|aplicativo|app)\s+)?(?P<nome>\S.*)")
_MEXER = re.compile(r"(?:(?:cliqu|apert)[ae]r?|clicar)\s+(?:em|no|na|nos|nas|o|a)\s+\S.*|"
                    r"(?:digit|escrev)[aeio]r?\s+\S.*\s(?:no\s+campo|na\s+janela|no\s+bloco\s+de\s+notas|no\s+word|no\s+excel)\b.*")
_EM_SEGUIDA = re.compile(r"(?:\s+e|\s*,)\s+(?:depois\s+|entao\s+|ai\s+)?(?:abr|cli[cq]|digit|escrev|apert|selecion|procur|pesquis|busc|entr|va\b|troqu|troc|mud|coloqu|coloc|cri|marqu|marc|envi|mand|salv|toqu)")
# Coisas do próprio QUANTUM ou que não são um programa.
_NAO_E_PROGRAMA = re.compile(r"\b(?:biblioteca|arquivos?|documento|pdf|pagina|site|link|nota|notas|menu|janelas?|aba|abas|pasta|quantum|universidade|estudar|guardiao|"
                             r"conversa|chamado|chamada|mente|mao|jogo|olhos?|porta|aspas|parenteses|excecao)\b|https?:|www\.|[/\\]")
_BLOCO = re.compile(r"\bbloco de notas\b")
MAX_PALAVRAS_DO_NOME = 4


def acao_de_tela(texto):
    """Mesma classificação da conversa. Data e hora não precisam do relógio aqui."""
    pedido = entender(texto, None)
    return pedido is not None and pedido[0] != "dizer"


def entender(texto, agora):
    """("dizer", resposta), ("comando", linha) ou None. `agora`: um datetime."""
    limpo = " ".join(str(texto or "").split()).strip(" .!?")
    simples = sem_acentos(limpo)
    if len(simples) != len(limpo):  # sem a mesma posição de cada letra, não dá para devolver o trecho como ele disse
        return None
    inicio = _CORTESIA.match(simples).end()
    fim = next((m.start() for m in _CORTESIA.finditer(simples) if m.start() and m.end() == len(simples)), len(simples))
    limpo, simples = limpo[inicio:fim].strip(" ,"), simples[inicio:fim].strip(" ,")
    if agora is None and (_HORAS.fullmatch(simples) or _DATA.fullmatch(simples)):
        return None
    if _HORAS.fullmatch(simples):
        minutos = f" e {agora.minute} minuto{'s' if agora.minute != 1 else ''}" if agora.minute else ""
        if agora.hour in (0, 12):
            return "dizer", f"É {'meia-noite' if not agora.hour else 'meio-dia'}{minutos}."
        return "dizer", f"{'É' if agora.hour == 1 else 'São'} {agora.hour} hora{'s' if agora.hour != 1 else ''}{minutos}."
    if _DATA.fullmatch(simples):
        return "dizer", f"Hoje é {_DIAS[agora.weekday()]}, {agora.day} de {_MESES[agora.month - 1]} de {agora.year}."
    if _MEXER.fullmatch(simples):
        return "comando", f"agir tarefa {limpo}"
    abrir = _ABRIR.fullmatch(simples)
    if abrir is None:
        return None
    seguida = _EM_SEGUIDA.search(simples)
    nome = simples[abrir.start("nome"):seguida.start() if seguida else None].strip(" ,")
    if _NAO_E_PROGRAMA.search(_BLOCO.sub("", nome)) or len(nome.split()) > MAX_PALAVRAS_DO_NOME:
        return None
    if seguida:
        return "orientar", limpo
    return "comando", f"agir programa {limpo[abrir.start('nome'):]}"
