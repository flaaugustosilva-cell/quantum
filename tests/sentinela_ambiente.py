"""Sentinela de ambiente (Etapa 02, pacote 02.0): a suíte não depende do PC onde roda.

Antes de qualquer teste, tira do ambiente do PROCESSO DE TESTE as chaves de API, as
configurações de serviço e o proxy. Assim:

- o resultado é o mesmo com ou sem chaves no PC (achado R5 da auditoria da Etapa 01: 9 testes
  só passavam com as chaves definidas);
- nenhuma chave real fica ao alcance de um teste;
- o teste que precisa de uma chave declara isso, com valor falso e `patch.dict(os.environ, ...)`.

Só mexe no `os.environ` deste processo (Python), nunca nas variáveis do Windows. Não lê nem
mostra os valores: só apaga os nomes da lista. Os testes de integração externa ficam fora daqui,
em `tests_externos/` (rodam só quando o Flavio pede).
"""

import os

# Chaves e configurações de serviço lidas pelo código do QUANTUM.
VARIAVEIS_DE_SERVICO = (
    "TAVILY_API_KEY",
    "OLLAMA_API_KEY",
    "GROQ_API_KEY",
    "JINA_API_KEY",
    "OPENALEX_API_KEY",
    "OLLAMA_NUVEM_MODELO",
    "GROQ_MODELO",
    "OLLAMA_HOST",
)

# Proxy do sistema: o httpx e o urllib os leem do ambiente.
VARIAVEIS_DE_PROXY = (
    "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY",
    "http_proxy", "https_proxy", "all_proxy", "no_proxy",
)

# Qualquer outra variável com cara de segredo também sai (revisão B3): o QUANTUM não as lê,
# mas nenhum teste precisa delas.
SUFIXOS_DE_SEGREDO = ("_API_KEY", "_TOKEN", "_SECRET", "_SECRET_KEY", "_PASSWORD")

_removidas = []


def instalar():
    """Apaga as variáveis da lista deste processo. Devolve só os NOMES apagados."""
    for nome in VARIAVEIS_DE_SERVICO + VARIAVEIS_DE_PROXY:
        if nome in os.environ:
            del os.environ[nome]
            _removidas.append(nome)
    for nome in [n for n in os.environ if n.upper().endswith(SUFIXOS_DE_SEGREDO)]:
        del os.environ[nome]
        _removidas.append(nome)
    return list(_removidas)


def nomes_removidos():
    return list(_removidas)


# Valor FALSO para o teste que precisa simular "a chave existe". Nunca é uma chave real e
# nunca sai do computador: a sentinela de rede bloqueia qualquer conexão da suíte.
CHAVE_FALSA_DE_TESTE = "chave-falsa-de-teste"


def com_chave(*nomes):
    """Decorador/gerenciador: o teste declara as chaves de que precisa (valor falso)."""
    from unittest.mock import patch
    return patch.dict(os.environ, {nome: CHAVE_FALSA_DE_TESTE for nome in nomes})
