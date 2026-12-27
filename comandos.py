import difflib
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
    ("biblioteca buscar <palavras>", "Procura palavras nos arquivos da biblioteca (só leitura, só neste computador)."),
    ("analisar", "Analisa a última fonte mostrada (Wikipédia, pesquisa ou parte da biblioteca); só no modo local."),
    ("analisar nuvem", "Analisa a última fonte no Ollama Cloud (nuvem), só com a sua confirmação."),
    ("fontes", "Lista as pesquisas web guardadas nesta sessão para a síntese (as 3 mais novas)."),
    ("limpar fontes", "Apaga as pesquisas guardadas para a síntese."),
    ("sintetizar nuvem <números>", "Síntese em cenários das pesquisas escolhidas, no Ollama Cloud, só com a sua confirmação."),
    ("sistema", "Mostra como está o seu computador agora (processador, memória, disco e portas abertas)."),
    ("fila", "Mostra os pedidos que você mandou do celular (💻 no Q) e faz cada um só com o seu sim."),
    ("tela [pergunta]", "Captura a tela uma vez, pergunta s/n e só então envia ao modelo de visão pela ponte; descreve e sugere passos, nunca clica nem digita."),
    ("agir janela", "Guarda a janela em frente (5 s para clicar nela) como a ÚNICA onde o QUANTUM pode agir."),
    ("agir botoes", "Lista os nomes dos botões e campos da janela escolhida; só lê, não clica e nada sai do computador."),
    ("agir tarefa <objetivo>", "Faz uma tarefa inteira na janela escolhida: envia os nomes dos botões à IA (s/n), mostra a lista de passos e executa só o que você aprovar; apagar, enviar, salvar e parecidos pedem aprovação separada; Esc para."),
    ("agir ensaio <objetivo>", "Igual ao agir tarefa, mas só mostra a lista: nada é feito."),
    ("agir liberar", "Na janela escolhida, aceita listas de até 15 passos e as janelas que ela abrir, até você fechá-la, fechar o QUANTUM ou digitar agir fim."),
    ("agir <objetivo>", "Volte à janela escolhida em 5 s: captura só ela (s/n para enviar), o modelo propõe UMA ação (clicar, digitar ou tecla) e ela só roda com a frase no guardião; Esc cancela; nada com senha, banco ou compras."),
    ("agir fim", "Esquece a janela escolhida."),
    ("audio [explicar]", "Mostra o diagnóstico de áudio do computador; 'audio explicar' inclui explicação local."),
    ("auditar codigo", "Audita o próprio código por regras fixas, sem modelo (só mostra na tela)."),
    ("propor melhorias", "Propõe melhorias a partir dos registros de uso (só mostra na tela; o modelo local redige; nada é aplicado)."),
    ("melhorar frase <texto>", "O modelo local sugere uma frase mais clara, com o comando certo; só mostra na tela, nada é executado."),
    ("checar link <link>", "Triagem de um link por regras fixas (encurtador, http, programa para baixar…); só olha o texto, não abre nada."),
    ("seguranca", "Mostra se a proteção do Windows (Defender, firewall, atualizações) parece ligada; só lê configurações, não muda nada."),
    ("conferir arquivo <nome>", "Mostra o SHA-256, o tipo e alertas de disfarce de um arquivo da pasta Downloads; nunca mostra o conteúdo."),
    ("conferir auditoria", "Confere se alguém mexeu no registro do guardião; só lê."),
    ("criar nota <nome>", "Cria uma nota nova em notas/ com o texto que você digitar, só com o seu sim; desfazer apaga na mesma sessão (com o guardião isolado, também depois)."),
    ("registrar experiencia", "Registra uma experiência local."),
    ("buscar experiencia <palavras>", "Busca experiências locais."),
    ("parar", "Aciona o freio: recuso toda ação protegida até você reiniciar o QUANTUM."),
    ("desfazer [código]", "Lista ou desfaz as alterações feitas nesta sessão (com o guardião isolado, também as de antes), só com a sua confirmação digitada."),
    ("verificar ligado", "Liga a verificação das respostas."),
    ("verificar desligado", "Desliga a verificação das respostas."),
    ("corrigir rota <rápido|inteligente|nuvem>", "Registra a rota corrigida da resposta anterior; não muda o modelo."),
    ("casos semelhantes <pergunta>", "Busca casos anteriores semelhantes e mostra a rota sugerida pelo modelo local."),
    ("gravidade [mapa|calcular|constantes|<abordagem>]", "Estudo da gravidade RG × MQ (Habilidade 22): fichas teóricas, lacunas e grandezas de Planck."),
    ("pensar ligado", "Liga o pensamento do modelo local: as respostas ficam melhores, só que mais lentas."),
    ("pensar desligado", "Desliga o pensamento do modelo local: as respostas ficam mais rápidas."),
    ("planejar ligado", "Liga o planejador: frases sem comando viram um plano de ferramentas (só nesta sessão)."),
    ("planejar desligado", "Desliga o planejador de pedidos."),
    ("teia ligado", "Liga as sugestões da TEIA: digo qual comando entendi numa frase, sem executar nada (só nesta sessão; depois de um treino, já abre ligado)."),
    ("teia desligado", "Desliga as sugestões da TEIA."),
    ("teia guardar ligado", "Passo a guardar neste PC suas frases, os comandos que usar e as perguntas de aula que a TEIA errar, para ela aprender e treinar sozinha."),
    ("teia guardar desligado", "Paro de guardar para a TEIA (frases, comandos e perguntas de aula)."),
    ("teia pedidos", "Mostra quantas frases estão guardadas para a TEIA e as últimas dez."),
    ("teia pedidos apagar tudo", "Apaga tudo o que a TEIA guardou e o que aprendeu com isso."),
    ("teia comparar", "Mostra o que mudou nas suas frases entre a TEIA de agora e a versão anterior."),
    ("teia voltar", "Desfaz o último treino da TEIA com as suas frases e volta à versão anterior."),
    ("teia erros", "Mostra as perguntas de aula que a TEIA errou ou não soube."),
    ("teia erros ligado", "Passo a anotar neste PC as perguntas de aula que a TEIA errar ou não souber."),
    ("teia erros desligado", "Paro de anotar essas perguntas."),
    ("teia erros apagar tudo", "Apaga as perguntas de aula anotadas."),
    ("usar local", "Passa a usar o modelo local, no seu computador."),
    ("usar nuvem", "Passa a usar o Ollama Cloud (nuvem)."),
    ("usar groq", "Passa a usar o Groq (nuvem)."),
    ("usar automatico", "Liga o modo automático (escolhe o modelo sozinho)."),
    ("usar modelo <nome>", "Escolhe qual modelo local eu uso."),
)

# Verbos comuns em frases normais ("corrigiu tudo"): não viram "Você quis dizer…?".
_SEM_SUGESTAO = frozenset({"corrigir", "teia"})  # "teias alimentares" e "teria exemplos" são conversa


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


# Tarefa 17: contas não são comandos; a pessoa digita a expressão direto.
_AJUDA_CONTAS = (
    "  Contas, sem comando: raiz(144), log(1000), log(8, base=2), ln(10), sen(30 graus), "
    "cos(pi rad), const(m_e) * const(c)**2."
)


def texto_ajuda() -> str:
    return "\n".join(
        f"  {comando}: {descricao}"
        for comando, descricao in COMANDOS
    ) + "\n\n" + _AJUDA_CONTAS
