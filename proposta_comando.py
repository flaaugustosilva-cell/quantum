"""Reconhecimento determinístico de propostas de comando a partir de frases normais (A2).

Princípio da escada de autonomia (observação -> proposta -> execução autorizada):
- Nível 1: Leitura local, sem rede e sem custo ('sistema', 'status', 'provedores',
  'fatos', 'buscar experiencia'). Roda automaticamente após registrar a proposta.
- Nível 2: Sai da máquina ('wikipedia', 'artigos', 'ler', 'pesquisar'). Propõe o
  comando pronto, diz para onde a consulta vai e pede confirmação (s/n).
  'ler' continua passando pelo portão de autorização com sua frase e simulação dry-run.

Trava de segurança:
- Nenhum comando é adivinhado; frases ambíguas não viram proposta.
- Só o que o usuário digita no chat pode virar proposta.
- Texto vindo da rede, fontes externas ou saídas do modelo nunca disparam propostas.
"""

from dataclasses import dataclass
import re
import unicodedata

from comandos import sem_acentos


@dataclass(frozen=True)
class PropostaComando:
    """Representa um comando proposto a partir de linguagem natural."""

    comando: str
    argumento: str = ""
    nivel: int = 1
    destino: str = ""
    comando_completo: str = ""


# Mesmo limite do comando exato (`fontes_cientificas.MAX_TERMO`): acima dele a frase
# não vira proposta, em vez de perguntar s/n e só depois dar o erro.
MAX_TERMO_PROPOSTA = 200


def _limpar_pontuacao_borda(texto: str) -> str:
    """Remove pontuação e espaços nas bordas de uma string."""
    return texto.strip(" \t\r\n.?!;:\"'")


# ------------------------------------------------------------
# Padrões de Nível 1 (Leitura local, sem rede, sem custo)
# ------------------------------------------------------------

_PADROES_SISTEMA = (
    # "como está o pc?", "como tá o computador?", "como está a máquina?", "como está o sistema?"
    re.compile(
        r"^como\s+(?:est[aá]|t[aá])\s+(?:[oa]\s+)?(?:pc|computador|sistema|maquina)$"
    ),
    # "como está a ram?", "como está a cpu?", "como está o uso de memória?"
    re.compile(
        r"^como\s+(?:est[aá]|t[aá])\s+(?:a\s+(?:ram|cpu|memoria(?:\s+do\s+pc)?)|o\s+(?:uso\s+de\s+)?(?:cpu|memoria|disco|ram))$"
    ),
    # "estado do pc", "estado do computador", "ver estado do sistema"
    re.compile(
        r"^(?:(?:ver|mostrar|exibir)\s+(?:o\s+)?)?estado\s+d[oe]\s+(?:pc|computador|sistema|maquina)$"
    ),
    # "status do pc", "status do computador", "status da máquina"
    re.compile(
        r"^status\s+d[oe]\s+(?:pc|computador|maquina)$"
    ),
    # "ver o sistema", "mostrar o sistema"
    re.compile(
        r"^(?:ver|mostrar|exibir)\s+(?:o\s+)?sistema$"
    ),
    re.compile(
        r"^(?:ver|mostrar|exibir)\s+(?:o\s+)?estado\s+do\s+sistema$"
    ),
    # "informações do sistema", "informações do pc"
    re.compile(
        r"^informacoes\s+d[oe]\s+(?:pc|computador|sistema|maquina)$"
    ),
    # "uso de cpu", "uso de memória"
    re.compile(
        r"^uso\s+de\s+(?:cpu|memoria|ram)(?:\s+d[oe]\s+(?:pc|computador|sistema))?$"
    ),
)

_PADROES_AUDIO = (
    # "como está o som?", "como tá o som?", "como está o áudio?"
    re.compile(
        r"^como\s+(?:est[aá]|t[aá])\s+(?:o\s+)?(?:som|audio)$"
    ),
    # "estado do som", "estado do áudio", "ver áudio", "ver som"
    re.compile(
        r"^(?:(?:ver|mostrar|exibir)\s+(?:o\s+)?)?estado\s+d[oe]\s+(?:som|audio)$"
    ),
    # "diagnóstico do som", "diagnóstico de áudio"
    re.compile(
        r"^(?:(?:fazer|ver|mostrar)\s+)?diagnostico\s+d[oe]\s+(?:som|audio)$"
    ),
    # "estou sem som", "sem som", "o som não funciona"
    re.compile(
        r"^(?:estou\s+)?sem\s+(?:som|audio)$"
    ),
    re.compile(
        r"^(?:o\s+)?(?:som|audio)\s+n[aã]o\s+funciona$"
    ),
)

_PADROES_STATUS = (
    # "qual o status?", "como está o status?", "qual é o status atual?", "status atual"
    re.compile(
        r"^(?:como\s+(?:est[aá]|t[aá])\s+(?:o\s+)?status|qual\s+(?:[eé]\s+)?(?:o\s+)?status(?:\s+(?:atual|do\s+(?:provedor|modelo|quantum|sistema)))?|status\s+atual)$"
    ),
    # "ver status", "mostrar status"
    re.compile(
        r"^(?:ver|mostrar|exibir)\s+(?:o\s+)?status$"
    ),
    # "qual provedor está ativo?", "qual o provedor atual?", "provedor ativo"
    re.compile(
        r"^(?:qual\s+(?:[eé]\s+)?(?:o\s+)?)?provedor\s+(?:ativo|atual)$"
    ),
    re.compile(
        r"^qual\s+provedor\s+(?:est[aá]|esta)\s+(?:ativo|sendo\s+usado|em\s+uso)$"
    ),
    re.compile(
        r"^qual\s+provedor\s+(?:voc[eê]|estamos)\s+(?:est[aá]\s+)?usando$"
    ),
    # "qual modelo está ativo?", "qual o modelo atual?", "modelo ativo"
    re.compile(
        r"^(?:qual\s+(?:[eé]\s+)?(?:o\s+)?)?modelo\s+(?:ativo|atual)$"
    ),
    re.compile(
        r"^qual\s+modelo\s+(?:est[aá]|esta)\s+(?:ativo|sendo\s+usado|em\s+uso)$"
    ),
    re.compile(
        r"^qual\s+modelo\s+(?:voc[eê]|estamos)\s+(?:est[aá]\s+)?usando$"
    ),
)

_PADROES_PROVEDORES = (
    # "quais provedores?", "quais os provedores?", "quais são os provedores disponíveis?"
    re.compile(
        r"^quais\s+(?:s[aã]o\s+)?(?:os\s+)?provedores(?:\s+dispon[ií]veis)?$"
    ),
    # "listar provedores", "mostrar provedores", "ver provedores", "lista de provedores"
    re.compile(
        r"^(?:(?:listar|mostrar|ver|exibir)\s+(?:os\s+)?provedores|lista\s+de\s+provedores)$"
    ),
    # "quais provedores posso usar?", "quais modelos de nuvem posso usar?"
    re.compile(
        r"^quais\s+provedores\s+(?:posso\s+usar|est[aã]o\s+dispon[ií]veis)$"
    ),
    re.compile(
        r"^quais\s+modelos\s+de\s+nuvem\s+posso\s+usar$"
    ),
)

_PADROES_FATOS = (
    # "quais fatos?", "quais fatos estão salvos?", "quais fatos você salvou?", "quais são os fatos salvos?"
    re.compile(
        r"^(?:quais\s+(?:(?:s[aã]o|est[aã]o)\s+)?(?:os\s+)?fatos(?:\s+(?:est[aã]o\s+)?(?:salvos|guardados|armazenados|registrados))?|fatos\s+salvos|quais\s+fatos\s+voc[eê]\s+(?:salvou|guardou|gravou|tem))$"
    ),
    # "o que está salvo nos fatos?", "o que você tem salvo nos fatos?"
    re.compile(
        r"^o\s+que\s+(?:est[aá]|tem|voc[eê]\s+tem)\s+(?:salvo|guardado|armazenado|registrado)\s+nos\s+fatos$"
    ),
    # "ver fatos", "mostrar fatos", "listar fatos", "lista de fatos"
    re.compile(
        r"^(?:(?:ver|mostrar|listar|exibir)\s+(?:os\s+)?fatos|lista\s+de\s+fatos)$"
    ),
)

_PADROES_GRAVIDADE = (
    # "estudo da gravidade", "estudo da gravidade quântica", "estudo rg mq"
    re.compile(
        r"^(?:(?:ver|mostrar|exibir)\s+(?:o\s+)?)?estudo\s+(?:da\s+)?gravidade(?:\s+(?:rg\s*x?\s*mq|quantica))?$"
    ),
    # "mapa de lacunas", "mapa de lacunas da gravidade"
    re.compile(
        r"^(?:(?:ver|mostrar|exibir)\s+(?:o\s+)?)?mapa\s+de\s+lacunas(?:\s+d[ao]\s+gravidade(?:\s+quantica)?)?$"
    ),
    # "constantes de planck", "grandezas de planck", "calcular grandezas de planck"
    re.compile(
        r"^(?:(?:ver|mostrar|calcular)\s+(?:as\s+)?)?(?:constantes|grandezas)\s+de\s+planck$"
    ),
    # "abordagens de gravidade quantica"
    re.compile(
        r"^(?:(?:ver|mostrar|listar)\s+(?:as\s+)?)?abordagens\s+d[ao]\s+gravidade(?:\s+quantica)?$"
    ),
)


_PADRAO_CASOS_SEMELHANTES = re.compile(
    r"^(?:buscar|ver|mostrar|quais|qual)?\s*(?:os\s+)?casos\s+(?:semelhantes|parecidos)(?:\s+(?:a|com|sobre|de|para))?\s+(?P<termo>.+)$"
)

_PADRAO_BUSCAR_EXP = re.compile(
    r"^(?:buscar|procure|procurar|pesquisar|pesquise)\s+(?:nas\s+)?experi[eê]ncias?\s*(?:sobre|de|com|por)?\s+(?P<termo>.+)$"
)

# ------------------------------------------------------------
# Padrões de Nível 2 (Sai da máquina - rede)
# ------------------------------------------------------------

# Sem "pesquisar": `pesquisar <consulta>` é o comando exato (Tavily) e não muda de destino.
_PADRAO_WIKIPEDIA_NO_FIM = re.compile(
    r"^(?:pesquis(?:e|a)|procur(?:ar|e|a)|busc(?:ar|a)|busque|vej(?:ar|a)|consult(?:ar|e))\s+(?P<termo>.+?)\s+na\s+wikip[eê]dia$"
)

_PADROES_WIKIPEDIA = (
    # "o que a wikipédia diz sobre X?", "o que diz a wikipedia sobre X?"
    re.compile(
        r"^(?:o\s+que\s+(?:a\s+)?wikip[eê]dia\s+(?:diz|fala|conta)|o\s+que\s+diz\s+(?:a\s+)?wikip[eê]dia)\s+sobre\s+(?P<termo>.+)$"
    ),
    # "pesquise na wikipédia sobre X", "procure na wikipedia X", "buscar na wikipédia X"
    re.compile(
        r"^(?:pesquis(?:ar|e)|procur(?:ar|e)|busc(?:ar|a)|vej(?:ar|a)|olh(?:ar|e)|consult(?:ar|e))\s+(?:na\s+|a\s+)?wikip[eê]dia\s*(?:sobre|de|por)?\s+(?P<termo>.+)$"
    ),
    # "artigo da wikipédia sobre X", "página da wikipédia sobre X"
    re.compile(
        r"^(?:artigo|p[aá]gina)\s+da\s+wikip[eê]dia\s+sobre\s+(?P<termo>.+)$"
    ),
)

_PADROES_ARTIGOS = (
    # "procure artigos sobre X", "pesquise artigos científicos sobre X"
    re.compile(
        r"^(?:pesquis(?:ar|e)|procur(?:ar|e)|busc(?:ar|a)|encontr(?:ar|e))\s+artigos(?:\s+cient[ií]ficos)?\s*(?:sobre|de|por)?\s+(?P<termo>.+)$"
    ),
    # "artigos científicos sobre X", "artigos sobre X"
    re.compile(
        r"^artigos(?:\s+cient[ií]ficos)?\s+sobre\s+(?P<termo>.+)$"
    ),
)

_PADRAO_LER = re.compile(
    r"^(?:leia|ler|acesse|acessar)\s+(?:a\s+p[aá]gina|o\s+link|o\s+artigo|o\s+site)?\s*(?:em\s+)?(?P<link>https?://\S+)$"
)

# "pesquise na internet X" e "procure X no google": as duas ordens, com o verbo do jeito que se fala.
_VERBO_PESQUISAR = r"(?:pesquis(?:ar|e|a)|procur(?:ar|e|a)|busc(?:ar|a)|busque)"
# "no Google Drive/Agenda/Chrome..." é um programa ou serviço, não uma busca na web.
_ONDE_PESQUISAR = r"(?:na\s+internet|na\s+web|na\s+rede|no\s+google(?!\s+(?:drive|agenda|docs|fotos|maps|chrome|keep|meet|planilhas)\b))"
_PADRAO_PESQUISAR = re.compile(
    rf"^{_VERBO_PESQUISAR}\s+{_ONDE_PESQUISAR}\s*(?:sobre|de|por)?\s+(?P<consulta>.+)$"
)
# "pesquisa científica na internet" e "busca por privacidade na internet" são assunto, não pedido.
_NOME_NAO_VERBO = r"(?!(?:pesquisa|busca)\s+(?:cientifica|academica|bibliografica|escolar|quantitativa|qualitativa|operacional|por)\b)"
_PADRAO_PESQUISAR_NO_FIM = re.compile(rf"^{_NOME_NAO_VERBO}{_VERBO_PESQUISAR}\s+(?P<consulta>.+?)\s+{_ONDE_PESQUISAR}$")


# ------------------------------------------------------------
# Fato atual (tarefa 8, rodada 004): a resposta muda com o tempo
# ------------------------------------------------------------

_FATO_ATUAL_FORA = re.compile(
    # quem pediu para não pesquisar; assunto pessoal (não é da internet); relógio; ano já passado
    r"\b(?:sem\s+(?:pesquis\w+|internet|buscar)|offline|eu|meus?|minhas?|noss[oa]s?|voces?|seus?|suas?"
    r"|que\s+(?:dia|horas?)|data\s+de\s+hoje|me|mim|comigo|nos|a\s+gente|mae|pai|filh[oa]s?|irma[os]?|espos[oa]|marido|namorad[oa]"
    r"|senhas?|remedios?|dose|medic[oa]s?|exames?|consulta|valor\s+atual\s+de\s+um\w*|1\d{3}|200\d|201\d)\b"
)
_PERGUNTA = r"(?:e\s+)?(?:quem|qual|quais|quanto|quantos|quantas|quando|onde(?!\s+esta\b)|como\s+(?:esta|estao|anda|ficou)|o\s+que\s+(?:aconteceu|esta\s+acontecendo)|vai|houve|saiu|sai|tem|havera)\b"
_DIA = r"(?:hoje|ontem|amanha|agora|neste\s+momento)"
# "última" e "próxima" sozinhas não bastam: a última letra do alfabeto não muda.
_NOVIDADE = (
    r"(?:noticias?|vers(?:ao|oes)|jogos?|partidas?|corridas?|eleic(?:ao|oes)|eclipses?|premios?|copa|olimpiadas?|miss(?:ao|oes)"
    r"|lancamentos?|filmes?|series?|episodios?|atualizac(?:ao|oes)|feriados?|resultados?|pesquisas?|descobertas?|enem|vestibular)"
)
_MOMENTO = (
    rf"\b(?:{_DIA}|atual|atuais|atualmente|est[ea]\s+(?:semana|mes|ano)|mais\s+nov[oa]s?|(?:mais\s+)?recentes?"
    rf"|(?:ultim|proxim)[oa]s?\s+{_NOVIDADE}|202[5-9]|203\d"
    r"|n?[oad]e?\s+(?:domingo|segunda-feira|terca-feira|quarta-feira|quinta-feira|sexta-feira|sabado))\b"
)
_CARGO = (
    r"(?:e|sao)\s+(?:[oa]s?\s+)?(?:presidente|vice-presidente|governador\w*|prefeit[oa]|ministr[oa]|papa|(?:rei|rainha)\s+d[aoe]"
    r"|ceo|tecnico|treinador\w*|campea|campeao|recordista|primeir[oa]-ministr[oa])\b"
)
_ASSUNTO = (
    r"(?:cotacao|taxa\s+(?:selic|de\s+juros|de\s+desemprego)|salario\s+minimo|previsao\s+d(?:o\s+tempo|e\s+chuva)|placar"
    r"|preco\s+d[aoe]s?\s+(?:gasolina|etanol|diesel|dolar|euro|ouro|petroleo|bitcoin|gas|carne|arroz|cafe))"
)
_PADROES_FATO_ATUAL = (
    re.compile(rf"^{_PERGUNTA}.*{_MOMENTO}"),
    re.compile(rf"^quem\s+{_CARGO}"),
    re.compile(rf"^(?:qual|quais|quanto|como\s+esta|tem)\b.*\b{_ASSUNTO}"),
    re.compile(r"^quanto\s+(?:custa|esta|vale)\s+(?:[oa]s?\s+|um[a]?\s+)?(?:dolar|euro|libra|bitcoin|ouro|gasolina|etanol)\b"),
    re.compile(r"^vai\s+(?:chover|fazer\s+(?:frio|calor|sol)|nevar)\b"),
    re.compile(r"^(?:ultimas\s+)?noticias\s+(?:sobre|de|do|da)\b"),
)


def pergunta_de_fato_atual(entrada) -> bool:
    """True se a pergunta parece pedir algo que muda com o tempo (cargo, preço, clima, notícia, versão).

    Só reconhece; não pesquisa, não envia e não decide. Na dúvida é False: a pergunta segue ao modelo.
    """
    if not isinstance(entrada, str):
        return False
    texto = _limpar_pontuacao_borda(unicodedata.normalize("NFC", entrada))
    if not texto or len(texto) > MAX_TERMO_PROPOSTA or not texto.isprintable():
        return False
    normalizado = " ".join(sem_acentos(texto).split())
    if _FATO_ATUAL_FORA.search(normalizado):
        return False
    # Pergunta sem palavra de pergunta ("o dólar subiu hoje?"): só com o ponto de interrogação e o dia.
    if entrada.rstrip().endswith("?") and re.search(rf"\b{_DIA}$", normalizado):
        return True
    return any(padrao.search(normalizado) for padrao in _PADROES_FATO_ATUAL)


def identificar_proposta(
    entrada: str, servico_pesquisa: str = "Tavily"
) -> PropostaComando | None:
    """Identifica se a entrada do usuário corresponde a uma proposta de comando.

    Devolve uma PropostaComando com os dados do comando, nível de risco e destino,
    ou None se a frase não corresponder a nenhuma proposta determinística.
    """
    if not isinstance(entrada, str):
        return None
    # NFC antes de tudo: com acento decomposto (NFD) as posições do texto sem acento
    # e do texto original não batiam e o termo vinha com pedaço da frase.
    bruto = unicodedata.normalize("NFC", entrada).strip()
    if not bruto:
        return None

    limpo = _limpar_pontuacao_borda(bruto)
    normalizado = sem_acentos(limpo)

    # 1. Leitura local (Nível 1)
    for padrao in _PADROES_SISTEMA:
        if padrao.fullmatch(normalizado):
            return PropostaComando(
                comando="sistema",
                nivel=1,
                comando_completo="sistema",
            )

    for padrao in _PADROES_AUDIO:
        if padrao.fullmatch(normalizado):
            return PropostaComando(
                comando="audio",
                nivel=1,
                comando_completo="audio",
            )

    for padrao in _PADROES_STATUS:
        if padrao.fullmatch(normalizado):
            return PropostaComando(
                comando="status",
                nivel=1,
                comando_completo="status",
            )

    for padrao in _PADROES_PROVEDORES:
        if padrao.fullmatch(normalizado):
            return PropostaComando(
                comando="provedores",
                nivel=1,
                comando_completo="provedores",
            )

    for padrao in _PADROES_GRAVIDADE:
        if padrao.fullmatch(normalizado):
            arg = ""
            if "lacuna" in normalizado:
                arg = "mapa"
            elif "planck" in normalizado or "calcul" in normalizado:
                arg = "calcular"
            return PropostaComando(
                comando="gravidade",
                argumento=arg,
                nivel=1,
                comando_completo=f"gravidade {arg}".strip(),
            )

    for padrao in _PADROES_FATOS:
        if padrao.fullmatch(normalizado):
            return PropostaComando(
                comando="fatos",
                nivel=1,
                comando_completo="fatos",
            )

    m_casos = _PADRAO_CASOS_SEMELHANTES.fullmatch(normalizado)
    if m_casos:
        inicio = m_casos.start("termo")
        termo = _limpar_pontuacao_borda(limpo[inicio:])
        if termo:
            return PropostaComando(
                comando="casos semelhantes",
                argumento=termo,
                nivel=1,
                comando_completo=f"casos semelhantes {termo}",
            )

    m_exp = _PADRAO_BUSCAR_EXP.fullmatch(normalizado)
    if m_exp:
        inicio = m_exp.start("termo")
        termo = _limpar_pontuacao_borda(limpo[inicio:])
        if termo:
            return PropostaComando(
                comando="buscar experiencia",
                argumento=termo,
                nivel=1,
                comando_completo=f"buscar experiencia {termo}",
            )

    # 2. Sai da máquina (Nível 2)
    for padrao in (*_PADROES_WIKIPEDIA, _PADRAO_WIKIPEDIA_NO_FIM):
        m = padrao.fullmatch(normalizado)
        if m:
            inicio, final = m.span("termo")
            termo = _limpar_pontuacao_borda(limpo[inicio:final])
            if termo and len(termo) > MAX_TERMO_PROPOSTA:
                return None  # longo demais: não pergunta s/n para depois recusar
            if termo:
                return PropostaComando(
                    comando="wikipedia",
                    argumento=termo,
                    nivel=2,
                    destino="Wikipédia",
                    comando_completo=f"wikipedia {termo}",
                )

    for padrao in _PADROES_ARTIGOS:
        m = padrao.fullmatch(normalizado)
        if m:
            inicio = m.start("termo")
            termo = _limpar_pontuacao_borda(limpo[inicio:])
            if termo and len(termo) > MAX_TERMO_PROPOSTA:
                return None  # longo demais: não pergunta s/n para depois recusar
            if termo:
                return PropostaComando(
                    comando="artigos",
                    argumento=termo,
                    nivel=2,
                    destino="OpenAlex",
                    comando_completo=f"artigos {termo}",
                )

    m_ler = _PADRAO_LER.fullmatch(limpo) or _PADRAO_LER.fullmatch(normalizado)
    if m_ler:
        inicio = m_ler.start("link")
        link = _limpar_pontuacao_borda(limpo[inicio:])
        if link:
            return PropostaComando(
                comando="ler",
                argumento=link,
                nivel=2,
                destino="Jina Reader",
                comando_completo=f"ler {link}",
            )

    m_pesq = _PADRAO_PESQUISAR.fullmatch(normalizado) or _PADRAO_PESQUISAR_NO_FIM.fullmatch(normalizado)
    if m_pesq:
        inicio, final = m_pesq.span("consulta")
        consulta = _limpar_pontuacao_borda(limpo[inicio:final])
        if consulta:
            return PropostaComando(
                comando="pesquisar",
                argumento=consulta,
                nivel=2,
                destino=servico_pesquisa,
                comando_completo=f"pesquisar {consulta}",
            )

    return None
