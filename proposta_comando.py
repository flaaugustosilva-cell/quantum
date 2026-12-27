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

# Qual modelo responde: o sistema informa (o modelo erra o próprio nome; em 26/12/2026 disse ser "GPT-4").
_MODELO = r"modelo(?:\s+(?:de\s+(?:linguagem|ia|inteligencia\s+artificial)|local))?"
_NOME_DE_IA = r"(?:o\s+|a\s+)?(?:chat\s?gpt|gpt|gemini|gemma|claude|llama|copilot|deepseek|qwen)(?:[\s-]?\d+\w*(?:[.:]\w+)*)?(?:[\s-](?:turbo|mini|pro|flash|opus|sonnet|haiku|fable))?"
_PADROES_MODELO = (
    re.compile(
        rf"^(?:(?:me\s+)?(?:diga|fale|fala|diz)\s+)?(?:qual|que)\s+(?:e\s+)?(?:o\s+)?(?:nome\s+do\s+|seu\s+)?{_MODELO}\s*"
        r"(?:(?:e\s+)?(?:que\s+)?(?:(?:me\s+)?(?:esta\s+)?(?:me\s+)?(?:responde|respondendo|responder)(?:\s+(?:aqui|agora|as\s+minhas\s+perguntas))*"
        r"|voce\s+(?:e|usa|esta\s+usando)|(?:o\s+)?quantum\s+(?:usa|esta\s+usando)|(?:esta\s+)?(?:ativo|atual|em\s+uso|sendo\s+usado)"
        r"|estamos\s+usando))(?:\s+(?:aqui|agora))?$"
    ),
    re.compile(rf"^(?:qual\s+(?:e\s+)?(?:o\s+)?)?{_MODELO}\s+(?:ativo|atual)$"),
    re.compile(rf"^(?:(?:voce|quantum)\s+e|(?:voce|quantum|aqui)\s+(?:usa|esta\s+usando))\s+{_NOME_DE_IA}$"),
    re.compile(rf"^qual\s+(?:e\s+)?(?:o\s+)?seu\s+{_MODELO}$"),
    re.compile(r"^(?:qual|que)\s+(?:ia|inteligencia\s+artificial)\s+(?:e\s+)?(?:que\s+)?(?:esta\s+)?(?:responde|respondendo)(?:\s+(?:aqui|agora))?$"),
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

_PADRAO_PESQUISAR = re.compile(
    r"^(?:pesquis(?:ar|e)|procur(?:ar|e)|busc(?:ar|a))\s+(?:na\s+internet|na\s+web|na\s+rede)\s*(?:sobre|de|por)?\s+(?P<consulta>.+)$"
)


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

    for padrao in _PADROES_MODELO:
        if padrao.fullmatch(normalizado):
            return PropostaComando(
                comando="status",
                argumento="modelo",
                nivel=1,
                comando_completo="status",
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
    for padrao in _PADROES_WIKIPEDIA:
        m = padrao.fullmatch(normalizado)
        if m:
            inicio = m.start("termo")
            termo = _limpar_pontuacao_borda(limpo[inicio:])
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

    m_pesq = _PADRAO_PESQUISAR.fullmatch(normalizado)
    if m_pesq:
        inicio = m_pesq.start("consulta")
        consulta = _limpar_pontuacao_borda(limpo[inicio:])
        if consulta:
            return PropostaComando(
                comando="pesquisar",
                argumento=consulta,
                nivel=2,
                destino=servico_pesquisa,
                comando_completo=f"pesquisar {consulta}",
            )

    return None
