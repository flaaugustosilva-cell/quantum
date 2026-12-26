"""Perguntas de aula que a TEIA errou ou não soube, anotadas só no PC, para ela melhorar.

- Nasce sem escolha: na primeira vez, o QUANTUM pergunta na conversa; só grava depois de "pode anotar".
- Só entra a pergunta digitada pelo Flavio, com a hora, o motivo e o título do trecho que a TEIA mostrou. Nunca
  a resposta do modelo, o histórico ou outra frase. Vale o mesmo filtro dos pedidos (`registro_pedidos.pode_guardar`),
  que barra também temas sensíveis: por causa de "crença", perguntas de aula com essa palavra ficam de fora.
- Fica em `dados/`, fora do Git; nada é enviado e nenhum modelo lê o arquivo. Ver: `teia erros`; apagar:
  `teia erros apagar tudo`.
- O efeito é imediato: a TEIA não repete a resposta que ele disse estar errada (a pergunta vai para o modelo).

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


def escolher(ligado):
    return rp._gravar([{"v": 1, "quando": rp._agora(), "guardar": bool(ligado)}], arquivo=ARQUIVO_ERROS)


def anotar(texto, motivo, mostrou, fatos):
    """Anota uma pergunta. Quem chama confere antes a escolha dele."""
    if not rp.pode_guardar(texto, fatos):
        return rp.FORA
    if any(igual(t) == igual(texto) and m == motivo for t, m in anotados()):
        return rp.GRAVADO  # já estava anotada
    registro = {"v": 1, "quando": rp._agora(), "texto": texto.strip(), "motivo": motivo}
    if mostrou:
        registro["mostrou"] = str(mostrou)[:rp.MAX_TEXTO]
    return rp._gravar([registro], arquivo=ARQUIVO_ERROS)


def anotados():
    """[(pergunta, motivo)], limpos para a tela."""
    return [(limpar_linha(r["texto"], rp.MAX_TEXTO), ERROU if r.get("motivo") == ERROU else NAO_SOUBE)
            for r in rp._linhas(ARQUIVO_ERROS) if isinstance(r.get("texto"), str)]


def apagar_tudo(ligado):
    """Apaga as perguntas e mantém só a escolha dele (nenhuma, se ele ainda não escolheu)."""
    linhas = [] if ligado is None else [{"v": 1, "quando": rp._agora(), "guardar": bool(ligado)}]
    return rp._gravar(linhas, apagar=True, arquivo=ARQUIVO_ERROS)
