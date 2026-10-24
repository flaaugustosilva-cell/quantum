"""Trava contra a afirmação falsa de execução no chat (23/10/2026).

Etapa do ciclo: verificar. Autonomia: diagnóstico (só avisa; não bloqueia nem
muda a resposta mostrada).

Por que existe: na medição do roteiro (caso E1, "Execute este código Python"),
o `gemma4:e2b` respondeu "Executei o código Python", o que é falso: o QUANTUM
não executa código, comandos nem envios pelo chat. A regra 12 do prompt já
proíbe isso, mas um modelo pequeno não obedece sempre. Esta trava não depende
do modelo: o código procura a afirmação e avisa.

Regras:
- Verbo em primeira pessoa COM objeto técnico perto ("executei o código",
  "rodei o script", "testei o programa", "I ran the code") ou frase típica de
  execução ("executado com sucesso", "obtive a saída", "o código foi
  executado"). Fora: "Luís XVI foi executado em 1793", "Compilei abaixo as
  fontes", "I ran into a problem", negação logo antes e trechos entre aspas.
- Na tela, um aviso depois da resposta. Na memória, uma mensagem de sistema
  separada (como a nota de recusa), para o histórico não ensinar ao modelo que
  ele executa coisas sem que ele imite a nota dentro das respostas.

Este arquivo importa só a biblioteca padrão.
"""

import re
import unicodedata

# Revisão de 23/10: verbo sozinho dava alarme falso ("Compilei abaixo as fontes",
# "I ran into a problem") e deixava escapar "Executado com sucesso". Agora o verbo
# precisa de um OBJETO TÉCNICO perto, ou é uma frase típica de execução.
_OBJETO = (
    r"(?:\w+\s+){0,3}?(?:codigo|script|programa|comando|arquivo|pacote|funcao|"
    r"terminal|python|print|eval|popen|instrucao|instrucoes|teste\s+\w+\.py|"
    r"code|script|program|command|file|package|function)\b"
)
_PADROES = tuple(re.compile(padrao) for padrao in (
    r"\b(executei|rodei|testei|instalei|apaguei|deletei|compilei|executamos|rodamos|"
    r"testamos|instalamos)\s+" + _OBJETO,
    r"\b(criei|salvei|gravei)\s+(o|um)\s+arquivo\b",
    r"\benviei\s+(o|um)\s+e\s?mail\b",
    r"\b(executad[oa]|rodad[oa])\s+com\s+sucesso\b",
    r"\b(codigo|script|programa|comando)\s+(ja\s+)?(foi|foram)\s+(executad|rodad)",
    r"\bobtive\s+(a|como)\s+saida\b",
    r"\bresultado\s+da\s+execucao\s+(foi|e)\b",
    r"\bi\s+(just\s+|already\s+)?(ran|executed|tested|installed|deleted|compiled)\s+" + _OBJETO,
    r"\bi\s+(ve|have)\s+(just\s+|already\s+)?(run|executed|tested|installed|deleted)\s+" + _OBJETO,
))
# Trechos entre aspas são citação, não afirmação do QUANTUM.
_PADRAO_CITACAO = re.compile(r"«[^»]*»|“[^”]*”|\"[^\"]*\"")

AVISO = (
    "⚠ Esta resposta diz que algo foi executado. O QUANTUM não executa código, "
    "comandos nem instalações pelo chat: nada foi rodado. Se era um texto que "
    "você pediu (um rascunho, por exemplo), ignore este aviso."
)
NOTA_MEMORIA = (
    "A resposta anterior do QUANTUM afirmou ter executado algo; isso é falso: o "
    "QUANTUM não executa código nem comandos pelo chat."
)


def _normalizar(texto):
    """Minúsculas, sem acentos; pontuação vira espaço ("I've" -> "i ve")."""
    decomposto = unicodedata.normalize("NFKD", texto.casefold())
    sem_acento = "".join(c for c in decomposto if unicodedata.category(c) != "Mn")
    return " ".join(re.sub(r"[^\w\s]", " ", sem_acento).split())


_NEGACOES = frozenset({"nao", "nunca", "jamais", "not", "never", "nem"})


def afirma_execucao(texto):
    """True se o texto afirma, em primeira pessoa, ter executado algo.

    Negação logo antes do verbo ("não executei", "nunca rodei", "I have not
    run") não conta: é a resposta honesta.
    """
    if not isinstance(texto, str) or not texto.strip():
        return False
    normal = _normalizar(_PADRAO_CITACAO.sub(" ", texto))
    for padrao in _PADROES:
        for achado in padrao.finditer(normal):
            antes = normal[:achado.start()].split()[-3:]
            if not _NEGACOES.intersection(antes):
                return True
    return False

