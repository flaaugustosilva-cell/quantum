import difflib
import re
import unicodedata


COMANDOS = (
    ("sair", "Fecha o QUANTUM."),
    ("ajuda", "Mostra esta lista do que eu entendo."),
    ("versao", "Diz qual versão do QUANTUM você está usando."),
    ("status", "Mostra qual serviço e qual modelo estou usando agora, e onde ficam seus dados."),
    ("provedores", "Mostra todos os serviços que posso usar e qual deles está ativo."),
    ("fatos", "Mostra os fatos que guardei sobre você."),
    ("pesquisar <consulta>", "Pesquisa na web pela consulta informada, só com a sua confirmação (s/n)."),
    ("wikipedia <termo>", "Pesquisa um termo na Wikipédia, só com a sua confirmação (s/n)."),
    ("artigos <termo>", "Pesquisa artigos científicos sobre um termo, só com a sua confirmação (s/n)."),
    ("cve <código>", "Consulta um CVE no NVD (ex.: cve CVE-2021-44228), só com a sua confirmação."),
    ("ler <link>", "Lê uma página após a autorização necessária."),
    ("biblioteca", "Lista os arquivos .txt e .md da pasta biblioteca (só leitura, só neste computador)."),
    ("biblioteca <nome> [parte N]", "Mostra uma parte do arquivo; depois, analisar usa só o modelo local gemma4:e2b."),
    ("analisar", "Analisa a última fonte mostrada (Wikipédia, pesquisa ou parte da biblioteca); só no modo local."),
    ("analisar nuvem", "Analisa a última fonte no Ollama Cloud (nuvem), só com a sua confirmação."),
    ("fontes", "Lista as pesquisas web guardadas nesta sessão para a síntese (as 3 mais novas)."),
    ("limpar fontes", "Apaga as pesquisas guardadas para a síntese."),
    ("sintetizar nuvem <números>", "Síntese em cenários das pesquisas escolhidas, no Ollama Cloud, só com a sua confirmação."),
    ("sistema", "Mostra como está o seu computador agora (processador, memória, disco e portas abertas)."),
    ("fila", "Mostra os pedidos que você mandou do celular (💻 no Q) e faz cada um só com o seu sim."),
    ("tela [pergunta]", "Captura a tela uma vez, pergunta s/n e só então envia ao modelo de visão pela ponte; descreve e sugere passos, nunca clica nem digita."),
    ("agir janela", "Guarda a janela em frente (5 s para clicar nela) como a ÚNICA onde o QUANTUM pode agir."),
    ("agir <objetivo>", "Captura a tela (s/n), o modelo propõe UMA ação (clicar, digitar ou tecla) e ela só roda com a frase no guardião; Esc cancela; nada com senha, banco ou compras."),
    ("agir fim", "Esquece a janela escolhida."),
    ("audio [explicar]", "Mostra o diagnóstico de áudio do computador; 'audio explicar' inclui explicação local."),
    ("auditar codigo", "Audita o próprio código por regras fixas, sem modelo (só mostra na tela)."),
    ("propor melhorias", "Propõe melhorias a partir dos registros de uso (só mostra na tela; o modelo local redige; nada é aplicado)."),
    ("melhorar frase <texto>", "O modelo local sugere uma frase mais clara, com o comando certo; só mostra na tela, nada é executado."),
    ("checar link <link>", "Triagem de um link por regras fixas (encurtador, http, programa para baixar…); só olha o texto, não abre nada."),
    ("seguranca", "Mostra se a proteção do Windows (Defender, firewall, atualizações) parece ligada; só lê configurações, não muda nada."),
    ("conferir arquivo <nome>", "Mostra o SHA-256, o tipo e alertas de disfarce de um arquivo da pasta Downloads; nunca mostra o conteúdo."),
    ("criar nota <nome>", "Cria uma nota nova em notas/ com o texto que você digitar, só com o seu sim; desfazer apaga na mesma sessão."),
    ("registrar experiencia", "Registra uma experiência local."),
    ("buscar experiencia <palavras>", "Busca experiências locais."),
    ("parar", "Aciona o freio: recuso toda ação protegida até você reiniciar o QUANTUM."),
    ("desfazer [código]", "Lista ou desfaz as alterações feitas nesta sessão, só com a sua confirmação digitada."),
    ("verificar ligado", "Liga a verificação das respostas."),
    ("verificar desligado", "Desliga a verificação das respostas."),
    ("corrigir rota <rápido|inteligente|nuvem>", "Registra a rota corrigida da resposta anterior; não muda o modelo."),
    ("casos semelhantes <pergunta>", "Busca casos anteriores semelhantes e mostra a rota sugerida pelo modelo local."),
    ("gravidade [mapa|calcular|constantes|<abordagem>]", "Estudo da gravidade RG × MQ (Habilidade 22): fichas teóricas, lacunas e grandezas de Planck."),
    ("pensar ligado", "Liga o pensamento do modelo local: as respostas ficam melhores, só que mais lentas."),
    ("pensar desligado", "Desliga o pensamento do modelo local: as respostas ficam mais rápidas."),
    ("planejar ligado", "Liga o planejador: frases sem comando viram um plano de ferramentas (só nesta sessão)."),
    ("planejar desligado", "Desliga o planejador de pedidos."),
    ("usar local", "Passa a usar o modelo local, no seu computador."),
    ("usar nuvem", "Passa a usar o Ollama Cloud (nuvem)."),
    ("usar groq", "Passa a usar o Groq (nuvem)."),
    ("usar automatico", "Liga o modo automático (escolhe o modelo sozinho)."),
    ("usar modelo <nome>", "Escolhe qual modelo local eu uso."),
)

# Verbos comuns em frases normais ("corrigiu tudo"): não viram "Você quis dizer…?".
_SEM_SUGESTAO = frozenset({"corrigir"})

# Tarefa 5a (fatia 1): tabela dos comandos simples. São os comandos sem argumento que só
# mostram algo na tela: não passam pelo portão por conta própria, não mudam estado e não
# vão ao modelo da conversa. Cada forma aceita aponta para o nome da ação; o `main.py`
# guarda o que cada ação faz em `ACOES_COMANDOS_SIMPLES`.
#
# Forma EXATA: a entrada, só em minúsculas, tem de ser igual à forma (como era o
# `cmd == "status"` de antes; "status." ou "diagnóstico audio" não contam).
COMANDOS_SIMPLES_EXATOS = {
    "status": "status",
    "provedores": "provedores",
    "fatos": "fatos",
    "sistema": "sistema",
    "audio": "audio",
    "audio status": "audio",
    "diagnostico audio": "audio",
    "audio explicar": "audio explicar",
    "diagnostico audio explicar": "audio explicar",
}
# Forma SOLTA: aceita maiúsculas, acentos ("versão") e espaço, ponto ou "!" no fim
# (como era o `(ajuda|versao)[\s.!]*` de antes). Pergunta ("ajuda?") não conta.
COMANDOS_SIMPLES_SOLTOS = frozenset({"ajuda", "versao"})
_PADRAO_PALAVRA_SOLTA = re.compile(r"(\w+)[\s.!]*")


def comando_simples(entrada: str) -> str | None:
    """Devolve o nome da ação do comando simples digitado, ou None."""
    exato = COMANDOS_SIMPLES_EXATOS.get(entrada.lower())
    if exato is not None:
        return exato
    solto = _PADRAO_PALAVRA_SOLTA.fullmatch(sem_acentos(entrada))
    if solto and solto.group(1) in COMANDOS_SIMPLES_SOLTOS:
        return solto.group(1)
    return None


def sem_acentos(texto: str) -> str:
    decomposto = unicodedata.normalize("NFD", texto.casefold())
    return "".join(
        caractere
        for caractere in decomposto
        if unicodedata.category(caractere) != "Mn"
    )


def sugerir_comando(entrada: str) -> str | None:
    texto = entrada.strip()
    if not texto or texto.endswith("?"):
        return None

    palavras = texto.split()
    if len(palavras) > 2:
        return None

    primeira = sem_acentos(palavras[0]).strip(".,!;:")
    opcoes: dict[str, str] = {}
    for comando, _ in COMANDOS:
        primeira_do_comando = comando.split()[0]
        if primeira_do_comando in _SEM_SUGESTAO:
            continue
        opcoes.setdefault(sem_acentos(primeira_do_comando), primeira_do_comando)

    if primeira in opcoes:
        return None

    correspondencias = difflib.get_close_matches(
        primeira,
        tuple(opcoes),
        n=1,
        cutoff=0.85,
    )
    if not correspondencias:
        return None
    return opcoes[correspondencias[0]]


def texto_ajuda() -> str:
    return "\n".join(
        f"  {comando}: {descricao}"
        for comando, descricao in COMANDOS
    )
