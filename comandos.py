import difflib
import unicodedata


COMANDOS = (
    ("sair", "Encerra o QUANTUM."),
    ("ajuda", "Mostra esta lista de comandos."),
    ("versao", "Mostra a versão do QUANTUM."),
    ("status", "Mostra o status do provedor atual."),
    ("provedores", "Lista os provedores disponíveis."),
    ("fatos", "Mostra os fatos estruturados salvos."),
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
    ("sistema", "Mostra o estado do sistema."),
    ("audio [explicar]", "Mostra o diagnóstico de áudio do computador; 'audio explicar' inclui explicação local."),
    ("auditar codigo", "Audita o próprio código por regras fixas, sem modelo (só mostra na tela)."),
    ("propor melhorias", "Propõe melhorias a partir dos registros de uso (só mostra na tela; o modelo local redige; nada é aplicado)."),
    ("checar link <link>", "Triagem de um link por regras fixas (encurtador, http, programa para baixar…); só olha o texto, não abre nada."),
    ("seguranca", "Mostra se a proteção do Windows (Defender, firewall, atualizações) parece ligada; só lê configurações, não muda nada."),
    ("conferir arquivo <nome>", "Mostra o SHA-256, o tipo e alertas de disfarce de um arquivo da pasta Downloads; nunca mostra o conteúdo."),
    ("criar nota <nome>", "Cria uma nota nova em notas/ com o texto que você digitar, só com o seu sim; desfazer apaga na mesma sessão."),
    ("registrar experiencia", "Registra uma experiência local."),
    ("buscar experiencia <palavras>", "Busca experiências locais."),
    ("parar", "Interrompe operações protegidas."),
    ("desfazer [código]", "Lista ou desfaz as alterações feitas nesta sessão, só com a sua confirmação digitada."),
    ("verificar ligado", "Liga a verificação das respostas."),
    ("verificar desligado", "Desliga a verificação das respostas."),
    ("corrigir rota <rápido|inteligente|nuvem>", "Registra a rota corrigida da resposta anterior; não muda o modelo."),
    ("casos semelhantes <pergunta>", "Busca casos anteriores semelhantes e mostra a rota sugerida pelo modelo local."),
    ("gravidade [mapa|calcular|constantes|<abordagem>]", "Estudo da gravidade RG × MQ (Habilidade 22): fichas teóricas, lacunas e grandezas de Planck."),
    ("pensar ligado", "Liga o pensamento do modelo local (respostas melhores e mais lentas)."),
    ("pensar desligado", "Desliga o pensamento do modelo local (respostas mais rápidas)."),
    ("planejar ligado", "Liga o planejador: frases sem comando viram um plano de ferramentas (só nesta sessão)."),
    ("planejar desligado", "Desliga o planejador de pedidos."),
    ("usar local", "Muda para o provedor local."),
    ("usar nuvem", "Muda para o provedor Ollama Cloud."),
    ("usar groq", "Muda para o provedor Groq."),
    ("usar automatico", "Liga o modo automático (escolhe o modelo sozinho)."),
    ("usar modelo <nome>", "Seleciona um modelo local."),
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


def texto_ajuda() -> str:
    return "\n".join(
        f"  {comando}: {descricao}"
        for comando, descricao in COMANDOS
    )
