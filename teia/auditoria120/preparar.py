"""Junta as frases do Flavio, tira o que não é dele e separa a prova. Nada daqui vai para o repositório.

Uso: python3 -B preparar.py PASTA_COM_OS_ARQUIVOS SAIDA.json
Cada frase ganha um código (origem e linha). Só os códigos e os rótulos ficam no repositório.
"""

import glob
import hashlib
import json
import re
import sys
import unicodedata

# Mensagens copiadas do suporte do Instagram: não foram escritas pelo Flavio.
COLADAS = {25, 26, 33, 34, 35, 36}
MAIOR = 300


def simples(texto):
    plano = unicodedata.normalize("NFD", texto.lower())
    return " ".join(re.findall(r"[a-z0-9]+", "".join(c for c in plano if not unicodedata.combining(c))))


def ler(pasta):
    def linhas(fim):
        with open(glob.glob(glob.escape(pasta) + "/*" + fim)[0], encoding="utf-8") as arquivo:
            return arquivo.read().splitlines()

    for i, linha in enumerate(linhas("Perguntas.jsonl"), 1):
        yield "g%d" % i, json.loads(linha)["content"]
    for linha in linhas("para-teia.jsonl"):
        dado = json.loads(linha)
        if int(dado["id"]) not in COLADAS:
            yield "m%d" % int(dado["id"]), dado["texto"]
    for i, linha in enumerate(linhas("frases-flavio.txt"), 1):
        yield "f%d" % i, linha


def limpar(texto):
    texto = re.sub(r"\[anexo:[^\]]*\]", " ", texto)
    if re.search(r"https?://|@\w", texto):
        return ""
    texto = " ".join(texto.split())
    return texto if simples(texto) and len(texto) <= MAIOR else ""


def preparar(pasta):
    vistas, saida, fora = set(), [], 0
    for codigo, bruto in ler(pasta):
        texto = limpar(bruto)
        chave = simples(texto)
        if not texto or chave in vistas:
            fora += 1
            continue
        vistas.add(chave)
        # A divisão depende só das quatro primeiras palavras: frases quase iguais ficam do mesmo lado.
        inicio = " ".join(chave.split()[:4])
        sorteio = int(hashlib.sha256(("v120" + inicio).encode()).hexdigest(), 16) % 100
        saida.append({"codigo": codigo, "texto": texto, "parte": "prova" if sorteio < 30 else "treino"})
    return saida, fora


if __name__ == "__main__":
    frases, fora = preparar(sys.argv[1])
    with open(sys.argv[2], "w", encoding="utf-8") as arquivo:
        json.dump(frases, arquivo, ensure_ascii=False)
    print(len(frases), "frases;", fora, "fora;", sum(f["parte"] == "prova" for f in frases), "na prova")
