"""Portão de relevância da pesquisa web: os resultados têm a ver com a consulta?

Etapa do ciclo: verificar. Nível de autonomia: diagnóstico (só confere e avisa;
não executa nem altera nada).

Por que existe: em 23/10/2026 a Tavily devolveu páginas sobre Facebook para uma
consulta sobre política, e o QUANTUM seguiu em frente: analisou o lixo e ainda
chegou a uma "conclusão". Este módulo é a condição de parada: se os resultados
não têm relação com a consulta, o fluxo para antes de analisar.

Como funciona (regra fixa, sem modelo e sem rede): da consulta saem as palavras
importantes (sem palavras de ligação nem pedidos como "pesquisar"); cada uma
vira uma raiz de 5 letras; um resultado é "relevante" quando o título, o texto
ou o endereço dele contém pelo menos metade dessas raízes. A pesquisa só passa
se pelo menos 2 resultados forem relevantes (ou todos, se vieram menos de 2).

Limite honesto: a checagem é lexical. Ela pega lixo óbvio, como o do log, mas
não detecta uma página "do assunto, porém ruim". Isso continua com o rótulo
"não verificado" que a tela já mostra.

Este arquivo importa só a biblioteca padrão.
"""

import re
import unicodedata

# Palavras de ligação e pedidos de busca: não dizem sobre o QUE se procura.
_PARADAS = frozenset({
    # português
    "de", "da", "do", "das", "dos", "em", "no", "na", "nos", "nas", "um", "uma",
    "uns", "umas", "para", "por", "com", "sem", "sobre", "que", "como", "qual",
    "quais", "entre", "ate", "aos", "ser", "foi", "sao", "esta", "este", "essa",
    "esse", "isso", "mais", "menos", "muito", "seu", "sua", "seus", "suas",
    "pesquisar", "pesquise", "pesquisa", "busque", "buscar", "procure",
    "procurar", "consulte", "consultar", "fazer", "faca", "analise", "analisar",
    "atual", "atuais", "hoje", "recente", "recentes", "ultimo", "ultima",
    # inglês
    "the", "of", "and", "in", "on", "for", "to", "with", "about", "what", "how",
    "which", "are", "was", "is", "an", "latest", "current", "recent", "today",
})

# Raiz (5 letras) em português -> raízes equivalentes em inglês, porque a
# Tavily devolve muita página em inglês para uma consulta em português.
_EQUIVALENTES = {
    "brasi": ("brazi",),
    "mundo": ("world", "globa"),
    "cenar": ("scena", "outlo", "lands"),
    "eleic": ("elect",),
}

MINIMO_PALAVRAS = 0.5  # fração das raízes que o resultado precisa conter
MINIMO_RESULTADOS = 2  # quantos resultados relevantes a pesquisa precisa ter


def _normalizar(texto):
    """Minúsculas e sem acentos."""
    if not isinstance(texto, str):
        return ""
    decomposto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in decomposto if unicodedata.category(c) != "Mn")


def _palavras(texto):
    return re.findall(r"[a-z0-9]+", _normalizar(texto))


def palavras_chave(consulta):
    """Lista de grupos de raízes: cada grupo é uma palavra importante da consulta.

    Um resultado acerta o grupo se contiver QUALQUER raiz dele. Exemplo:
    "política do Brasil" -> [("polit",), ("brasi", "brazi")].
    """
    grupos = []
    vistos = set()
    for palavra in _palavras(consulta):
        if len(palavra) < 3 or palavra in _PARADAS:
            continue
        raiz = palavra[:5]
        if raiz in vistos:
            continue
        vistos.add(raiz)
        grupos.append((raiz,) + _EQUIVALENTES.get(raiz, ()))
    return grupos


def _nota(grupos, texto):
    """Fração dos grupos que aparecem no texto (início de palavra)."""
    palavras = _palavras(texto)
    achados = sum(
        1
        for grupo in grupos
        if any(p.startswith(raiz) for raiz in grupo for p in palavras)
    )
    return achados / len(grupos)


def _campo(resultado, *nomes):
    for nome in nomes:
        valor = resultado.get(nome)
        if isinstance(valor, str) and valor:
            return valor
    return ""


def avaliar_resultados(consulta, resultados, minimo=MINIMO_PALAVRAS):
    """Confere se os resultados da busca têm relação com a consulta.

    `resultados`: lista de dicts com título, texto e link. Aceita os nomes do
    QUANTUM (`titulo`, `texto`, `url`) e os da Tavily (`title`, `content`).

    Devolve `(ok, detalhes)`. `ok=False` significa: NÃO analisar e NÃO concluir.
    `detalhes` traz as raízes usadas, a nota de cada resultado e quantos foram
    relevantes (para mostrar na tela e para depurar).
    """
    grupos = palavras_chave(consulta)
    chaves = ["/".join(grupo) for grupo in grupos]
    if not grupos:
        return False, {
            "motivo": "a consulta não tem palavras importantes para conferir",
            "chaves": chaves, "notas": [], "relevantes": 0, "total": 0,
        }
    lista = [r for r in resultados if isinstance(r, dict)] if isinstance(
        resultados, list) else []
    if not lista:
        return False, {
            "motivo": "a pesquisa não trouxe resultados",
            "chaves": chaves, "notas": [], "relevantes": 0, "total": 0,
        }

    notas = []
    for resultado in lista:
        texto = " ".join((
            _campo(resultado, "titulo", "title"),
            _campo(resultado, "texto", "content"),
            _campo(resultado, "url"),
        ))
        notas.append(round(_nota(grupos, texto), 2))

    relevantes = sum(1 for nota in notas if nota >= minimo)
    necessarios = min(MINIMO_RESULTADOS, len(lista))
    ok = relevantes >= necessarios
    detalhes = {
        "chaves": chaves, "notas": notas,
        "relevantes": relevantes, "total": len(lista),
    }
    if not ok:
        detalhes["motivo"] = (
            f"só {relevantes} de {len(lista)} resultados têm relação com a consulta"
        )
    return ok, detalhes
