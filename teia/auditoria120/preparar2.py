"""Segundo candidato: acrescenta as mensagens do Flavio ao Gemini. Nada daqui vai para o repositório.

Uso: python3 -B preparar2.py PASTA_DOS_5_ARQUIVOS A_minha_atividade.html SAIDA.json
As 787 frases do primeiro candidato viram treino. A prova sai só das mensagens novas.
"""

import hashlib
import html
import json
import re
import sys

import preparar as P

# Fala de outras pessoas gravada por engano, textos colados, treino de inglês, fórmulas soltas e um endereço.
FORA = {
    103, 104, 115, 130, 260, 373, 391, 440, 573, 655, 660, 681, 716, 730, 744, 815, 837, 838, 861, 870, 871, 872, 873,
    874, 877, 878, 879, 880, 882, 884, 936, 937, 943, 985, 1020, 1068, 1208, 1215, 1216, 1260, 1264, 1268, 1269, 1277,
    1306, 1308, 1322, 1345, 1357, 1358, 1359, 1433, 1434, 1451, 1623}
MARCA = re.compile(r"(?:\s*(?:\d+ generated (?:image|file)s?\.|Audio included\.))+\s*$")
DATA = re.compile(r"<br>\d{2}/\d{2}/\d{4}, \d{2}:\d{2}:\d{2}")


def mensagens(pagina):
    """Só o que ele escreveu: o texto entre "Prompted" e a data. A resposta do Gemini vem depois e fica de fora."""
    blocos = re.findall(r'mdl-typography--body-1">Prompted\s(.*?)</div>', pagina.replace("\xa0", " "), re.S)
    for i, bloco in enumerate(reversed(blocos), 1):
        data = DATA.search(bloco)
        if data:
            texto = re.sub(r"<[^>]+>", " ", bloco[:data.start()].replace("<br>", "\n"))
            yield "i%d" % i, html.unescape(texto)


def limpar(texto):
    texto = MARCA.sub("", texto)
    # Quebra de linha dupla ou "Attached" indicam texto colado ou lista de anexos do Google.
    if re.search(r"^\s*(Attached|- )", texto, re.M) or texto.strip().count("\n") > 2 or "http" in texto.lower():
        return ""
    return P.limpar(texto)


def preparar(pasta, pagina):
    antigas, _ = P.preparar(pasta)
    vistas = {P.simples(f["texto"]) for f in antigas}
    abre = {" ".join(P.simples(f["texto"]).split()[:4]) for f in antigas}
    saida, fora = [dict(f, parte="treino") for f in antigas], 0
    for codigo, bruto in mensagens(pagina):
        texto = limpar(bruto)
        chave = P.simples(texto)
        if int(codigo[1:]) in FORA or not texto or chave in vistas:
            fora += 1
            continue
        vistas.add(chave)
        inicio = " ".join(chave.split()[:4])
        sorteio = int(hashlib.sha256(("v120b" + inicio).encode()).hexdigest(), 16) % 100
        prova = sorteio < 50 and inicio not in abre
        saida.append({"codigo": codigo, "texto": texto, "parte": "prova" if prova else "treino"})
    return saida, fora


if __name__ == "__main__":
    with open(sys.argv[2], encoding="utf-8") as arquivo:
        frases, fora = preparar(sys.argv[1], arquivo.read())
    with open(sys.argv[3], "w", encoding="utf-8") as arquivo:
        json.dump(frases, arquivo, ensure_ascii=False)
    novas = [f for f in frases if f["codigo"][0] == "i"]
    print(len(novas), "novas;", fora, "fora;", sum(f["parte"] == "prova" for f in novas), "na prova")
