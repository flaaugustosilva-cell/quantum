"""Análise de fonte pública na nuvem, pelo portão de autorização (T21, fase 1b).

Comando `analisar nuvem`. Esta é a ÚNICA ferramenta do QUANTUM que manda texto
ao Ollama Cloud fora de uma conversa em modo nuvem. O que ela envia é fixo e
pequeno: as instruções fixas do `analisar`, o texto público de uma fonte que o
programa JÁ MOSTROU na tela e a pergunta que o Flavio digitou para este comando.
Nunca histórico, nome, fatos, memória, experiências nem código.

Quem propõe passa só `fontes`, `pergunta`, `nonce`, `modelo`, `tipo_fonte` e
`sha256_fonte`. A ferramenta MONTA o prompt sozinha (`montar_prompt`), então
nenhum texto livre chega à nuvem por aqui. O risco é `irreversivel_ou_rede`:
simulação e a frase de confirmação a cada envio.

Este arquivo governa o sistema (ver PROJETO.md). Ele não importa `ai_engine`,
`memory` nem `main`: a função que fala com a nuvem chega de fora (`enviar`).
"""

import re
import unicodedata

from autorizacao import Ferramenta, RISCO_IRREVERSIVEL
from compreensao import (
    LIMITE_FONTE_BYTES,
    LIMITE_FONTE_CARACTERES,
    LIMITE_PERGUNTA,
    montar_prompt,
    sha256_texto,
)
from limpeza_texto import limpar_para_modelo

NOME_FERRAMENTA = "analisar_nuvem"

# Condições medidas na T21m (gemma4:31b, 25/28 nas duas rodadas, 0 FC). Mudar
# qualquer uma delas invalida a medição: o teste de paridade compara com o
# avaliador (`avaliar_t21.py`). A temperatura (0,3) é a do Ollama Cloud em
# `ai_engine.OLLAMA_NUVEM_TEMPERATURE`.
MODELO_ANALISE_NUVEM = "gemma4:31b"
TETO_SAIDA_NUVEM = 4096  # tokens de saída
JANELA_NUVEM = 32768  # troca só o 4096 do modelo local no checar_janela

TIPOS_FONTE = ("wikipedia", "pesquisar")
MAX_FONTES = 3
MAX_ROTULO = 400
MAX_URL = 2048
MAX_SIMULACAO = 2000  # o portão só mostra isto; mais que isso = não executa
_MOSTRAR_ROTULO = 100
_MOSTRAR_URL = 100

AVISO_ENVIO = (
    "⚠️ O texto da fonte e a sua pergunta serão enviados ao Ollama Cloud "
    f"({MODELO_ANALISE_NUVEM}), na nuvem."
)
ERRO_GROQ = (
    "O Groq está fora da análise de fontes até o contrato de dados dele "
    "(treino) ser relido. Use 'analisar nuvem' (Ollama Cloud) ou 'analisar' (local)."
)
TERMOS = (
    "Termos (conferidos em 12/10/2026): a Ollama declara não registrar nem "
    "treinar com prompts e respostas; o processamento é feito sobretudo nos EUA, "
    "com possível passagem pela Europa ou por Singapura."
)

ERRO_DADO_PESSOAL = (
    "Achei um dado seu (nome ou fato salvo) no texto a enviar; nada foi enviado. "
    "Use 'analisar' (modelo local) ou reescreva a pergunta."
)
ERRO_AUTO_APRESENTACAO = (
    "A pergunta parece dizer o seu nome; nada foi enviado. Use 'analisar' "
    "(modelo local) ou reescreva a pergunta sem se apresentar."
)
# Frases em que a pessoa diz quem é (comparadas sem acentos e em minúsculas). É a
# lista ÚNICA: o `analisar nuvem`, o verificador e o plano B (B5) usam esta. Só
# amplia o que é bloqueado; "sou <palavra>" também pega "Sou estudante" (erra para
# o lado seguro).
_PADRAO_AUTO_APRESENTACAO = re.compile(
    r"\b(?:meu\s+(?:primeiro\s+)?(?:nome|sobrenome|apelido)|"
    r"me\s+cham(?:o|a|am|e|em|ar)|pode\s+me\s+chamar|chamo\s*-\s*me|"
    r"nome\s*:|apelido\s*:|aqui\s+e\s+(?:a|o)\s+\w+|"
    r"sou\s+\w+|my\s+(?:name|surname)|call\s+me|i\s+am\s+\w+|i['’]m\s+\w+|"
    r"me\s+llamo|je\s+m['’]appelle|ich\s+heisse)(?!\w)"
)

_PADRAO_ID = re.compile(r"F[1-3]")
_PADRAO_NONCE = re.compile(r"[0-9a-f]{8,32}")
_PADRAO_SHA256 = re.compile(r"[0-9a-f]{64}")
_CAMPOS_FONTE = frozenset({"id", "rotulo", "url", "texto"})


def _comparavel(texto):
    """Texto sem invisíveis e com espaços normalizados, para comparar."""
    limpo, _ = limpar_para_modelo(texto)
    return " ".join(limpo.split())


def fontes_estao_na_tela(fontes, texto_exibido):
    """True se o texto de CADA fonte está dentro do que o programa mostrou.

    Garante que a nuvem só recebe o que o Flavio já pôde ler na tela.
    """
    if not isinstance(texto_exibido, str) or not isinstance(fontes, list):
        return False
    base = _comparavel(texto_exibido)
    for fonte in fontes:
        if not isinstance(fonte, dict) or not isinstance(fonte.get("texto"), str):
            return False
        if _comparavel(fonte["texto"]) not in base:
            return False
    return True


def _sem_acentos(texto):
    decomposto = unicodedata.normalize("NFD", texto.casefold())
    return "".join(c for c in decomposto if unicodedata.category(c) != "Mn")


def pergunta_se_apresenta(pergunta):
    """True se a pergunta parece dizer o nome de quem pergunta."""
    return (
        isinstance(pergunta, str)
        and _PADRAO_AUTO_APRESENTACAO.search(_sem_acentos(pergunta)) is not None
    )


def trechos_da_apresentacao(texto):
    """Trechos (sem acentos, minúsculos) em que a pessoa diz quem é; lista vazia se não há.

    Cada trecho vai do começo da expressão ("meu nome é", "me chamo", "sou…") até o
    fim da frase. Serve para achar a palavra que provavelmente é o nome (B5).
    """
    if not isinstance(texto, str):
        return []
    plano = _sem_acentos(texto)
    return [
        re.split(r"[.,;!?\n]", plano[achado.start():], maxsplit=1)[0]
        for achado in _PADRAO_AUTO_APRESENTACAO.finditer(plano)
    ]


def motivo_dado_pessoal(fontes, pergunta, contem_dado_pessoal):
    """Texto do bloqueio se há dado do usuário no que iria à nuvem, senão None.

    `contem_dado_pessoal(*textos)` vem de fora (o `main` olha os fatos salvos);
    sem ela o pedido é recusado. `pergunta=None` olha só as fontes (usado antes
    de pedir a pergunta).
    """
    if not callable(contem_dado_pessoal):
        return ERRO_DADO_PESSOAL
    textos = []
    for fonte in fontes if isinstance(fontes, list) else []:
        if isinstance(fonte, dict):
            textos.extend(
                fonte[campo] for campo in ("texto", "rotulo", "url")
                if isinstance(fonte.get(campo), str)
            )
    if pergunta is not None:
        if pergunta_se_apresenta(pergunta):
            return ERRO_AUTO_APRESENTACAO
        if isinstance(pergunta, str):
            textos.append(pergunta)
    return ERRO_DADO_PESSOAL if contem_dado_pessoal(*textos) else None


def validar_pedido(fontes, pergunta, nonce, modelo, tipo_fonte, sha256_fonte,
                   contem_dado_pessoal=None):
    """Devolve um texto de erro, ou None se o pedido pode ser mostrado/enviado."""
    if modelo != MODELO_ANALISE_NUVEM:
        return (
            f"A análise na nuvem só usa o modelo medido ({MODELO_ANALISE_NUVEM}); "
            "nada foi enviado."
        )
    if tipo_fonte not in TIPOS_FONTE:
        return "Só fontes de Wikipédia e pesquisa web podem ir à nuvem; nada foi enviado."
    if not isinstance(sha256_fonte, str) or not _PADRAO_SHA256.fullmatch(sha256_fonte):
        return "Identificador da fonte inválido; nada foi enviado."
    if not isinstance(fontes, list) or not 1 <= len(fontes) <= MAX_FONTES:
        return f"A análise na nuvem aceita de 1 a {MAX_FONTES} fontes; nada foi enviado."

    vistos = set()
    algum_texto = False
    valores = []
    for fonte in fontes:
        if not isinstance(fonte, dict) or set(fonte) != _CAMPOS_FONTE:
            return "Fonte com formato inválido; nada foi enviado."
        if not all(isinstance(fonte[campo], str) for campo in _CAMPOS_FONTE):
            return "Fonte com formato inválido; nada foi enviado."
        if not _PADRAO_ID.fullmatch(fonte["id"]) or fonte["id"] in vistos:
            return "Fonte com identificador inválido; nada foi enviado."
        vistos.add(fonte["id"])
        texto = fonte["texto"]
        if (
            len(texto) > LIMITE_FONTE_CARACTERES
            or len(texto.encode("utf-8")) > LIMITE_FONTE_BYTES
        ):
            return "Texto de fonte acima do limite; nada foi enviado."
        if len(fonte["rotulo"]) > MAX_ROTULO or len(fonte["url"]) > MAX_URL:
            return "Rótulo ou link de fonte acima do limite; nada foi enviado."
        algum_texto = algum_texto or bool(texto.strip())
        valores.extend(fonte.values())
    if not algum_texto:
        return "As fontes não têm texto; nada foi enviado."

    if (
        not isinstance(pergunta, str)
        or not pergunta.strip()
        or len(pergunta) > LIMITE_PERGUNTA
    ):
        return f"A pergunta precisa ter de 1 a {LIMITE_PERGUNTA} caracteres; nada foi enviado."
    if not isinstance(nonce, str) or not _PADRAO_NONCE.fullmatch(nonce):
        return "Marcador do pedido inválido; nada foi enviado."
    if any(nonce in valor for valor in valores) or nonce in pergunta:
        return "Marcador do pedido aparece no texto; nada foi enviado."
    return motivo_dado_pessoal(fontes, pergunta, contem_dado_pessoal)


def _cortar(texto, limite):
    texto = " ".join(str(texto).split())
    return texto if len(texto) <= limite else texto[:limite] + "…"


def simular_analise_nuvem(fontes, pergunta, nonce, modelo, tipo_fonte, sha256_fonte,
                          contem_dado_pessoal=None):
    """O que SERIA enviado (dry-run). Levanta ValueError se não couber no portão."""
    erro = validar_pedido(fontes, pergunta, nonce, modelo, tipo_fonte, sha256_fonte,
                          contem_dado_pessoal)
    if erro:
        raise ValueError(erro)
    prompt = montar_prompt(fontes, pergunta, nonce)
    lista = "; ".join(
        f"{f['id']} {_cortar(f['rotulo'], _MOSTRAR_ROTULO)}"
        f" — {_cortar(f['url'], _MOSTRAR_URL) or 'sem link'}"
        f" ({len(f['texto'])} caracteres)"
        for f in fontes
    )
    simulacao = (
        f"Envia ao Ollama Cloud ({modelo}, ollama.com) por HTTPS UMA mensagem: "
        "as instruções fixas do QUANTUM + o texto público já mostrado na tela "
        f"(fonte {tipo_fonte}, SHA-256 {sha256_fonte[:12]}…) + a pergunta "
        f"«{_cortar(pergunta, LIMITE_PERGUNTA)}». "
        f"Fontes: {lista}. "
        f"Mensagem completa: {len(prompt)} caracteres, SHA-256 {sha256_texto(prompt)[:12]}…. "
        "Não envia histórico, nome, fatos, memória, experiências nem código. "
        "Sem plano B e sem verificação cruzada; a resposta só aparece na tela e "
        "não é gravada. " + TERMOS
    )
    if len(simulacao) > MAX_SIMULACAO:
        raise ValueError("A simulação não comporta o pedido completo.")
    return simulacao


def erro_pedido(fontes, pergunta, nonce, modelo, tipo_fonte, sha256_fonte,
                contem_dado_pessoal=None):
    """Falha fechada ANTES do portão: o pedido é válido e a simulação cabe?"""
    try:
        simular_analise_nuvem(fontes, pergunta, nonce, modelo, tipo_fonte,
                              sha256_fonte, contem_dado_pessoal)
    except ValueError as erro:
        return str(erro)
    return None


def criar_ferramenta(enviar, contem_dado_pessoal):
    """Ferramenta do portão.

    `enviar(prompt)` fala com a nuvem e devolve um dict: `erro` (texto) se
    falhou, ou `texto`, `done_reason` e as contagens da janela (nunca a chave).
    `contem_dado_pessoal(*textos)` diz se algum dado do usuário aparece neles:
    a trava vale também aqui dentro, na simulação e na execução, e não só no
    comando.
    """

    def simular(fontes, pergunta, nonce, modelo, tipo_fonte, sha256_fonte):
        return simular_analise_nuvem(
            fontes, pergunta, nonce, modelo, tipo_fonte, sha256_fonte,
            contem_dado_pessoal,
        )

    def executar(fontes, pergunta, nonce, modelo, tipo_fonte, sha256_fonte):
        erro = validar_pedido(fontes, pergunta, nonce, modelo, tipo_fonte,
                              sha256_fonte, contem_dado_pessoal)
        if erro:
            return {"success": False, "erro": erro, "resposta": None}
        prompt = montar_prompt(fontes, pergunta, nonce)
        resposta = enviar(prompt)
        if not isinstance(resposta, dict):
            return {"success": False, "erro": "Resposta inválida da nuvem.", "resposta": None}
        if resposta.get("erro"):
            return {"success": False, "erro": str(resposta["erro"])[:500], "resposta": None}
        return {"success": True, "erro": None, "resposta": resposta}

    return Ferramenta(
        nome=NOME_FERRAMENTA,
        risco=RISCO_IRREVERSIVEL,
        executar=executar,
        simular=simular,
    )


def registro_analise_nuvem(enviar, contem_dado_pessoal):
    return {NOME_FERRAMENTA: criar_ferramenta(enviar, contem_dado_pessoal)}
