"""QUANTUM — Registro e configuração central de provedores de IA.

Define os provedores conhecidos, seus metadados (nome, se é nuvem,
verificador cruzado, reserva do plano B), regras de integridade
e funções de consulta.
"""

from dataclasses import dataclass
from typing import Any, Dict, FrozenSet, Optional


@dataclass(frozen=True)
class InfoProvedor:
    """Metadados estruturados e imutáveis de um provedor de IA ou serviço."""

    identificador: str
    nome_exibicao: str
    eh_nuvem: bool = False
    verificador: Optional[str] = None
    reserva: Optional[str] = None


# O único provedor que roda no computador do usuário. Ele pode ver
# todo o histórico, porque nada sai do computador.
PROVEDOR_LOCAL = "local"

# Registro central de todos os provedores e serviços externos conhecidos.
# Cada entrada centraliza identidade, nome de tela, classificação de nuvem,
# verificador cruzado e reserva de failover (plano B).
REGISTRO_PROVEDORES: Dict[str, InfoProvedor] = {
    "local": InfoProvedor(
        identificador="local",
        nome_exibicao="modelo local",
        eh_nuvem=False,
        verificador=None,
        reserva=None,
    ),
    "ollama_nuvem": InfoProvedor(
        identificador="ollama_nuvem",
        nome_exibicao="Ollama Cloud",
        eh_nuvem=True,
        verificador="groq",
        reserva="groq",
    ),
    "groq": InfoProvedor(
        identificador="groq",
        nome_exibicao="Groq",
        eh_nuvem=True,
        verificador="ollama_nuvem",
        reserva="ollama_nuvem",
    ),
    "tavily": InfoProvedor(
        identificador="tavily",
        nome_exibicao="Tavily",
        eh_nuvem=False,
        verificador=None,
        reserva=None,
    ),
}

# Coleções derivadas diretamente de REGISTRO_PROVEDORES:
# mantidas para compatibilidade retroativa e consumo direto.

# Provedores que mandam dados pela internet. Cada um é um domínio de
# privacidade separado: só recebe o que nasceu nele mesmo (nada do
# modo local nem de outro serviço de nuvem).
PROVEDORES_NUVEM: FrozenSet[str] = frozenset(
    p for p, info in REGISTRO_PROVEDORES.items() if info.eh_nuvem
)

# Verificação cruzada (T18a): quem verifica a resposta de quem. A resposta
# de uma nuvem só pode ser verificada por OUTRA nuvem, nunca por ela mesma.
VERIFICADOR_DE: Dict[str, str] = {
    p: info.verificador
    for p, info in REGISTRO_PROVEDORES.items()
    if info.verificador is not None
}

# Plano B (T11, etapa 1): se o serviço de nuvem atual falhar por um motivo
# TEMPORÁRIO, só a pergunta atual pode ir a este outro serviço de nuvem.
# Nunca há reserva para o modo local: nada do modo local sai do computador.
RESERVA_DE: Dict[str, str] = {
    p: info.reserva
    for p, info in REGISTRO_PROVEDORES.items()
    if info.reserva is not None
}

# Nomes mostrados ao usuário nos avisos.
NOMES_PROVEDORES: Dict[str, str] = {
    p: info.nome_exibicao
    for p, info in REGISTRO_PROVEDORES.items()
}

# Códigos HTTP que acionam o plano B: 402 (créditos ou plano grátis
# acabaram; decisão do Flavio em 06/10), 429 (limite de uso) e 5xx (servidor
# fora do ar). Demora (timeout) também aciona. Chave recusada (401/403),
# modelo inexistente (404) ou pedido grande demais (413) não acionam.
CODIGOS_HTTP_PLANO_B: FrozenSet[int] = frozenset({402, 429})


def obter_info_provedor(nome: Any) -> Optional[InfoProvedor]:
    """Retorna os metadados do provedor ou None se desconhecido."""
    if not isinstance(nome, str):
        return None
    return REGISTRO_PROVEDORES.get(nome)


def eh_provedor_nuvem(nome: Any) -> bool:
    """Diz se 'nome' é um provedor de nuvem conhecido."""
    import sys
    # Se ai_engine estiver carregado e tiver PROVEDORES_NUVEM substituído
    # (ex.: mock/patch em teste), respeita para manter compatibilidade.
    ai_engine_mod = sys.modules.get("ai_engine")
    if ai_engine_mod is not None and hasattr(ai_engine_mod, "PROVEDORES_NUVEM"):
        provedores = ai_engine_mod.PROVEDORES_NUVEM
    else:
        provedores = PROVEDORES_NUVEM
    return isinstance(nome, str) and nome in provedores


def verificador_de(nome: Any) -> Optional[str]:
    """Retorna o identificador do provedor verificador cruzado, ou None."""
    import sys
    ai_engine_mod = sys.modules.get("ai_engine")
    if ai_engine_mod is not None and hasattr(ai_engine_mod, "VERIFICADOR_DE"):
        return ai_engine_mod.VERIFICADOR_DE.get(nome)
    info = obter_info_provedor(nome)
    return info.verificador if info else None


def reserva_de(nome: Any) -> Optional[str]:
    """Retorna o identificador do provedor reserva (plano B), ou None."""
    import sys
    ai_engine_mod = sys.modules.get("ai_engine")
    if ai_engine_mod is not None and hasattr(ai_engine_mod, "RESERVA_DE"):
        return ai_engine_mod.RESERVA_DE.get(nome)
    info = obter_info_provedor(nome)
    return info.reserva if info else None


def nome_do_provedor(nome: Any) -> str:
    """Nome do provedor para mostrar ao usuário (ex.: 'groq' -> 'Groq')."""
    import sys
    ai_engine_mod = sys.modules.get("ai_engine")
    if ai_engine_mod is not None and hasattr(ai_engine_mod, "NOMES_PROVEDORES"):
        return ai_engine_mod.NOMES_PROVEDORES.get(nome, str(nome) if nome is not None else "")
    info = obter_info_provedor(nome)
    if info is not None:
        return info.nome_exibicao
    return str(nome) if nome is not None else ""


def erro_http_aciona_plano_b(codigo: Any) -> bool:
    """True se o código HTTP indica falha temporária do serviço."""
    return isinstance(codigo, int) and (
        codigo in CODIGOS_HTTP_PLANO_B or codigo >= 500
    )


def validar_registro_provedores(registro: Optional[Dict[str, InfoProvedor]] = None) -> None:
    """Valida as regras e invariantes de integridade do registro de provedores.

    Invariantes obrigatórios de segurança e privacidade:
    1. O registro não pode ser vazio e deve conter o provedor local ('local').
    2. O provedor local nunca pode ser nuvem ('eh_nuvem' deve ser False).
    3. O provedor local nunca pode ter verificador nem reserva (nada sai do computador).
    4. Nenhum provedor pode ter a si mesmo como verificador (verificação cruzada estrita).
    5. Nenhum provedor pode ter a si mesmo como reserva.
    6. Se houver verificador, ele deve existir no registro e ser um serviço de nuvem.
    7. Se houver reserva, ela deve existir no registro e ser um serviço de nuvem.
    8. Apenas serviços de nuvem podem ter verificador cruzado e reserva de failover.
    """
    reg = REGISTRO_PROVEDORES if registro is None else registro
    if not isinstance(reg, dict) or not reg:
        raise ValueError("O registro de provedores não pode ser vazio.")

    if PROVEDOR_LOCAL not in reg:
        raise ValueError(f"O registro deve conter o provedor local '{PROVEDOR_LOCAL}'.")

    local_info = reg[PROVEDOR_LOCAL]
    if local_info.eh_nuvem:
        raise ValueError("O provedor local não pode ser classificado como nuvem.")
    if local_info.verificador is not None:
        raise ValueError("O provedor local não pode ter verificador cruzado.")
    if local_info.reserva is not None:
        raise ValueError("O provedor local não pode ter reserva de failover.")

    for ident, info in reg.items():
        if not isinstance(info, InfoProvedor):
            raise ValueError(f"Entrada inválida no registro para '{ident}': deve ser InfoProvedor.")
        if info.identificador != ident:
            raise ValueError(
                f"Identificador divergente no registro: chave='{ident}', info='{info.identificador}'."
            )
        if not info.nome_exibicao or not isinstance(info.nome_exibicao, str):
            raise ValueError(f"Nome de exibição inválido para o provedor '{ident}'.")

        if info.verificador is not None:
            if not info.eh_nuvem:
                raise ValueError(
                    f"Apenas serviços de nuvem podem ter verificador: '{ident}' não é nuvem."
                )
            if info.verificador == ident:
                raise ValueError(
                    f"Verificação cruzada inválida: provedor '{ident}' aponta para si mesmo."
                )
            if info.verificador not in reg:
                raise ValueError(
                    f"Verificador '{info.verificador}' de '{ident}' não está no registro."
                )
            if not reg[info.verificador].eh_nuvem:
                raise ValueError(
                    f"Verificador '{info.verificador}' de '{ident}' deve ser um serviço de nuvem."
                )

        if info.reserva is not None:
            if not info.eh_nuvem:
                raise ValueError(
                    f"Apenas serviços de nuvem podem ter reserva: '{ident}' não é nuvem."
                )
            if info.reserva == ident:
                raise ValueError(
                    f"Reserva inválida: provedor '{ident}' aponta para si mesmo."
                )
            if info.reserva not in reg:
                raise ValueError(
                    f"Reserva '{info.reserva}' de '{ident}' não está no registro."
                )
            if not reg[info.reserva].eh_nuvem:
                raise ValueError(
                    f"Reserva '{info.reserva}' de '{ident}' deve ser um serviço de nuvem."
                )


# Executa validação de integridade na inicialização do módulo.
validar_registro_provedores(REGISTRO_PROVEDORES)
