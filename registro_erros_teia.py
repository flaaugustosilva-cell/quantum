"""Perguntas de aula que a TEIA errou ou não soube, anotadas só no PC, para ela melhorar.

- Nasce sem escolha: na primeira vez, o QUANTUM pergunta na conversa; só grava depois de "pode anotar".
- Só entra a pergunta digitada pelo Flavio, com a hora, o motivo e o título do trecho que a TEIA mostrou. Nunca
  a resposta do modelo, o histórico ou outra frase. Vale o mesmo filtro dos pedidos (`registro_pedidos.pode_guardar`),
  que barra também temas sensíveis: por causa de "crença", perguntas de aula com essa palavra ficam de fora.
- Fica em `dados/`, fora do Git; nada é enviado e nenhum modelo lê o arquivo. Ver: `teia erros`; apagar:
  `teia erros apagar tudo`.
- Se ele escolher na lista qual trecho era o certo, entra também o título desse trecho ("certa"): a mesma pergunta passa a
  receber esse trecho. É uma lista de correções, não um treino: não muda como ela responde às outras perguntas.
- O efeito é imediato: a TEIA não repete a resposta que ele disse estar errada (ela oferece outras ou a pergunta vai para o modelo).

Um JSON por linha: {"v": 1, "quando": "...", "texto": "...", "motivo": "errou", "mostrou": "Ceticismo"}.
A linha com "guardar" e sem "texto" diz a escolha dele (vale a última).
"""

import re

import registro_pedidos as rp
from caminhos_dados import caminho_dados
from limpeza_texto import limpar_linha
from privacidade import sem_acentos_minusculo

# O nome segue o padrão `quantum_casos*`, já coberto pelo .gitignore e pela R3 da auditoria.
ARQUIVO_ERROS = caminho_dados("quantum_casos_aulas.jsonl")
ERROU = "errou"
NAO_SOUBE = "não soube"


def igual(texto):
    """A pergunta sem diferença de maiúsculas, acentos, espaços e pontuação."""
    return " ".join(re.findall(r"\w+", sem_acentos_minusculo(texto))) or texto.strip()


def escolha():
    """True, False ou None (ele ainda não escolheu)."""
    for registro in reversed(rp._linhas(ARQUIVO_ERROS)):
        if "texto" not in registro and isinstance(registro.get("guardar"), bool):
            return registro["guardar"]
    return None


def escolha_valida():
    """Como `escolha`, mas a última linha cortada vira False: ela podia ser um "desligar"."""
    return False if rp._fim_cortado(ARQUIVO_ERROS) else escolha()


def escolher(ligado):
    return rp._gravar([{"v": 1, "quando": rp._agora(), "guardar": bool(ligado)}], arquivo=ARQUIVO_ERROS)


def pode_anotar():
    """Vale a escolha gravada; ela é lida de novo a cada pergunta, porque outra janela pode ter desligado."""
    return escolha_valida() is True


def anotar(texto, motivo, mostrou, fatos, certa=""):
    if not pode_anotar():
        return rp.DESLIGADO
    if not rp.pode_guardar(texto, fatos):
        return rp.FORA
    if any(igual(t) == igual(texto) and m == motivo for t, m in anotados()) and certas().get(igual(texto), "") == certa:
        return rp.GRAVADO  # já estava anotada
    registro = {"v": 1, "quando": rp._agora(), "texto": texto.strip(), "motivo": motivo}
    if mostrou:
        registro["mostrou"] = str(mostrou)[:rp.MAX_TEXTO]
    if certa:
        registro["certa"] = str(certa)[:rp.MAX_TEXTO]
    return rp._gravar([registro], arquivo=ARQUIVO_ERROS)


def anotados():
    """[(pergunta, motivo)], limpos para a tela; a mesma pergunta com o mesmo motivo aparece uma vez."""
    saida = {}
    for r in rp._linhas(ARQUIVO_ERROS, avisar=True):
        if isinstance(r.get("texto"), str):
            motivo = ERROU if r.get("motivo") == ERROU else NAO_SOUBE
            saida.setdefault((igual(r["texto"]), motivo), (limpar_linha(r["texto"], rp.MAX_TEXTO), motivo))
    return list(saida.values())


def certas():
    """{pergunta: título do trecho que ele disse ser o certo}; vale a última correção, e uma queixa nova a desfaz."""
    saida = {}
    for r in rp._linhas(ARQUIVO_ERROS, avisar=True):
        if isinstance(r.get("texto"), str):
            saida.pop(igual(r["texto"]), None)
            if isinstance(r.get("certa"), str) and r["certa"]:
                saida[igual(r["texto"])] = r["certa"]
    return saida


def apagar_tudo(ligado):
    """Apaga as perguntas e mantém só a escolha dele (nenhuma, se ele ainda não escolheu)."""
    linhas = [] if ligado is None and escolha_valida() is None else [{"v": 1, "quando": rp._agora(), "guardar": bool(ligado) and pode_anotar()}]
    return rp._gravar(linhas, apagar=True, arquivo=ARQUIVO_ERROS)
