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
ou o endereço dele contém pelo menos metade dessas raízes (ou pelo menos 2
delas, para consultas longas). A pesquisa só passa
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
    "atual", "atuais", "atualmente", "hoje", "agora", "recente", "recentes",
    "ultimo", "ultima", "noticia", "noticias",
    # palavras de pergunta e de instrução (medição de 23/10, caso B4: "me diga a
    # fonte utilizada" entrava na conta e barrava resultado útil)
    "quem", "onde", "quando", "porque", "diga", "dizer", "mim", "fonte", "fontes",
    "utilizada", "utilizadas", "usada", "usadas", "informe", "mostre", "explique",
    "cite", "liste", "favor",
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

MINIMO_PALAVRAS = 0.5  # fração das raízes que o resultado precisa conter...
MINIMO_GRUPOS = 2  # ...ou pelo menos 2 palavras importantes (consulta longa)
MINIMO_RESULTADOS = 2  # quantos resultados relevantes a pesquisa precisa ter


def _normalizar(texto):
    """Minúsculas e sem acentos."""
    if not isinstance(texto, str):
        return ""
    decomposto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in decomposto if unicodedata.category(c) != "Mn")


def _palavras(texto):
    return re.findall(r"[a-z0-9]+", _normalizar(texto))


def _palavras_e_grupos(consulta):
    """[(palavra da consulta, grupo de raízes)], sem repetir raiz."""
    saida = []
    vistos = set()
    for palavra in _palavras(consulta):
        if len(palavra) < 3 or palavra in _PARADAS:
            continue
        raiz = palavra[:5]
        if raiz in vistos:
            continue
        vistos.add(raiz)
        saida.append((palavra, (raiz,) + _EQUIVALENTES.get(raiz, ())))
    return saida


def palavras_chave(consulta):
    """Lista de grupos de raízes: cada grupo é uma palavra importante da consulta.

    Um resultado acerta o grupo se contiver QUALQUER raiz dele. Exemplo:
    "política do Brasil" -> [("polit",), ("brasi", "brazi")].
    """
    return [grupo for _, grupo in _palavras_e_grupos(consulta)]


def _acerta(grupo, palavras):
    return any(p.startswith(raiz) for raiz in grupo for p in palavras)


def _acertos(grupos, palavras):
    """Quantos grupos aparecem nas palavras (início de palavra)."""
    return sum(1 for grupo in grupos if _acerta(grupo, palavras))


def _campo(resultado, *nomes):
    for nome in nomes:
        valor = resultado.get(nome)
        if isinstance(valor, str) and valor:
            return valor
    return ""


def _eh_relevante(nota, quantos, minimo):
    """Relevante: cobre metade das palavras importantes OU pelo menos 2 delas."""
    return nota >= minimo or quantos >= MINIMO_GRUPOS


def resultados_relevantes(consulta, resultados, minimo=MINIMO_PALAVRAS):
    """Linha 19b: [True/False] por resultado, com a mesma regra de `avaliar_resultados`.

    Consulta sem palavras importantes: nada a conferir, todos contam como relevantes.
    """
    grupos = palavras_chave(consulta)
    lista = resultados if isinstance(resultados, list) else []
    if not grupos:
        return [True] * len(lista)
    marcas = []
    for resultado in lista:
        if not isinstance(resultado, dict):
            marcas.append(False)
            continue
        palavras = _palavras(" ".join((
            _campo(resultado, "titulo", "title"),
            _campo(resultado, "texto", "content"),
            _campo(resultado, "url"),
        )))
        quantos = _acertos(grupos, palavras)
        marcas.append(_eh_relevante(round(quantos / len(grupos), 2), quantos, minimo))
    return marcas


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
    acertos = []
    palavras_por_resultado = []
    for resultado in lista:
        texto = " ".join((
            _campo(resultado, "titulo", "title"),
            _campo(resultado, "texto", "content"),
            _campo(resultado, "url"),
        ))
        palavras = _palavras(texto)
        quantos = _acertos(grupos, palavras)
        acertos.append(quantos)
        notas.append(round(quantos / len(grupos), 2))
        palavras_por_resultado.append(palavras)
    # Tarefa D: palavras da consulta que NENHUM resultado cobre (ex.: "mundo"
    # quando todas as fontes falam só do Brasil). Só observação, não reprova.
    sem_cobertura = [
        palavra
        for palavra, grupo in _palavras_e_grupos(consulta)
        if not any(_acerta(grupo, palavras) for palavras in palavras_por_resultado)
    ]

    relevantes = sum(
        1 for nota, quantos in zip(notas, acertos) if _eh_relevante(nota, quantos, minimo)
    )
    necessarios = min(MINIMO_RESULTADOS, len(lista))
    ok = relevantes >= necessarios
    detalhes = {
        "chaves": chaves, "notas": notas,
        "relevantes": relevantes, "total": len(lista),
        "sem_cobertura": sem_cobertura,
    }
    if not ok:
        detalhes["motivo"] = (
            f"só {relevantes} de {len(lista)} resultados têm relação com a consulta"
        )
    return ok, detalhes


# ------------------------------------------------------------
# Mesmos números (linha 19b, 26/10): o mesmo estudo contado por sites diferentes
# ------------------------------------------------------------
# O texto de um estudo muda de site para site; os números dele ficam iguais. Contam
# as porcentagens e os números de 3 dígitos ou mais que não são ano (1900-2099).
_NUMERO = re.compile(r"(?<![\w.,])(\d+(?:[.,]\d+)*)(\s*%)?")
MINIMO_NUMEROS_REPETIDOS = 2  # dois trechos "repetem os mesmos números" a partir daqui


def numeros_marcantes(texto):
    """{chave: grafia original} dos números que identificam um dado.

    A chave troca a vírgula por ponto ("79,6%" e "79.6%" são o mesmo número).
    Heurística: não sabe se dois números iguais vêm do mesmo estudo.
    """
    numeros = {}
    if not isinstance(texto, str):
        return numeros
    for achado in _NUMERO.finditer(texto):
        numero, porcento = achado.group(1), achado.group(2)
        digitos = re.sub(r"\D", "", numero)
        if not porcento:
            if len(digitos) < 3:
                continue
            if numero.isdigit() and len(numero) == 4 and 1900 <= int(numero) <= 2099:
                continue  # ano
        chave = numero.replace(",", ".") + ("%" if porcento else "")
        numeros.setdefault(chave, achado.group(0))
    return numeros


def numeros_em_comum(numeros_a, numeros_b):
    """As chaves comuns aos dois conjuntos, se forem pelo menos MINIMO_NUMEROS_REPETIDOS."""
    comuns = [chave for chave in numeros_a if chave in numeros_b]
    return comuns if len(comuns) >= MINIMO_NUMEROS_REPETIDOS else []
