"""Arruma o texto que o `ler` traz de um PDF (tarefa 11, parte A).

Dois defeitos vistos no teste real da T19c:
- palavra partida na quebra de linha ("fo-" / "toautotróficos");
- cabeçalho da página colado na última palavra ("eletrõesREVISTA DE CIÊNCIA").

Módulo puro: recebe texto e devolve texto. Não abre arquivo, não usa rede, modelo nem
relógio. Nenhuma palavra é apagada: só sai o hífen da quebra, e o cabeçalho colado vai
para uma linha própria. Desenho e medidas: `docs/item11_ler_no_analisar.md`.

Limite honesto: "guarda-" / "chuva" vira "guardachuva" se o resto do texto não usar a
forma com hífen.
"""

import re
import unicodedata
from collections import Counter

MIN_CABECALHO = 12
MAX_CABECALHO = 120
MIN_REPETICOES = 3
# Uma palavra partida em muitas linhas não é palavra: evita juntar um texto inteiro.
MAX_PALAVRA = 60

_HIFENS = "-\u2010"
_LETRA = r"[^\W\d_]"
_PALAVRA = re.compile(rf"{_LETRA}+(?:-{_LETRA}+)*")
# Uma letra sozinha perto do hífen costuma ser fórmula ou nome químico: "x-" / "y".
MIN_PEDACO = 2
_PALAVRA_NO_FIM = re.compile(rf"{_LETRA}+(?:-{_LETRA}+)*\Z")
_HIFEN_INVISIVEL_NO_FIM = re.compile(r"(?<=[^\W\d_])" "\u00ad[ \t]*(?=\r?\n)")
# Letras coladas que o PDF guarda como um símbolo só. Não se usa NFKC no texto todo:
# ele trocaria "10²" por "102".
_LIGADURAS = str.maketrans({
    "\ufb00": "ff", "\ufb01": "fi", "\ufb02": "fl", "\ufb03": "ffi", "\ufb04": "ffl",
})


def marcar_hifen_invisivel(texto):
    """O hífen invisível no fim da linha vira hífen comum, antes de a limpeza apagá-lo."""
    return _HIFEN_INVISIVEL_NO_FIM.sub("-", texto)


def _sem_numeros(texto):
    """O número da página muda; o resto do cabeçalho, não."""
    return re.sub(r"\d+", "#", texto)


def _pontos_colados(linha):
    """Onde uma maiúscula vem colada numa palavra, perto do fim da linha.

    Pede duas minúsculas antes: "mL", "pH", "kWh" e "mRNA" não são cabeçalho colado.
    """
    inicio = max(2, len(linha) - MAX_CABECALHO)
    for i in range(inicio, len(linha) - MIN_CABECALHO + 1):
        if (linha[i].isupper() and linha[i - 1].islower() and linha[i - 2].islower()
                and " " in linha[i:]):
            yield i


def separar_cabecalhos(texto):
    """Põe numa linha própria o cabeçalho repetido que veio colado numa palavra.

    O cabeçalho precisa aparecer também sozinho, ou colado em palavras diferentes: um
    nome como "YouTube Brasil" vem sempre depois do mesmo pedaço e não é separado.
    """
    linhas = texto.split("\n")
    vezes = Counter()
    vizinhos = {}
    for linha in linhas:
        if MIN_CABECALHO <= len(linha) <= MAX_CABECALHO:
            vezes[_sem_numeros(linha)] += 1
            vizinhos.setdefault(_sem_numeros(linha), set()).update(("", "sozinho"))
        for i in _pontos_colados(linha):
            chave = _sem_numeros(linha[i:])
            vezes[chave] += 1
            vizinhos.setdefault(chave, set()).add(linha[:i].rsplit(" ", 1)[-1])
    cabecalhos = {chave for chave, total in vezes.items()
                  if total >= MIN_REPETICOES and len(vizinhos[chave]) >= 2}
    saida = []
    for linha in linhas:
        corte = next((i for i in _pontos_colados(linha)
                      if _sem_numeros(linha[i:]) in cabecalhos), None)
        saida.extend([linha] if corte is None else [linha[:corte], linha[corte:]])
    return "\n".join(saida)


def _palavra_partida(linha, seguinte):
    """(começo, fim da palavra) se a linha termina no meio de uma palavra, ou None."""
    if len(linha) < 2 or linha[-1] not in _HIFENS or not seguinte[:1].islower():
        return None
    bloco = linha[:-1].rsplit(" ", 1)[-1]
    if len(bloco) > MAX_PALAVRA:
        return None
    comeco = _PALAVRA_NO_FIM.search(bloco)
    fim = _PALAVRA.match(seguinte)
    if comeco is None or fim is None:
        return None
    pedacos = comeco.group().rsplit("-", 1)[-1], fim.group().split("-", 1)[0]
    if any(len(p) < MIN_PEDACO or not p.isalpha() for p in pedacos):
        return None
    # Antes da palavra só pode haver abertura ("(", aspas): link e código não mudam.
    if any(c.isalnum() or c in "/@.:_-=&?#\\" for c in bloco[:comeco.start()]):
        return None
    # Depois dela, só pontuação: "site.org", "email@ex.org" e "f(x)" não mudam.
    if any(c.isalnum() or c in "/@_=(\\" for c in seguinte.split(" ", 1)[0][fim.end():]):
        return None
    return comeco.group(), fim.group()


def juntar_palavras(texto):
    """Junta a palavra partida; o hífen fica se o próprio texto usa mais a forma com ele."""
    linhas = texto.split("\n")
    usos = Counter(m.group().casefold() for m in _PALAVRA.finditer(texto.replace("\u2010", "-")))
    saida = [linhas[0]]
    for linha in linhas[1:]:
        partes = _palavra_partida(saida[-1], linha)
        if partes is None:
            saida.append(linha)
            continue
        comeco, fim = (parte.casefold() for parte in partes)
        hifen = "-" if usos[f"{comeco}-{fim}"] > usos[comeco + fim] else ""
        # Só o resto da palavra sobe; as outras palavras ficam na linha delas.
        resto, _, sobra = linha.partition(" ")
        saida[-1] = saida[-1][:-1] + hifen + resto
        if sobra:
            saida.append(sobra)
    return "\n".join(saida)


def arrumar(texto):
    """Texto pronto para a tela, depois da limpeza de segurança do `limpeza_texto.py`."""
    texto = unicodedata.normalize("NFC", texto).translate(_LIGADURAS)
    return juntar_palavras(separar_cabecalhos(texto))
