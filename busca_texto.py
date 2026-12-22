"""Item 18: ordenar textos pelo quanto combinam com as palavras de uma busca.

Módulo puro: recebe texto e devolve números e trechos. Não abre arquivo, não usa rede,
modelo nem relógio, e não guarda nada entre uma busca e outra. Quem lê a pasta
`biblioteca/` é o `biblioteca.py`, com as travas de lá. Desenho e medidas:
`docs/item18_busca_biblioteca.md`.

Limite honesto: compara palavras, não significados. "cadeia alimentar" não acha
"redes tróficas".
"""

import math
import re
import unicodedata

# Constantes comuns do BM25 (D4). O bônus vale por palavra achada no nome do arquivo.
K1 = 1.2
B = 0.75
BONUS_NOME = 1.0

TAMANHO_TRECHO = 200
_ANTES_DA_PALAVRA = 40
# Teto do dicionário de formas: um arquivo só de números não pode encher a memória.
MAX_FORMAS = 20_000

_PADRAO_PALAVRA = re.compile(r"[^\W_]+")

# Palavras de ligação: não dizem sobre O QUE se procura (já sem acento).
_LIGACAO = frozenset(
    "a o e as os de da do das dos em no na nos nas um uma uns umas para por pelo pela "
    "com sem sobre que como qual quais quando onde se ao aos ou mais menos muito seu sua "
    "seus suas entre ate ser foi sao esta este essa esse isso eu me nao tem ter".split()
)

# Palavras cuja forma as regras de plural estragariam.
_ESPECIAIS = {
    "maes": "mae", "pais": "pais", "virus": "virus", "lapis": "lapis", "atlas": "atlas",
    "onibus": "onibus", "cosmos": "cosmos", "caos": "caos", "humus": "humus",
}
_PLURAIS = (
    ("oes", "ao"), ("aes", "ao"), ("ais", "al"), ("ois", "ol"), ("uis", "ul"),
    ("ens", "em"), ("res", "r"), ("zes", "z"), ("ns", "m"),
)


def _sem_acento(texto):
    base = unicodedata.normalize("NFD", texto.casefold())
    return "".join(c for c in base if unicodedata.category(c) != "Mn")


def forma(palavra):
    """Uma forma só para singular e plural, masculino e feminino.

    `vulcão` e `vulcões` dão o mesmo resultado; `fotossíntese` e `fotosfera`, não.
    """
    p = _sem_acento(palavra)
    if p in _ESPECIAIS:
        return _ESPECIAIS[p]
    if len(p) <= 3 or not p.isalpha():
        return p
    if len(p) > 4 and p.endswith("eis"):  # fósseis, papéis
        return p[:-3] + "l"
    if len(p) > 4 and p.endswith(("el", "il")):  # papel, fóssil
        return p[:-2] + "l"
    for fim, troca in _PLURAIS:
        if p.endswith(fim) and len(p) - len(fim) >= 2:
            p = p[:-len(fim)] + troca
            break
    else:
        if p.endswith("s") and not p.endswith("ss"):
            p = p[:-1]
    if (len(p) > 3 and p.endswith("e")) or (len(p) > 4 and p.endswith(("a", "o"))):
        p = p[:-1]
    return p


def _termo(palavra):
    """A forma da palavra, ou "" se ela não ajuda a achar o assunto."""
    simples = _sem_acento(palavra)
    if simples in _LIGACAO or (len(simples) < 2 and not simples.isdigit()):
        return ""
    return forma(palavra)


def termos(texto):
    """Os termos do texto, na ordem, sem repetir (acento separado da letra também vale)."""
    texto = unicodedata.normalize("NFKC", texto)
    achados = (_termo(m.group()) for m in _PADRAO_PALAVRA.finditer(texto))
    return list(dict.fromkeys(t for t in achados if t))


def _trecho(texto, posicoes):
    """Até 200 caracteres, no ponto com mais palavras diferentes da busca.

    `posicoes`: (início, fim, termo) de cada palavra achada, em ordem."""
    melhor, mais = posicoes[0][0], 0
    alcance = TAMANHO_TRECHO - _ANTES_DA_PALAVRA
    primeiro = 0
    for ultimo, (_, fim, _) in enumerate(posicoes):
        while primeiro < ultimo and fim - posicoes[primeiro][0] >= alcance:
            primeiro += 1
        diferentes = len({t for _, _, t in posicoes[max(primeiro, ultimo - 50):ultimo + 1]})
        if diferentes > mais:
            melhor, mais = posicoes[primeiro][0], diferentes
    inicio = max(0, melhor - _ANTES_DA_PALAVRA)
    while 0 < inicio < melhor and not texto[inicio - 1].isspace():
        inicio += 1
    fim = min(len(texto), inicio + TAMANHO_TRECHO)
    if fim < len(texto):
        corte = max(texto.rfind(" ", melhor, fim), texto.rfind("\n", melhor, fim))
        fim = corte if corte > melhor else fim
    meio = " ".join(texto[inicio:fim].split())
    return ("…" if inicio else "") + meio + ("…" if fim < len(texto) else "")


def resumir_parte(texto, procurados, formas):
    """(quantas palavras a parte tem, {termo: vezes}, trecho ou "").

    `formas` é um dicionário da própria busca, para não refazer a conta de cada palavra.
    """
    total, contagem, posicoes = 0, {}, []
    for achado in _PADRAO_PALAVRA.finditer(texto):
        palavra = achado.group()
        termo = formas.get(palavra)
        if termo is None:
            if len(formas) >= MAX_FORMAS:
                formas.clear()
            termo = formas[palavra] = _termo(palavra)
        if not termo:
            continue
        total += 1
        if termo in procurados:
            contagem[termo] = contagem.get(termo, 0) + 1
            posicoes.append((achado.start(), achado.end(), termo))
    return total, contagem, _trecho(texto, posicoes) if posicoes else ""


def ordenar(partes, procurados):
    """A melhor parte de cada arquivo, da maior nota para a menor.

    `partes`: lista de (nome, número da parte, palavras, contagem, trecho). Devolve
    [(nome, número da parte, trecho)]. No empate vale a ordem alfabética do nome, para a
    mesma busca dar sempre a mesma lista.
    """
    if not partes:
        return []
    media = sum(palavras for _, _, palavras, _, _ in partes) / len(partes) or 1
    peso = {}
    for termo in procurados:
        com_termo = sum(1 for parte in partes if termo in parte[3])
        peso[termo] = math.log(1 + (len(partes) - com_termo + 0.5) / (com_termo + 0.5))
    no_nome = {nome: set(termos(nome.rsplit(".", 1)[0])) for nome in {parte[0] for parte in partes}}
    melhores = {}
    for nome, numero, palavras, contagem, trecho in partes:
        nota = BONUS_NOME * sum(1 for termo in procurados if termo in no_nome[nome])
        for termo, vezes in contagem.items():
            ajuste = K1 * (1 - B + B * palavras / media)
            nota += peso[termo] * vezes * (K1 + 1) / (vezes + ajuste)
        if nota > 0 and (nome not in melhores or nota > melhores[nome][0]):
            melhores[nome] = (nota, numero, trecho)
    ordem = sorted(melhores.items(), key=lambda item: (-item[1][0], item[0].casefold(), item[0]))
    return [(nome, numero, trecho) for nome, (_, numero, trecho) in ordem]
