"""Registro do último caso de fonte externa e resposta a "qual a conclusão?" (Tarefa C).

Etapas do ciclo: verificar -> decidir (continuidade entre mensagens).
Nível de autonomia: diagnóstico. Nada aqui executa ação, chama modelo ou rede.

Por que existe: no log de 23/10/2026 a pesquisa trouxe lixo e, quando o Flavio
pediu "Agora diga a sua conclusão", o modelo não sabia de pesquisa nenhuma e
falou de si mesmo ("não tenho acesso a informações em tempo real"). A resposta
certa era: "a pesquisa falhou; não há base para concluir".

Regras (conferidas por código):
- O registro guarda SÓ metadados: a consulta (digitada pelo Flavio ou proposta
  pelo planejador e mostrada no s/n), a situação (ok, irrelevante, falhou), o
  motivo (mensagem de erro do próprio programa), os domínios de links já
  validados e a situação da análise com contagens. NUNCA guarda texto das
  páginas nem a saída do modelo da análise. Assim nenhum texto externo volta a
  um prompt por este caminho (o texto externo só vai ao modelo pelo `analisar`).
- O caso vale só até a próxima mensagem que vá ao modelo de conversa: o
  `Nucleo` o apaga ali, para um "qual a conclusão?" muito depois não ser
  desviado para uma pesquisa antiga.
- Só uma consulta que deu certo substitui o caso, além das falhas da pesquisa
  web (que sabem o motivo). `ler`, `wikipedia` e `artigos` recusados ou com erro
  não mexem no caso, porque a `ultima_fonte` também não muda.
- O registro fica só na memória do programa: não vai a disco, memória de
  conversa, fatos, modelo nem nuvem.
- A resposta a um pedido de conclusão é texto FIXO montado aqui. Só quem
  analisa fontes é o `analisar`, com os filtros da T21.

Este arquivo importa só a biblioteca padrão.
"""

import re
import unicodedata
import uuid
from dataclasses import dataclass, field, replace
from urllib.parse import urlsplit

SITUACAO_OK = "ok"
SITUACAO_IRRELEVANTE = "irrelevante"
SITUACAO_FALHOU = "falhou"

ANALISE_NENHUMA = "nenhuma"
ANALISE_FEITA = "feita"
ANALISE_BLOQUEADA = "bloqueada"

MAX_DOMINIOS = 5
# Tipos de fonte que o `analisar` aceita hoje (main._preparar_fontes_e_pergunta).
TIPOS_ANALISAVEIS = frozenset({"pesquisar", "wikipedia"})

_NOMES_TIPO = {
    "pesquisar": "pesquisa web",
    "wikipedia": "consulta à Wikipédia",
    "artigos": "busca de artigos",
    "ler": "leitura de página",
    "sintese": "síntese",
}


@dataclass(frozen=True)
class Caso:
    """O último caso de fonte externa da sessão (só metadados)."""

    tipo: str
    consulta: str
    situacao: str
    motivo: str = ""
    dominios: tuple = ()
    fonte_sha: str = ""  # SHA-256 da `ultima_fonte` criada por este caso (se ok)
    analise: str = ANALISE_NENHUMA
    afirmacoes: int = 0
    hipoteses: int = 0
    caso_id: str = field(default_factory=lambda: str(uuid.uuid4()))


def com_analise(caso, situacao, afirmacoes=0, hipoteses=0):
    """Novo `Caso` igual ao anterior, com a situação da análise atualizada."""
    return replace(
        caso, analise=situacao,
        afirmacoes=max(0, int(afirmacoes)), hipoteses=max(0, int(hipoteses)),
    )


def dominios_das_fontes(fontes):
    """Domínios (sem repetição, no máximo 5) de uma lista de dicts com `url`."""
    dominios = []
    if not isinstance(fontes, (list, tuple)):
        return ()
    for fonte in fontes:
        url = fonte.get("url") if isinstance(fonte, dict) else None
        if not isinstance(url, str):
            continue
        try:
            dominio = (urlsplit(url).hostname or "").lower()
        except ValueError:
            continue
        if dominio and dominio.isprintable() and dominio not in dominios:
            dominios.append(dominio)
        if len(dominios) >= MAX_DOMINIOS:
            break
    return tuple(dominios)


def _normalizar(texto):
    if not isinstance(texto, str):
        return ""
    decomposto = unicodedata.normalize("NFD", texto.lower())
    sem_acento = "".join(c for c in decomposto if unicodedata.category(c) != "Mn")
    return " ".join(re.sub(r"[^\w\s]", " ", sem_acento).split())


# ------------------------------------------------------------
# Contagem dos itens da análise (formato fixo da T21)
# ------------------------------------------------------------

# Veredito que só o PROGRAMA escreve (compreensao.conferir_trechos); o filtro de
# saída tira o símbolo ✓ do texto do modelo, então o modelo não consegue forjá-lo.
VEREDITO_CONFERIDO = "✓ trecho encontrado"
_PARTE_AFIRMA = 0
_PARTE_HIPOTESE = 1


def contar_itens_conferidos(linhas, vereditos, indice_da_parte):
    """(afirmações, hipóteses) com trecho CONFERIDO na saída do `analisar`.

    `linhas` e `vereditos` são os mesmos que a tela mostra (`filtrar_saida` e
    `conferir_linhas`). `indice_da_parte(linha)` diz se a linha abre uma parte
    (0 = A FONTE AFIRMA, 1 = HIPÓTESE, 2 = NÃO DIZ, 3 = TRECHOS) e vem do
    `compreensao.py`, a única regra do formato. Um item só conta se o programa
    achou o trecho na fonte (✓): "- nada", recusa, selo removido e item sem
    trecho ficam de fora. Só números saem daqui; o texto não é guardado.
    """
    if not isinstance(linhas, (list, tuple)) or not isinstance(vereditos, (list, tuple)):
        return 0, 0
    afirmacoes = hipoteses = 0
    parte = None
    for linha, da_linha in zip(linhas, vereditos):
        if not isinstance(linha, str):
            continue
        indice = indice_da_parte(linha)
        if indice is not None:
            parte = indice
        conferido = isinstance(da_linha, (list, tuple)) and any(
            isinstance(v, str) and VEREDITO_CONFERIDO in v for v in da_linha
        )
        if not conferido:
            continue
        if parte == _PARTE_AFIRMA:
            afirmacoes += 1
        elif parte == _PARTE_HIPOTESE:
            hipoteses += 1
    return afirmacoes, hipoteses


# ------------------------------------------------------------
# Pedido de conclusão sobre o último caso
# ------------------------------------------------------------

_MAX_PALAVRAS_PEDIDO = 10

_CONECTIVOS = r"(?:(?:e|entao|agora|ok|certo|bom|beleza)\s+)*"
_DEPOIS = (
    r"(?:\s+(?:final|sobre\s+isso|disso|da\s+pesquisa|dessa\s+pesquisa|"
    r"desta\s+pesquisa|do\s+resultado|dos\s+resultados|da\s+analise|"
    r"entao|agora|por\s+favor))*"
)
_PADRAO_CONCLUSAO = re.compile(
    _CONECTIVOS
    + r"(?:(?:me\s+)?(?:diga|de|da|fale|mostre|apresente|escreva|tire|"
    r"qual(?:\s+(?:e|seria|foi))?|e\s+a|chegue\s+a)\s+)?"
    r"(?:a\s+|uma\s+)?(?:sua\s+|tua\s+)?"
    r"conclus(?:ao|oes)" + _DEPOIS
)
# "e então?", "e aí?", "e agora?", "e daí?": sempre com o "e" na frente
# ("aí" ou "então" sozinhos são comuns demais para desviar).
_PADRAO_E_ENTAO = re.compile(r"e\s+(?:entao|ai|agora|dai)(?:\s+o\s+que\s+concluiu)?")
# "conclua", "o que você concluiu?"; "concluí" sozinho (= terminei) não entra.
_PADRAO_CONCLUI = re.compile(
    _CONECTIVOS
    + r"(?:conclua|(?:o\s+que\s+)(?:voce\s+)?(?:conclui|concluiu)|voce\s+concluiu)"
    + _DEPOIS
)
_PADRAO_RESUMA = re.compile(
    _CONECTIVOS
    + r"resum(?:a|e)(?:\s+(?:isso|a\s+pesquisa|o\s+resultado|os\s+resultados|"
    r"as\s+fontes))?"
)


def eh_pedido_de_conclusao(texto):
    """True para frases curtas que pedem a conclusão do último caso.

    Exemplos: "Agora diga a sua conclusão.", "Qual a sua conclusão?",
    "E então?", "O que você concluiu?", "Resuma a pesquisa".
    "Qual a conclusão de Darwin sobre a evolução?" NÃO é: tem assunto próprio.
    """
    normal = _normalizar(texto)
    if not normal or len(normal.split()) > _MAX_PALAVRAS_PEDIDO:
        return False
    return any(
        padrao.fullmatch(normal)
        for padrao in (_PADRAO_CONCLUSAO, _PADRAO_E_ENTAO, _PADRAO_CONCLUI, _PADRAO_RESUMA)
    )


_MODELO_MAIOR = "gemma4:31b no Ollama Cloud, com confirmação"

_FECHO = (
    "(Se a sua mensagem não era sobre isso, escreva a pergunta completa.)"
)


def resposta_para_conclusao(caso):
    """Texto fixo que responde a um pedido de conclusão sobre `caso`."""
    nome = _NOMES_TIPO.get(caso.tipo, "consulta")
    consulta = f" (consulta «{caso.consulta}»)" if caso.consulta else ""
    motivo = f": {caso.motivo}" if caso.motivo else ""

    if caso.tipo == "sintese" and caso.analise == ANALISE_FEITA and not caso.hipoteses:
        # Revisão de 24/10: a 2ª chamada falhou, foi recusada ou não houve fato.
        corpo = (
            f"A base é a síntese mostrada acima ({caso.consulta}): {caso.afirmacoes} "
            "fato(s) com trecho conferido (✓) e NENHUM cenário. Sem cenários, não há "
            "hipótese para acompanhar e eu não concluo nada. O ✓ prova só que o trecho "
            "existe na fonte."
        )
        return f"{corpo}\n{_FECHO}"
    if caso.tipo == "sintese" and caso.analise == ANALISE_FEITA:
        corpo = (
            f"A base é a síntese mostrada acima ({caso.consulta}): "
            f"{caso.afirmacoes} fato(s) com trecho conferido (✓) e {caso.hipoteses} "
            "cenário(s), cada um com objeção, indicador e incerteza declarada. Não há "
            "conclusão única: os cenários são hipóteses; acompanhe os indicadores. "
            "O ✓ prova só que o trecho existe na fonte."
        )
        return f"{corpo}\n{_FECHO}"
    if caso.situacao == SITUACAO_FALHOU:
        corpo = (
            f"Não há conclusão. A última {nome}{consulta} falhou{motivo}. "
            "Sem evidência, não concluo nada. Tente de novo ou reformule."
        )
    elif caso.situacao == SITUACAO_IRRELEVANTE:
        corpo = (
            f"Não há conclusão. A última {nome}{consulta} não trouxe material "
            f"relevante{motivo}. Sem evidência, não concluo nada. Reformule a "
            "consulta (um tema só, com termos específicos)."
        )
    elif caso.analise == ANALISE_NENHUMA and caso.tipo not in TIPOS_ANALISAVEIS:
        corpo = (
            f"Não há conclusão. A última {nome}{consulta} só foi mostrada na tela: "
            "o `analisar` ainda não aceita esse tipo de fonte (só pesquisa web e "
            "Wikipédia), e eu não tiro conclusão de texto que não analisei."
        )
    elif caso.analise == ANALISE_NENHUMA:
        fontes = (
            f" de {', '.join(caso.dominios)}" if caso.dominios else ""
        )
        corpo = (
            f"A última {nome}{consulta} trouxe fontes{fontes}, mas elas ainda "
            "não foram analisadas, e eu não tiro conclusão de páginas que não "
            "analisei. Digite `analisar` (modelo local) ou `analisar nuvem` "
            f"({_MODELO_MAIOR}) para ver o que as fontes afirmam e o que é hipótese."
        )
    elif caso.analise == ANALISE_BLOQUEADA:
        corpo = (
            f"Não há conclusão. A análise da última {nome}{consulta} não foi "
            "mostrada (bloqueada por segurança ou resposta cortada), então não "
            "há base para concluir. Tente `analisar` de novo."
        )
    elif caso.afirmacoes == 0 and caso.hipoteses == 0:
        corpo = (
            f"Não há conclusão. A análise da última {nome}{consulta} não trouxe "
            "nenhuma afirmação nem hipótese com trecho conferido (✓) na fonte. "
            "Isso costuma indicar fonte fora do tema ou modelo pequeno demais. "
            f"Reformule a consulta ou use `analisar nuvem` ({_MODELO_MAIOR})."
        )
    else:
        corpo = (
            f"A base disponível é a análise mostrada acima da última {nome}"
            f"{consulta}: {caso.afirmacoes} afirmação(ões) e {caso.hipoteses} "
            "hipótese(s) com trecho conferido (✓). O ✓ prova só que o trecho "
            "existe na fonte; dizer se é afirmação ou hipótese é escolha do "
            "modelo e pode estar errado. O `analisar` classifica trechos, não "
            "escreve conclusão, e o chat não recebe o texto das fontes: por isso "
            "não há conclusão além dessa base. Para conferir a classificação com "
            f"um modelo maior, use `analisar nuvem` ({_MODELO_MAIOR})."
        )
    return f"{corpo}\n{_FECHO}"
