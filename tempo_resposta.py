"""Medição e texto do tempo de resposta e da janela do modelo local.

Só números e texto para a tela: nada daqui vai à memória, a um modelo ou à nuvem. O registro
em disco continua em `registro_medidas.py`, chamado pelo `main.py`.
"""

import time

from ai_engine import OLLAMA_NUM_CTX


def _agora():
    # Relógio só para medir quanto o modelo demora (usado em 'Respondido em
    # X s'). Fica numa função própria para os testes poderem trocá-lo.
    return time.perf_counter()


# Carregar o modelo abaixo disto é ruído (modelo já estava na memória).
LIMITE_CARREGAR_S = 0.5


def _decimal_br(valor):
    return f"{valor:.1f}".replace(".", ",")


def _numero_valido(valor):
    return (
        not isinstance(valor, bool)
        and isinstance(valor, (int, float))
        and valor >= 0
    )


def _detalhes_da_medicao(medicao):
    """Partes do detalhe 'carregar; ler o contexto; gerar' (lista de textos)."""
    if not isinstance(medicao, dict):
        return []
    partes = []
    carregar = medicao.get("carregar_s")
    if _numero_valido(carregar) and carregar >= LIMITE_CARREGAR_S:
        partes.append(f"carregar o modelo: {_decimal_br(carregar)} s")
    contexto_s = medicao.get("contexto_s")
    contexto_tokens = medicao.get("contexto_tokens")
    if _numero_valido(contexto_s) and _numero_valido(contexto_tokens):
        partes.append(
            f"ler o contexto: {_decimal_br(contexto_s)} s, "
            f"{int(contexto_tokens)} tokens"
        )
    tokens = medicao.get("tokens")
    if _numero_valido(tokens):
        tokens = int(tokens)
        texto = f"gerar: {tokens} {'token' if tokens == 1 else 'tokens'}"
        gerar_s = medicao.get("gerar_s")
        if _numero_valido(gerar_s) and gerar_s > 0:
            texto += f" a {_decimal_br(tokens / gerar_s)} tokens/s"
        partes.append(texto)
    return partes


def _medicao_da_resposta(engine, nome):
    """Medição da última resposta de `nome`, ou None.

    Medir é opcional: qualquer problema aqui (engine sem o método, erro
    inesperado) vira "sem detalhe" e nunca atrapalha uma resposta já pronta.
    """
    try:
        medicao = engine.medicao_da_ultima_resposta(nome)
    except Exception:
        return None
    return medicao if isinstance(medicao, dict) else None


def _medicao_do_plano(engine):
    """Medição da última chamada do planejador, ou None (nunca atrapalha)."""
    try:
        medicao = engine.medicao_do_ultimo_plano()
    except Exception:
        return None
    return medicao if isinstance(medicao, dict) else None


def formatar_tempo_resposta(segundos, medicao=None):
    """Linha 'Respondido em 47,3 s.' (uma casa decimal, vírgula).

    Com `medicao` (modo local), acrescenta o detalhe que o Ollama informa:
    '⏱ Respondido em 58,0 s (carregar o modelo: 21,3 s; ler o contexto:
    3,2 s, 680 tokens; gerar: 410 tokens a 11,4 tokens/s).'

    Só mede o tempo do modelo: não inclui a verificação cruzada. O valor é
    mostrado na tela (e, só como número, no registro de medidas) e nunca vai
    à memória, a modelo ou à nuvem.
    """
    try:
        valor = max(0.0, float(segundos))
    except (TypeError, ValueError):
        valor = 0.0
    linha = f"⏱ Respondido em {_decimal_br(valor)} s"
    partes = _detalhes_da_medicao(medicao)
    if partes:
        linha += f" ({'; '.join(partes)})"
    return linha + "."


# Fração da janela do modelo local (OLLAMA_NUM_CTX) a partir da qual o chat avisa.
FRACAO_AVISO_JANELA = 0.8


def aviso_janela_cheia(medicao, num_ctx=None):
    """Aviso quando a conversa está enchendo a janela do modelo local.

    Usa só as duas contagens que o Ollama informa (tokens lidos + tokens
    gerados). Devolve o texto do aviso, ou None se há folga ou não há
    contagem confiável. É só texto para a tela: nada vai à memória, a modelo
    ou à nuvem.
    """
    if not isinstance(medicao, dict):
        return None
    limite = OLLAMA_NUM_CTX if num_ctx is None else num_ctx
    lidos = medicao.get("contexto_tokens")
    gerados = medicao.get("tokens")
    if not (_numero_valido(lidos) and _numero_valido(gerados)):
        return None
    if not _numero_valido(limite) or limite <= 0:
        return None
    usados = int(lidos) + int(gerados)
    if usados < limite * FRACAO_AVISO_JANELA:
        return None
    return (
        f"⚠ Janela de contexto quase cheia ({usados} de {int(limite)} tokens): "
        "a conversa longa pode fazer o modelo local esquecer o começo ou cortar "
        "a resposta. Prefira perguntas mais curtas ou um assunto novo."
    )
