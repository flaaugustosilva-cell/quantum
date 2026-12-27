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
    ("teia ligado", "Liga as sugestões da TEIA: digo qual comando entendi numa frase, sem executar nada (só nesta sessão)."),
    ("teia desligado", "Desliga as sugestões da TEIA."),
    ("teia guardar ligado", "Passo a guardar neste PC as frases que você digita, para treinar a TEIA."),
    ("teia guardar desligado", "Paro de guardar suas frases para a TEIA."),
    ("teia pedidos", "Mostra quantas frases estão guardadas para a TEIA e as últimas dez."),
    ("teia pedidos apagar tudo", "Apaga todas as frases guardadas para a TEIA."),
    ("usar local", "Passa a usar o modelo local, no seu computador."),
    ("usar nuvem", "Passa a usar o Ollama Cloud (nuvem)."),
    ("usar groq", "Passa a usar o Groq (nuvem)."),
    ("usar automatico", "Liga o modo automático (escolhe o modelo sozinho)."),
    ("usar modelo <nome>", "Escolhe qual modelo local eu uso."),
)

# Verbos comuns em frases normais ("corrigiu tudo"): não viram "Você quis dizer…?".
_SEM_SUGESTAO = frozenset({"corrigir"})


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


def _secoes_ajuda():
    """Liga o catálogo às legendas reais da janela. Nenhum item do menu é executado."""
    from botoes_janela import FORA_DO_MENU, MENU

    por_comando = {}
    for secao, itens in MENU:
        for item in itens:
            chave = item.comando
            if chave.startswith("corrigir rota "):
                chave = "corrigir rota"
            elif chave == "biblioteca" and item.pergunta:
                chave = "biblioteca <nome>"
            por_comando.setdefault(chave, []).append((secao, item.nome))

    secoes = {secao: [] for secao, _ in MENU}
    for nome, descricao in COMANDOS:
        chave = re.split(r" [<\[]", nome, maxsplit=1)[0]
        if nome.startswith("biblioteca <nome>"):
            chave = "biblioteca <nome>"
        destinos = por_comando.get(chave)
        if nome in FORA_DO_MENU or not destinos:
            secao = "Outros comandos"
            onde = FORA_DO_MENU.get(nome, "Digite na conversa.")
        else:
            secao = destinos[0][0]
            onde = " / ".join(legenda for _, legenda in destinos)
        secoes.setdefault(secao, []).append((nome, descricao, onde))
    return secoes


def _palavras(texto):
    return re.findall(r"[a-z0-9]+", sem_acentos(texto))


def texto_ajuda(busca: str = "") -> str:
    """Ajuda local por assunto. Só mostra textos fixos, mesmo se a busca for um comando."""
    if len(busca) > 120:
        return "Procure com até 120 caracteres. Exemplo: ajuda buscar som"
    termos = set(_palavras(busca))
    if busca and not termos:
        return "Escreva o que procura. Exemplo: ajuda buscar nota"

    def combina(texto):
        palavras = _palavras(texto)
        return all(any(p.startswith(t) for p in palavras) for t in termos)

    blocos = []
    for secao, itens in _secoes_ajuda().items():
        linhas = []
        for nome, descricao, onde in itens:
            if not termos or combina(f"{nome} {descricao} {onde} {secao}"):
                linhas.append(f"  {nome}: {descricao}")
                if termos:
                    linhas.append(f"    {onde}" if secao == "Outros comandos" else f"    Menu: {secao} → {onde}")
        if linhas:
            blocos.append("\n".join([secao.upper(), *linhas]))
    if not termos or combina("calculadora matemática " + _AJUDA_CONTAS):
        blocos.append("CALCULADORA\n" + _AJUDA_CONTAS)
    if not blocos:
        return "Não encontrei esse assunto. Tente uma palavra, como som ou nota, ou digite ajuda."
    inicio = ("Só estou mostrando a ajuda. Nenhum comando foi executado." if termos else
              "Para filtrar, digite ajuda buscar e uma palavra. Exemplo: ajuda buscar som")
    return "\n\n".join([inicio, *blocos])
