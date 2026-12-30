"""Pedidos do dia a dia, falados ou digitados, sem o Flavio precisar saber o comando.

Olhar ou mexer na tela por frase comum só monta o comando: quem o manda é o Flavio (PROJETO.md, "só por comando digitado").

"Que horas são?", "abra o Chrome", "abra o Bloco de Notas e escreva lista de compras", "como está o meu computador?".
Regras fixas, sem modelo e sem rede: ou a frase inteira combina com uma delas, ou segue o caminho de sempre. Traduzir não
autoriza: o que mexe na tela passa pelo mesmo pedido no guardião, e o que sai do computador continua pedindo o sim.
"""

import re

from comandos import sem_acentos

_DIAS = ("segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo")
_MESES = ("janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro")

# Cortesia e muletas no começo ("por favor", "você pode", "quero que você", "me ") e no fim ("por favor", "pra mim").
_ANTES = re.compile(
    r"^(?:(?:por favor|quantum|ei|oi|ola|agora|entao|ai|e)\b[\s,!.]*"
    r"|(?:voce\s+)?(?:pode|poderia|consegue)\s+(?=(?:me\s+)?\w+r\b)"
    r"|(?:eu\s+)?(?:quero|queria|gostaria|preciso)\s+que\s+voce\s+(?=\w)"
    r"|(?:eu\s+)?(?:quero|queria|gostaria|preciso)\s+(?:de\s+)?(?=(?:me\s+)?\w+r\b)"
    r"|me\s+(?=\w))*")
_PEDIU = re.compile(r"\b(?:pode|poderia|consegue|quero|queria|gostaria|preciso)\b")
_DEPOIS = re.compile(r"(?:[\s,]+(?:por favor|pra mim|para mim|agora|ai))+$")

_HORAS = re.compile(r"(?:(?:diga|fale|diz|fala|dizer|falar)\s+)?(?:que\s+horas?\s+(?:sao|e)(?:\s+agora)?|as\s+horas|a\s+hora(?:\s+certa)?|qual\s+(?:e\s+)?a\s+hora(?:\s+agora)?)")
_DATA = re.compile(r"(?:(?:diga|fale|diz|fala|dizer|falar)\s+)?(?:que\s+dia\s+(?:e|da\s+semana\s+e)(?:\s+hoje)?|hoje\s+e\s+que\s+dia|qual\s+(?:e\s+)?a\s+data(?:\s+de\s+hoje)?|a\s+data\s+de\s+hoje|que\s+data\s+e\s+hoje)")

# Só leem o que o próprio QUANTUM sabe ou mostra: nada muda e nada sai do computador (`tela` e `agir programas` passam pelo portão).
_COMANDOS = tuple((comando, re.compile(padrao)) for comando, padrao in (
    ("ajuda", r"(?:ajuda|ajude|socorro|(?:eu )?preciso de ajuda|o que (?:voce )?(?:sabe|consegue|pode) fazer|o que (?:voce )?faz"
              r"|o que (?:eu )?posso (?:te )?pedir|o que (?:da|tem) (?:pra|para) fazer(?: aqui)?|quais (?:sao )?(?:os )?comandos"
              r"|(?:(?:mostre|mostra)\s+)?(?:a )?lista de comandos|como (?:eu )?(?:te )?uso(?: voce)?)"),
    ("sistema", r"(?:como\s+(?:esta|ta|anda)\s+(?:o\s+|a\s+)?(?:meu\s+|minha\s+)?(?:pc|computador|notebook|maquina)"
                r"|(?:o\s+)?(?:meu\s+)?(?:pc|computador|notebook)\s+(?:esta|ta|anda)\s+(?:muito\s+)?(?:lento|travando|travado|pesado|devagar))"),
    ("status", r"(?:(?:mostre|mostra|mostrar|ver|veja|exiba|exibir)\s+(?:o\s+)?)?(?:seu\s+)?status"),
    ("versao", r"(?:qual\s+(?:e\s+)?(?:a\s+)?(?:sua|tua)\s+versao|que\s+versao\s+(?:e\s+(?:essa|voce)|voce\s+(?:e|esta)))"),
    ("fatos", r"o\s+que\s+(?:voce\s+)?(?:sabe|lembra)\s+(?:sobre|de)\s+mim"),
    ("fontes", r"(?:quais\s+(?:foram\s+)?(?:as\s+)?pesquisas\s+(?:eu\s+)?(?:fiz|fizemos)"
               r"|(?:mostre|mostra|mostrar|ver)\s+(?:as\s+)?(?:minhas\s+)?fontes)"),
    ("audio", r"(?:o\s+)?(?:meu\s+)?(?:som|audio)\s+(?:esta|ta)\s+funcionando"),
    ("agir programas", r"(?:que|quais)\s+(?:sao\s+)?(?:os\s+)?programas\s+(?:voce\s+)?(?:(?:consegue|pode|sabe|posso|consigo)(?:\s+abrir)?|abre|abro)"
                       r"|(?:mostre|mostra|mostrar|liste|lista|listar|ver)\s+(?:os\s+)?(?:meus\s+)?programas"),
    ("tela", r"(?:o\s+que\s+(?:tem|esta|ta|aparece)\s+(?:na|em)\s+(?:minha\s+)?tela|(?:olhe|olha|olhar|veja|ve|ver)\s+(?:a\s+)?(?:minha\s+)?tela)"),
))

# O que ele não faz: dito na hora, para o modelo não responder como se tivesse feito.
_NAO_FACO = tuple((re.compile(padrao), aviso) for padrao, aviso in (
    (r"(?:aumente|aumenta|aumentar|abaixe|abaixa|abaixar|diminua|diminui|diminuir|mude|muda|mudar|ajuste|ajusta|ajustar)"
     r"\s+(?:o\s+)?(?:volume|brilho)(?:\s+(?:do\s+(?:computador|pc|notebook|som|windows)|da\s+(?:tela|caixa(?:\s+de\s+som)?)"
     r"|(?:para|pra|em|ate)\s+\d{1,3}\s*%?|um\s+pouco|mais|menos|no\s+(?:maximo|minimo)|ao\s+(?:maximo|minimo)))*",
     "Ainda não mexo no volume nem no brilho. Use as teclas do teclado ou o canto da barra de tarefas."),
    (r"(?:desliga|desligue|desligar|reinicia|reinicie|reiniciar|suspende|suspenda|suspender)\s+(?:o\s+)?(?:meu\s+)?"
     r"(?:pc|computador|notebook|windows)", "Eu não desligo nem reinicio o PC. Use o menu Iniciar."),
    (r"(?:toque|toca|tocar|coloque|coloca|colocar|bote|bota|botar)\s+(?:uma?\s+)?(?:musica|video)"
     r"(?:\s+(?:de|do|da|dos|das|para|pra|no|na|sobre)\b.*)?",
     "Ainda não toco música nem vídeo. Posso abrir o programa: diga “abra o Spotify”, por exemplo."),
    (r"(?:mande|manda|mandar|envie|envia|enviar)\s+(?:uma?\s+)?(?:mensagem|whatsapp|zap|e-?mail)\s+(?:para|pra|pro|ao|a)\s+\S.*",
     "Ainda não envio mensagens nem e-mails. Posso escrever o texto para você: peça “escreva um e-mail para…”."),
    (r"(?:faca|faz|fazer)\s+(?:um\s+)?pix(?:\s+(?:para|pra|pro|ao|a|de|no\s+valor)\b.*)?", "Não faço pix, pagamentos nem compras. Isso fica só com você."),
    (r"(?:ligue|liga|ligar)\s+(?:para|pra|pro)\s+\S.*", "Ainda não faço ligações."),
    (r"(?:crie|cria|criar|anote|anota|anotar)\s+(?:uma\s+)?nota(?:\s+chamada)?\b"
     r"(?!\s+(?:de\s+(?:repudio|rodape|agradecimento|esclarecimento|falecimento|pesar|imprensa|credito|debito|corretagem)|fiscal|promissoria)).*",
     "Para criar uma nota, digite: criar nota <nome> (só letras, números e _)."),
    (r"(?:use|usa|usar|mude|muda|mudar|troque|troca|trocar|ligue|liga|ligar)\s+(?:para\s+)?(?:a|o)\s+(?:nuvem|groq|modo\s+(?:nuvem|local|automatico))",
     "Mudar para onde o seu texto vai é só pelo comando digitado: usar nuvem, usar groq, usar local ou usar automatico."),
))

# Mexer na tela. Clique: com "em", "no"... ou "o botão". Teclas pelo nome. Digitar: texto curto e o campo no fim.
_CLICAR = re.compile(
    r"(?:clique|clica|clicar|aperte|aperta|apertar|pressione|pressiona|pressionar)\s+"
    r"(?:em|no|na|nos|nas|o\s+botao|a\s+aba|o\s+link|o\s+item|o\s+menu|a\s+opcao)\s+\S.*"
    r"|(?:selecione|seleciona|selecionar)\s+(?:o\s+botao|a\s+aba|o\s+link|o\s+item|o\s+menu|a\s+opcao|(?:no|na)\s+menu)\s+\S.*"
    r"|(?:aperte|aperta|pressione|pressiona|tecle)\s+(?:a\s+tecla\s+)?(?:enter|esc|tab|backspace|delete|espaco|f\d{1,2})")
_DIGITAR = re.compile(
    r"(?:digite|digita|digitar|escreva|escreve|escrever)\s+(?P<texto>\S.*?)\s+(?:no|na|em)\s+"
    r"(?:campo(?!\s+(?:eletric|magnetic|gravitacion|eletromagnetic|vetorial|escalar|semantic|harmonic|visual|cultural|teoric|quantic"
    r"|de\s+(?:higgs|forca|futebol|batalha|estudo|atuacao|pesquisa)))(?:\s+(?:de\s+|da\s+|do\s+)?\S+){0,3}|janela|bloco\s+de\s+notas|word|excel|calculadora|chrome|edge|navegador"
    r"|barra\s+de\s+(?:pesquisa|busca|endereco))")
_PEDIDO_DE_TEXTO = re.compile(r"(?:como|um|uma|uns|umas|sobre|o\s+que|a\s+respeito|por\s+que|porque)\b")
_FECHAR = re.compile(
    r"(?:feche|fecha|fechar)\s+(?:o|a)\s+(?:bloco\s+de\s+notas|chrome|google\s+chrome|edge|firefox|word|excel|powerpoint"
    r"|calculadora|paint|janela(?:\s+d[oa]\s+\S+)?|aba)")

# Abrir programa. "abri" (passado) não é pedido; "um/uma/meu/esse..." também não.
_ABRIR = re.compile(r"(?:abra|abre|abrir)\s+(?P<artigo>(?:o|a|os|as)\s+)?(?P<explicito>(?:programa|aplicativo|app)\s+(?:(?:de|do|da)\s+)?)?(?P<nome>\S.*)")
_EM_SEGUIDA = re.compile(r"(?:\s+e|\s*,)\s+(?:depois\s+|entao\s+|ai\s+)?(?:abr|cli[cq]|digit|escrev|apert|selecion|procur|pesquis|busc|entr|va\b|troqu|troc|mud|coloqu|coloc|cri|marqu|marc|envi|mand|salv|toqu|som[ae]|calcul|fac[ae]|faz|vej|ver\b|mostr|fech|baix|anot|copi|col[ae]\b|digite)")
_NAO_COMECA_NOME = re.compile(r"(?:um|uma|uns|umas|meu|minha|meus|minhas|seu|sua|seus|suas|esse|essa|este|esta|isso|aquele|aquela|novo|nova|outro|outra)\b")
# Coisas do próprio QUANTUM ou que não são um programa.
_NAO_E_PROGRAMA = re.compile(
    r"\b(?:biblioteca|arquivos?|documento|pdf|pagina|site|link|nota|notas|menu|janelas?|aba|abas|pasta|quantum|universidade|estudar|guardiao|"
    r"conversa|chamado|chamada|mente|maos?|jogo|olhos?|porta|aspas|parenteses|excecao|boca|bracos?|coracao|caminho|espaco|conta|"
    r"discussao|debate|assunto|tema|topico|capitulo|resultado|secao|pergunta|aula|unidade|modulo|questao|exercicio|empresa|negocio|"
    r"processo|vaga|inscricao|votacao|enquete|lista|tabela|grafico|figura|imagem|livro|texto|e-?mail|mensagem|colchetes|chaves)\b")
_PLURAIS = frozenset({"configuracoes", "ajustes", "fotos", "mapas", "contatos"})  # "abra as inscrições" não é programa
_ENDERECO = re.compile(r"https?:|www\.|[/\\]")
_LIGACAO = re.compile(r"\b(?:na|no|nas|nos|em|para|pra|com|sobre|a|e)\b")
_COM_ARQUIVOS = ("explorador de arquivos", "gerenciador de arquivos")  # têm "arquivos" no nome e são programas
_BLOCO = re.compile(r"\bbloco de notas\b")
MAX_PALAVRAS_DO_NOME = 4
MAX_PALAVRAS_PARA_DIGITAR = 12


# A12.2: "Clique no gráfico para interpretar os dados" é a instrução de um exercício, não um pedido. Só quando
# a frase não se dirige ao QUANTUM (sem "pode", "quantum", "quero"...), o alvo é material de estudo e a finalidade
# é estudar. Na dúvida fica como pedido de tela, que ainda passa pelo segundo Enter e pelo portão.
_DIDATICA = re.compile(
    r"(?!.*\b(?:voce|quantum|quero|abra|abre|digite|escreva|feche|depois|exclua|apague|envie|tecle|salve|pague|compre|instale|baixe|delete)\b)"  # há uma ordem no meio: não é só aula
    r"(?!.+\b(?:clique|clica|aperte|aperta|pressione|selecione)\b)"
    r"(?!.*(?:\be\b|\bentao\b|[,;.])\s*(?:(?:em\s+seguida|tambem|ja)\s+)?(?:toque|toca|tocar|confirme|confirma|confirmar|arraste|arrasta|envia|enviar|mande|manda|apaga|fecha|salva|compra|paga|exclui)\b)"  # ordem somada depois da aula
    r"(?:clique|clica|clicar|aperte|aperta|apertar|pressione|pressiona|pressionar|selecione|seleciona|selecionar)\s+"
    r"(?:em|no|na|nos|nas|sobre)\s+(?:(?:o|a|cada|um|uma)\s+)?"
    r"(?:grafico|figura|imagem|tabela|diagrama|mapa|esquema|linha\s+do\s+tempo|ilustracao|infografico)s?\b.*"
    r"\b(?:para|pra|a\s+fim\s+de)\s+"
    r"(?:interpretar|entender|compreender|analisar|aprender|estudar|identificar|observar|comparar|explorar|responder)\b.*")


def acao_de_tela(texto):
    """O pedido comum mexe na tela (ou a olha)? É o que exige o clique na voz e fica de fora do celular."""
    pedido = entender(texto, None)
    return pedido is not None and pedido[0] == "comando" and pedido[1].startswith(("agir ", "tela"))


def _sem_cortesia(texto):
    """(o que se pede, o mesmo sem acento, o começo tirado) ou None se não dá para separar letra a letra."""
    limpo = " ".join(str(texto or "").split()).strip(" .!?")
    simples = sem_acentos(limpo)
    if len(simples) != len(limpo):  # sem a mesma posição de cada letra, não dá para devolver o trecho como ele disse
        return None
    inicio = _ANTES.match(simples).end()
    depois = _DEPOIS.search(simples, inicio)
    fim = depois.start() if depois else len(simples)
    return limpo[inicio:fim].strip(" ,"), simples[inicio:fim].strip(" ,"), simples[:inicio]


def _nome_do_programa(simples):
    """(começo do nome, nome, há um "e faça..." depois) para "abra o X", ou None se X não parece um programa."""
    abrir = _ABRIR.fullmatch(simples)
    if abrir is None:
        return None
    seguida = _EM_SEGUIDA.search(simples)
    fim = seguida.start() if seguida else len(simples)
    nome = simples[abrir.start("nome"):fim].strip(" ,")
    if not nome or _ENDERECO.search(nome) or len(nome.split()) > MAX_PALAVRAS_DO_NOME:
        return None
    if not abrir["explicito"] and nome not in _COM_ARQUIVOS:
        sem_bloco = _BLOCO.sub("", nome)
        if (_NAO_COMECA_NOME.match(nome) or _NAO_E_PROGRAMA.search(sem_bloco) or _LIGACAO.search(sem_bloco)
                or any(c.isdigit() for c in nome)
                or (abrir["artigo"] in ("os ", "as ") and nome not in _PLURAIS)):
            return None
    return abrir.start("nome"), nome, seguida is not None


def programa_pedido(texto):
    """O programa que o pedido manda abrir ("abra o Anki e crie um cartão" -> "anki"), sem acento, ou None."""
    partes = _sem_cortesia(texto)
    achado = None if partes is None else _nome_do_programa(partes[1])
    return None if achado is None else achado[1]


def _programa(limpo, simples):
    """("comando", ...) para "abra o X" e "abra o X e faça Y", ou None."""
    achado = _nome_do_programa(simples)
    if achado is None:
        return None
    inicio, _, seguida = achado
    if seguida:
        return "comando", f"agir tarefa {limpo}"
    return "comando", f"agir programa {limpo[inicio:]}"


def entender(texto, agora):
    """("dizer", resposta), ("comando", linha), ("orientar", aviso) ou None. `agora`: um datetime (None: sem relógio)."""
    partes = _sem_cortesia(texto)
    if partes is None:
        return None
    limpo, simples, comeco = partes
    # "tocar música ajuda a estudar?" é pergunta; "pode abrir o Word?" é pedido (tem "pode", "quero"...).
    duvida = (str(texto or "").rstrip(" .!").endswith("?") and simples.split(" ", 1)[0].endswith("r")
              and not _PEDIU.search(comeco))
    if _HORAS.fullmatch(simples):
        if agora is None:
            return None
        minutos = f" e {agora.minute} minuto{'s' if agora.minute != 1 else ''}" if agora.minute else ""
        if agora.hour in (0, 12):
            return "dizer", f"É {'meia-noite' if not agora.hour else 'meio-dia'}{minutos}."
        return "dizer", f"{'É' if agora.hour == 1 else 'São'} {agora.hour} hora{'s' if agora.hour != 1 else ''}{minutos}."
    if _DATA.fullmatch(simples):
        if agora is None:
            return None
        return "dizer", f"Hoje é {_DIAS[agora.weekday()]}, {agora.day} de {_MESES[agora.month - 1]} de {agora.year}."
    for comando, padrao in _COMANDOS:
        if padrao.fullmatch(simples):
            return "comando", comando
    if duvida:
        return None
    for padrao, aviso in _NAO_FACO:
        if padrao.fullmatch(simples):
            return "orientar", aviso
    if not comeco.strip(" ,") and _DIDATICA.fullmatch(simples):
        return None
    if _CLICAR.fullmatch(simples) or _FECHAR.fullmatch(simples):
        return "comando", f"agir tarefa {limpo}"
    digitar = _DIGITAR.fullmatch(simples)
    if digitar and not _PEDIDO_DE_TEXTO.match(digitar["texto"]) and len(digitar["texto"].split()) <= MAX_PALAVRAS_PARA_DIGITAR:
        return "comando", f"agir tarefa {limpo}"
    return _programa(limpo, simples)


def dica(texto, agora, proposta=None):
    """A linha que a janela mostra sob o campo enquanto o Flavio escreve. `proposta`: a de `proposta_comando`,
    que tem prioridade, como no núcleo."""
    if proposta is not None:
        if proposta.nivel == 1:
            return f"Vou mostrar: {proposta.comando_completo}."
        return f"Vou pedir o seu s/n e, com o sim, fazer: {proposta.comando_completo}."
    return explicar(entender(texto, agora))


def explicar(pedido):
    """Em uma linha, como o QUANTUM vai entender o que está escrito (a janela mostra enquanto ele escreve)."""
    if pedido is None:
        return ""
    tipo, texto = pedido
    if tipo == "dizer":
        return "Respondo na hora, sem modelo."
    if tipo == "orientar":
        return texto
    if texto.startswith("agir programa "):
        return f"Vou abrir «{texto[len('agir programa '):]}» pela barra de tarefas. Peço o seu sim antes."
    if texto.startswith("agir tarefa "):
        return "Enter deixa o comando «agir tarefa …» pronto; Enter de novo faz. Mostro os passos e peço o seu sim antes."
    if texto == "tela":
        return "Enter deixa o comando «tela» pronto (ou toque «Ver a tela»). Peço o seu sim antes: a imagem vai à IA."
    if texto == "agir programas":
        return "Vou listar os programas da barra de tarefas."
    return f"Vou mostrar: {texto}."
