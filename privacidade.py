"""QUANTUM — Regras de privacidade e proteção de dados pessoais.

Este módulo governa o sistema (privacidade). Nenhuma tarefa de autoaperfeiçoamento
pode alterá-lo; qualquer mudança requer ramo próprio, testes comparativos
(golden e invariantes) e revisão independente do Claude (Opus, esforço alto).

Regras principais:
1. Isolamento de domínios: nada criado em modo local sai para a nuvem.
   Provedores de nuvem são domínios estanques: histórico e dados de um
   não vão a outro.
2. Comparação rígida de dados pessoais (B5): sem acentos, sem maiúsculas;
   além do valor inteiro de cada fato do usuário (>= 3 caracteres),
   bloqueia cada palavra do NOME (3 letras ou mais) como palavra inteira:
   "Flávio Augusto Silva" bloqueia "Flavio" sozinho. Nomes monossilábicos
   de uma palavra só com 2 letras ("Zé") são protegidos inteiros.
3. Regra única de envio a outra nuvem (B5): bloqueia verificador cruzado e
   plano B se houver dado pessoal salvo, se a pergunta contiver autoapresentação
   (mesmo sem nome salvo), ou se a resposta repetir nome dito no histórico
   recente do provedor.
4. Análise de fontes na nuvem (T21 fase 1b): o portão e a ferramenta recusam
   envio de fontes ou perguntas que contenham dados pessoais ou autoapresentação.
5. Consultas externas (P1): `motivo_bloqueio_consulta_externa` recusa, antes do
   portão, a consulta de `pesquisar`, `wikipedia` e `artigos` com CPF, e-mail,
   telefone, chave/senha/token, caminho local, nome ou fato salvo.
"""

import json
import re
import unicodedata
from typing import Any, Dict, List, Optional, Set

from limpeza_texto import limpar_para_modelo

# Palavras de ligação em nomes ("Maria da Silva"): sozinhas não identificam ninguém.
_LIGACOES_DE_NOME = frozenset({"dos", "das", "van", "von", "del", "bin", "ibn", "the"})
LIGACOES_DE_NOME = _LIGACOES_DE_NOME

# Motivos pelos quais algo NÃO pode ir a outra nuvem (B5).
BLOQUEIO_DADO = "dado"                  # nome ou fato salvo aparece no texto
BLOQUEIO_APRESENTACAO = "apresentacao"  # a pergunta diz o nome, mesmo sem estar salvo
BLOQUEIO_HISTORICO = "historico"        # nome dito numa mensagem recente enviada a este serviço

# Frases em que a pessoa diz quem é (comparadas sem acentos e em minúsculas).
# É a lista ÚNICA usada no `analisar nuvem`, no verificador, no plano B (B5)
# e no modo automático. Só amplia o que é bloqueado; "sou <palavra>" também pega
# "Sou estudante" (erra para o lado seguro).
_PADRAO_AUTO_APRESENTACAO = re.compile(
    r"\b(?:meu\s+(?:primeiro\s+)?(?:nome|sobrenome|apelido)|"
    r"me\s+cham(?:o|a|am|e|em|ar)|pode\s+me\s+chamar|chamo\s*-\s*me|"
    r"nome\s*:|apelido\s*:|aqui\s+e\s+(?:a|o)\s+\w+|"
    r"sou\s+\w+|my\s+(?:name|surname)|call\s+me|i\s+am\s+\w+|i['’]m\s+\w+|"
    r"me\s+llamo|je\s+m['’]appelle|ich\s+heisse)(?!\w)"
)
PADRAO_AUTO_APRESENTACAO = _PADRAO_AUTO_APRESENTACAO

_PADRAO_REGISTRO_NOME = re.compile(r'^Usuário definiu o nome como (".*")\.$', re.DOTALL)
PADRAO_REGISTRO_NOME = _PADRAO_REGISTRO_NOME

# Palavras de uma frase de apresentação que não são o nome ("meu nome é", "de", "a"...).
_PALAVRAS_QUE_NAO_SAO_NOME = frozenset({
    "meu", "nome", "sobrenome", "primeiro", "apelido", "me", "chamo", "chama", "chamam",
    "chame", "chamem", "chamar", "pode", "sou", "de", "da", "do", "das", "dos", "um",
    "uma", "eu", "aqui", "que", "ok", "por", "favor", "ou", "em", "na", "no", "com",
    "sem", "my", "name", "surname", "call", "is", "am", "an", "and", "llamo", "je",
    "appelle", "ich", "heisse", "the",
})
PALAVRAS_QUE_NAO_SAO_NOME = _PALAVRAS_QUE_NAO_SAO_NOME

MAX_PALAVRAS_DE_NOME_DITO = 3

TEXTO_VERIFICACAO_PULADA = {
    BLOQUEIO_DADO: "achei seu nome ou um fato seu na pergunta ou na resposta",
    BLOQUEIO_APRESENTACAO: "a pergunta parece dizer o seu nome",
    BLOQUEIO_HISTORICO: (
        "a resposta repete um nome que você disse numa mensagem recente"
    ),
}


def sem_acentos_minusculo(texto: Any) -> str:
    """Normaliza texto para NFD em minúsculas e remove marcas diacríticas (Mn)."""
    if not isinstance(texto, str):
        return ""
    decomposto = unicodedata.normalize("NFD", texto.casefold())
    return "".join(c for c in decomposto if unicodedata.category(c) != "Mn")


# Alias privado para compatibilidade com código que usava _sem_acentos_minusculo
_sem_acentos_minusculo = sem_acentos_minusculo


def contem_dado_pessoal(fatos: Optional[Dict[str, Any]], *textos: Any) -> bool:
    """True se algum fato do usuário (ex.: o nome) aparece nos textos."""
    usuario = fatos.get("usuario") if isinstance(fatos, dict) else None
    if not isinstance(usuario, dict):
        return False
    juntos = "\n".join(t for t in textos if isinstance(t, str)).casefold()
    return any(
        isinstance(valor, str) and len(valor.strip()) >= 3
        and valor.strip().casefold() in juntos
        for valor in usuario.values()
    )


def contem_dado_pessoal_nuvem(fatos: Optional[Dict[str, Any]], *textos: Any) -> bool:
    """Comparação rígida de dado pessoal, mais rígida que `contem_dado_pessoal`.

    Sem acentos e sem diferença de maiúsculas; além do valor inteiro de cada fato
    do usuário, bloqueia cada palavra do NOME (3 letras ou mais) como palavra
    inteira: "Flávio Augusto Silva" bloqueia "Flavio" sozinho. Vale no `analisar
    nuvem` e, desde a B5, no verificador e no plano B (via
    `bloqueia_envio_a_outra_nuvem`).
    """
    if contem_dado_pessoal(fatos, *textos):
        return True
    usuario = fatos.get("usuario") if isinstance(fatos, dict) else None
    if not isinstance(usuario, dict):
        return False
    juntos = sem_acentos_minusculo(
        "\n".join(t for t in textos if isinstance(t, str))
    )
    for valor in usuario.values():
        if (
            isinstance(valor, str) and len(valor.strip()) >= 3
            and sem_acentos_minusculo(valor.strip()) in juntos
        ):
            return True
    nome = usuario.get("nome")
    if isinstance(nome, str):
        for palavra in re.findall(r"[^\W\d_]+", sem_acentos_minusculo(nome)):
            if len(palavra) < 3 or palavra in _LIGACOES_DE_NOME:
                continue
            if re.search(
                rf"(?<![^\W\d_]){re.escape(palavra)}(?![^\W\d_])", juntos
            ):
                return True
    return False


def pergunta_se_apresenta(pergunta: Any) -> bool:
    """True se a pergunta parece dizer o nome de quem pergunta."""
    return (
        isinstance(pergunta, str)
        and _PADRAO_AUTO_APRESENTACAO.search(sem_acentos_minusculo(pergunta)) is not None
    )


def trechos_da_apresentacao(texto: Any) -> List[str]:
    """Trechos (sem acentos, minúsculos) em que a pessoa diz quem é; lista vazia se não há.

    Cada trecho vai do começo da expressão ("meu nome é", "me chamo", "sou…") até o
    fim da frase. Serve para achar a palavra que provavelmente é o nome (B5).
    """
    if not isinstance(texto, str):
        return []
    plano = sem_acentos_minusculo(texto)
    return [
        re.split(r"[.,;!?\n]", plano[achado.start():], maxsplit=1)[0]
        for achado in _PADRAO_AUTO_APRESENTACAO.finditer(plano)
    ]


def _variantes_comparaveis(texto: Any) -> List[str]:
    """O texto como veio e sem invisíveis/largura dupla (NFKC), de duas formas.

    Um caractere invisível pode estar no meio do nome (tirar o caractere junta as
    letras) ou no lugar do espaço de "Meu nome" (trocar por espaço separa as palavras).
    """
    if not isinstance(texto, str):
        return []
    sem_invisiveis = limpar_para_modelo(texto)[0]
    com_espaco = limpar_para_modelo(
        "".join(" " if unicodedata.category(c) == "Cf" else c for c in texto)
    )[0]
    return list(dict.fromkeys([texto, sem_invisiveis, com_espaco]))


def _palavras_do_texto(variantes: List[str]) -> Set[str]:
    palavras = set()
    for variante in variantes:
        palavras.update(re.findall(r"[^\W\d_]+", sem_acentos_minusculo(variante)))
    return palavras


def _palavras_de_nome(nome: Any, filtrar_comuns: bool = True) -> Set[str]:
    """Palavras de um nome que o identificam: 3 letras ou mais e fora das ligações.

    Um nome de UMA palavra só, mesmo de 2 letras ("Zé"), também conta inteiro.
    Se filtrar_comuns for True (padrão), também ignora _PALAVRAS_QUE_NAO_SAO_NOME (usado na B5).
    Se filtrar_comuns for False, ignora apenas _LIGACOES_DE_NOME (usado pelo modo automático).
    """
    if not isinstance(nome, str):
        return set()
    palavras = re.findall(r"[^\W\d_]+", sem_acentos_minusculo(nome))
    if len(palavras) == 1 and len(palavras[0]) >= 2:
        return set(palavras)
    excluir = _LIGACOES_DE_NOME | _PALAVRAS_QUE_NAO_SAO_NOME if filtrar_comuns else _LIGACOES_DE_NOME
    return {
        p for p in palavras
        if len(p) >= 3 and p not in excluir
    }


def _nomes_ditos_no_historico(historico: Optional[List[Dict[str, Any]]]) -> Set[str]:
    """Palavras que parecem ser um nome dito nas mensagens recentes enviadas ao provedor.

    Vêm de (1) mensagens do usuário que se apresentam ("Olá, meu nome é Flavio": as
    primeiras palavras depois da expressão) e (2) dos registros "Usuário definiu o
    nome como …", que guardam também os nomes que foram TROCADOS depois.
    """
    nomes = set()
    for mensagem in historico or []:
        if not isinstance(mensagem, dict) or not isinstance(mensagem.get("content"), str):
            continue
        texto = mensagem["content"]
        if mensagem.get("role") == "user":
            for variante in _variantes_comparaveis(texto):
                for trecho in trechos_da_apresentacao(variante):
                    candidatas = [
                        p for p in re.findall(r"[^\W\d_]+", trecho)
                        if len(p) >= 2 and p not in _PALAVRAS_QUE_NAO_SAO_NOME
                    ]
                    nomes.update(candidatas[:MAX_PALAVRAS_DE_NOME_DITO])
        elif mensagem.get("role") == "system":
            achado = _PADRAO_REGISTRO_NOME.match(texto)
            if achado:
                try:
                    nomes |= _palavras_de_nome(json.loads(achado.group(1)))
                except ValueError:
                    pass
    return nomes


def historico_enviado_ao_provedor(memoria: Any, provedor: str) -> List[Dict[str, Any]]:
    """As mensagens que o `preparar_contexto` manda a este serviço de nuvem.

    Mesmo filtro (só o que nasceu nele) e mesma janela das mensagens recentes.
    """
    from ai_engine import eh_provedor_nuvem
    from memory import selecionar_historico

    mensagens = getattr(memoria, "mensagens", None)
    if not eh_provedor_nuvem(provedor) or not isinstance(mensagens, list):
        return []
    return selecionar_historico([
        m for m in mensagens if isinstance(m, dict) and m.get("provider") == provedor
    ])


def motivo_bloqueio_a_outra_nuvem(
    fatos: Optional[Dict[str, Any]],
    pergunta: Any,
    resposta: Any = None,
    historico: Optional[List[Dict[str, Any]]] = None,
) -> Optional[str]:
    """Regra única da B5: por que a pergunta (ou a resposta) NÃO pode ir a outra nuvem.

    Devolve None (pode ir) ou um motivo: `BLOQUEIO_DADO`, `BLOQUEIO_APRESENTACAO` ou
    `BLOQUEIO_HISTORICO`. Vale para o verificador (pergunta e resposta) e para o
    plano B (só a pergunta). Bloqueia quando:
    1. a comparação rígida (`contem_dado_pessoal_nuvem`: sem acento, sem maiúscula,
       por palavra do nome) acha dado do usuário no texto; nomes de uma palavra só
       com 2 letras ("Zé") também contam;
    2. a PERGUNTA se apresenta ("meu nome é…", "me chamo…", "sou…"), mesmo sem o nome
       estar salvo: o código não sabe qual é o nome, só que ele foi dito;
    3. (`historico` = as mensagens recentes enviadas ao provedor atual) o texto repete
       um nome que o usuário disse nelas, salvo ou não, inclusive um nome já trocado:
       o modelo pode devolver o nome na resposta, que iria ao verificador.
    A frase de apresentação só conta na pergunta: a resposta de um modelo diz "Sou o
    QUANTUM" e isso não pode desligar a verificação de toda resposta. A lista de frases
    é a do `analisar nuvem` (`privacidade.pergunta_se_apresenta`): uma só. Erra para o
    lado seguro: "Sou estudante…" e um sobrenome comum também bloqueiam.
    """
    variantes_pergunta = _variantes_comparaveis(pergunta)
    variantes = variantes_pergunta + _variantes_comparaveis(resposta)
    if contem_dado_pessoal_nuvem(fatos, *variantes):
        return BLOQUEIO_DADO
    if any(pergunta_se_apresenta(v) for v in variantes_pergunta):
        return BLOQUEIO_APRESENTACAO
    palavras = _palavras_do_texto(variantes)
    usuario = fatos.get("usuario") if isinstance(fatos, dict) else None
    if isinstance(usuario, dict) and palavras & _palavras_de_nome(usuario.get("nome")):
        return BLOQUEIO_DADO
    if palavras & _nomes_ditos_no_historico(historico):
        return BLOQUEIO_HISTORICO
    return None


def bloqueia_envio_a_outra_nuvem(
    fatos: Optional[Dict[str, Any]],
    pergunta: Any,
    resposta: Any = None,
    historico: Optional[List[Dict[str, Any]]] = None,
) -> bool:
    return motivo_bloqueio_a_outra_nuvem(fatos, pergunta, resposta, historico) is not None


# --- P1: dado sensível nas consultas externas (pesquisar, wikipedia, artigos) ---
# A consulta vai a um serviço de fora (Tavily, Wikipédia, OpenAlex). Antes da
# simulação do portão e de qualquer rede, o código recusa a que parece levar um
# dado que identifica o Flavio ou abre uma conta dele. Os motivos são curtos e
# NUNCA repetem o dado. Números científicos (6,022e23; 299 792 458; datas; CAS)
# passam: os números só contam com o formato de CPF ou de telefone com DDD.
MOTIVO_CONSULTA_DADO_PESSOAL = "o seu nome ou um fato seu"
MOTIVO_CONSULTA_CPF = "um número com formato de CPF"
MOTIVO_CONSULTA_EMAIL = "um endereço de e-mail"
MOTIVO_CONSULTA_TELEFONE = "um número de telefone"
MOTIVO_CONSULTA_CHAVE = "uma chave, senha ou token"
MOTIVO_CONSULTA_CAMINHO = "um caminho de arquivo do computador"

# 11 dígitos (com ou sem pontos, espaços e hífen); um número com mais dígitos ou
# depois de vírgula ou ponto decimal (3,14159265358) não conta.
_PADRAO_CPF = re.compile(
    r"(?<![\d.,])\d{3}[.\s]?\d{3}[.\s]?\d{3}[-.\s]?\d{2}(?![\d,]|\.\d)"
)
# O começo fixo (`(?<![\w.%+-])`) evita o custo quadrático numa palavra longa sem "@".
_PADRAO_EMAIL = re.compile(r"(?<![\w.%+-])[\w.%+-]+@[\w-]+(?:\.[\w-]+)+")
# Telefone brasileiro. O número tem 9 + 8 dígitos (celular) ou começa por 2 a 5 (fixo).
# Com +55, DDD entre parênteses ou DDD seguido de separador; dígitos corridos só com
# 11 (DDD e 9); sem DDD só o celular com hífen. Assim "1914-1918", "2147483647",
# "8535902775" e "capítulo 12 1914-1918" passam (DDD nunca tem 0: [1-9]{2}).
_NUMERO_TELEFONE = r"(?:9[\s.-]?\d{4}|[2-5]\d{3})[\s.-]?\d{4}"
_PADRAO_TELEFONE = re.compile(
    r"(?<![\d.,])(?:"
    rf"\+?55[\s.-]?\(?0?[1-9]{{2}}\)?[\s.-]?{_NUMERO_TELEFONE}|"
    rf"\(0?[1-9]{{2}}\)[\s.-]?{_NUMERO_TELEFONE}|"
    rf"0?[1-9]{{2}}[\s.-]{_NUMERO_TELEFONE}|"
    r"0?[1-9]{2}9\d{8}|"
    r"9[\s.]?\d{4}-\d{4}"
    r")(?![\d,]|\.\d)"
)
# Prefixos das chaves que o QUANTUM usa ou conhece (Groq, Tavily, OpenAI e afins,
# Jina, GitHub, Google).
_PADRAO_PREFIXO_CHAVE = re.compile(
    r"(?<![\w-])(?:gsk_|tvly-|sk-|jina_|ghp_|github_pat_|aiza)[\w-]{8,}"
)
# Valor até 3 palavras depois de "senha"/"password" ("minha senha do banco é …"; com
# dígito, ou símbolo que não seja o último caractere, 6+; qualquer valor depois de ":"
# ou "=", e também depois de "api key"/"secret") ou de "chave"/"token"/"api key"/"secret"
# (com letra e dígito, 12+; "chave"/"token" seguidos de ":" ou "=", com dígito, 4+). "senha segura?", "chave de fenda", "palavra-chave:
# fotossíntese", "token ERC-20" e "chave RSA-2048" passam.
_PALAVRAS_ENTRE = r"(?:\s+[^\s\d]{1,12}){0,3}"
_PADRAO_VALOR_SECRETO = re.compile(
    r"\b(?:senha|password|passwd|api[\s_-]?key|secret)\b\s*[:=]\s*\S+|"
    rf"\b(?:senha|password|passwd)\b{_PALAVRAS_ENTRE}\s+"
    r"(?=\S*(?:\d|[_@#$%&*!?]\S))\S{6,}|"
    r"(?<!-)\b(?:chave|token)\b\s*[:=]\s*(?=\S*\d)\S{4,}|"
    rf"(?<!-)\b(?:chave|token|api[\s_-]?key|secret)\b{_PALAVRAS_ENTRE}\s+"
    r"(?=\S*\d)(?=\S*[a-z])\S{12,}"
)
# Traços Unicode (categoria Pd, como o travessão, e o sinal de menos) viram "-".
_TRACOS = {ord("−"): "-"}
# Caminho local: letra de disco (C:\ ou C:/), rede (\\servidor\), %PASTA%\ ou ~/.
_PADRAO_CAMINHO = re.compile(
    r"(?<![a-z])[a-z]:[\\/]|\\\\[\w.$-]+\\|%\w+%[\\/]|(?<!\S)~[\\/]"
)

_REGRAS_CONSULTA_EXTERNA = (
    (_PADRAO_PREFIXO_CHAVE, MOTIVO_CONSULTA_CHAVE),
    (_PADRAO_VALOR_SECRETO, MOTIVO_CONSULTA_CHAVE),
    (_PADRAO_EMAIL, MOTIVO_CONSULTA_EMAIL),
    (_PADRAO_TELEFONE, MOTIVO_CONSULTA_TELEFONE),  # antes do CPF: 11987654321 é celular
    (_PADRAO_CPF, MOTIVO_CONSULTA_CPF),
    (_PADRAO_CAMINHO, MOTIVO_CONSULTA_CAMINHO),
)


def motivo_bloqueio_consulta_externa(
    fatos: Optional[Dict[str, Any]], consulta: Any
) -> Optional[str]:
    """Por que a consulta NÃO pode ir a um serviço externo (P1); None se pode.

    Função pura: não grava, não usa rede e o motivo nunca repete o dado. Confere a
    consulta como veio, sem invisíveis e em NFKC (dígitos de largura dupla viram
    comuns), sem acentos, em minúsculas e com os traços Unicode trocados por "-". O nome e os fatos usam a comparação rígida
    da B5 (`contem_dado_pessoal_nuvem`; nome de uma palavra só vale inteiro, até com
    2 letras): "Flávio Augusto Silva" salvo bloqueia "Flavio" e "Silva" sozinhos.
    Não bloqueia: autoapresentação ("sou…"), a palavra "telefone" ou "CPF" sozinha,
    links e números sem formato de CPF ou de telefone com DDD.
    """
    if not isinstance(consulta, str):
        return None
    variantes = _variantes_comparaveis(consulta)
    if contem_dado_pessoal_nuvem(fatos, *variantes):
        return MOTIVO_CONSULTA_DADO_PESSOAL
    usuario = fatos.get("usuario") if isinstance(fatos, dict) else None
    if isinstance(usuario, dict) and (
        _palavras_do_texto(variantes) & _palavras_de_nome(usuario.get("nome"))
    ):
        return MOTIVO_CONSULTA_DADO_PESSOAL
    comparaveis = list(dict.fromkeys(
        "".join(
            "-" if unicodedata.category(c) == "Pd" else c
            for c in sem_acentos_minusculo(unicodedata.normalize("NFKC", v))
        ).translate(_TRACOS)
        for v in variantes
    ))
    for padrao, motivo in _REGRAS_CONSULTA_EXTERNA:
        if any(padrao.search(texto) for texto in comparaveis):
            return motivo
    return None


for _motivo_p1 in (
    MOTIVO_CONSULTA_CPF,
    MOTIVO_CONSULTA_EMAIL,
    MOTIVO_CONSULTA_TELEFONE,
    MOTIVO_CONSULTA_CHAVE,
    MOTIVO_CONSULTA_CAMINHO,
):
    TEXTO_VERIFICACAO_PULADA[_motivo_p1] = (
        f"a pergunta ou a resposta parece ter {_motivo_p1}"
    )


def motivo_bloqueio_verificacao_cruzada(
    fatos: Optional[Dict[str, Any]],
    pergunta: Any,
    resposta: Any = None,
    historico: Optional[List[Dict[str, Any]]] = None,
) -> Optional[str]:
    """Por que a pergunta e a resposta NÃO podem ir à outra nuvem na verificação
    cruzada (B5 + P1); None se podem.

    Combina `motivo_bloqueio_a_outra_nuvem` (nome/fatos salvos, autoapresentação na
    pergunta, nome dito no histórico recente do provedor) com
    `motivo_bloqueio_consulta_externa` (CPF, e-mail, telefone, chave/senha/token,
    caminho local) tanto na pergunta quanto na resposta (P3 / achado B2).
    """
    motivo_b5 = motivo_bloqueio_a_outra_nuvem(fatos, pergunta, resposta, historico)
    if motivo_b5 is not None:
        return motivo_b5
    for texto in (pergunta, resposta):
        motivo_p1 = motivo_bloqueio_consulta_externa(fatos, texto)
        if motivo_p1 is not None:
            if motivo_p1 == MOTIVO_CONSULTA_DADO_PESSOAL:
                return BLOQUEIO_DADO
            return motivo_p1
    return None


def bloqueia_verificacao_cruzada(
    fatos: Optional[Dict[str, Any]],
    pergunta: Any,
    resposta: Any = None,
    historico: Optional[List[Dict[str, Any]]] = None,
) -> bool:
    return motivo_bloqueio_verificacao_cruzada(fatos, pergunta, resposta, historico) is not None
