"""Prompt com papéis (tarefa 16): a mesma conversa, montada de outro jeito.

Hoje o chat local manda tudo num bloco só, com o papel "user": regras, nome,
histórico e pergunta. Este módulo recebe esse bloco pronto (o texto do
`main.preparar_contexto`) e o separa em mensagens com papéis:

- "sistema": as regras e o nome vão no papel "system"; o histórico e a pergunta
  seguem juntos, iguais a hoje, no papel "user";
- "turnos": além disso, cada mensagem antiga vira um turno de verdade
  ("user" ou "assistant") e a pergunta atual fica sozinha no último turno;
- "guiada": "turnos" mais uma orientação curta depois das regras (3ª tentativa, 25/12/2026).

Módulo puro: sem disco, sem rede e sem modelo. O QUANTUM em uso NÃO o importa;
só a medição (`ferramentas/avaliar_papeis.py`) usa. Desenho e critério: docs/item16_prompt_papeis.md.
"""

import re

VERSOES = ("sistema", "turnos", "guiada")

# Escrita depois da 1ª medição: "turnos" respondia curto demais e lia "sua" como "do QUANTUM".
ORIENTACAO = (
    "\n\nCOMO RESPONDER NESTA CONVERSA: ao explicar ciência, diga o nome do fenômeno ou processo e "
    "como ele acontece, num parágrafo curto, a não ser que o usuário peça outro tamanho. Palavras "
    'como "ele", "sua" e "isso" costumam falar do último assunto da conversa; só fale de você '
    "quando a pergunta for sobre o QUANTUM."
)

# Dentro de uma mensagem, toda linha depois da primeira começa com "  │ ". Por isso
# um título destes no começo da linha é sempre o do main.py, nunca texto do usuário.
_TITULO_HISTORICO = "\n\nHISTÓRICO RECENTE:\n"
_TITULO_ATUAL = "\n\nAGORA RESPONDA A MENSAGEM ATUAL DO USUÁRIO:\n"
_SEM_HISTORICO = "- Nenhuma mensagem anterior."
_FIM = "\nQUANTUM: "
_CONTINUACAO = "  │ "
_LINHA_MENSAGEM = re.compile(
    r"- (?P<papel>Usuário|Sistema|QUANTUM \((?P<estado>[^)]*)\)): (?P<texto>.*)"
)


def _ler_mensagens(bloco):
    """[(papel, estado, texto)] do bloco, ou None se alguma linha for estranha."""
    mensagens = []
    for linha in bloco.split("\n"):
        if linha.startswith(_CONTINUACAO) and mensagens:
            mensagens[-1][2].append(linha[len(_CONTINUACAO):])
            continue
        achado = _LINHA_MENSAGEM.fullmatch(linha)
        if achado is None:
            return None
        mensagens.append((achado["papel"], achado["estado"], [achado["texto"]]))
    return [(papel, estado, "\n".join(linhas)) for papel, estado, linhas in mensagens]


def _em_turnos(regras, historico, atual):
    antigas = [] if historico == _SEM_HISTORICO else _ler_mensagens(historico)
    pergunta = _ler_mensagens(atual)
    if antigas is None or pergunta is None or len(pergunta) != 1:
        return None

    turnos, estados = [], []
    for papel, estado, texto in antigas:
        if estado is not None:
            estados.append(estado)
            turnos.append({"role": "assistant", "content": texto})
        elif papel == "Sistema":
            # Registro interno: é dado, não regra. Nunca vai no papel "system".
            turnos.append({"role": "user", "content": f"(registro da conversa) {texto}"})
        else:
            turnos.append({"role": "user", "content": texto})

    # As regras 10 a 12 falam do "HISTÓRICO RECENTE" e das respostas marcadas. As marcas
    # ficam aqui, e não dentro dos turnos, para o modelo não as copiar nas respostas.
    if turnos:
        regras += (
            "\n\nHISTÓRICO RECENTE: são as mensagens anteriores desta conversa, que vêm a seguir."
        )
    if estados:
        marcas = "; ".join(f"{n}ª {estado}" for n, estado in enumerate(estados, start=1))
        regras += f"\nEstado das suas respostas anteriores, da mais antiga à mais nova: {marcas}."
    return [
        {"role": "system", "content": regras},
        *turnos,
        {"role": "user", "content": pergunta[0][2]},
    ]


def montar_mensagens(contexto, versao):
    """Mensagens com papéis, ou None se `contexto` não for o bloco do chat.

    None quer dizer "não mexa": quem chama envia o texto original.
    """
    if versao not in VERSOES:
        raise ValueError(f"Versão desconhecida: {versao!r}.")
    if not isinstance(contexto, str):
        return None
    regras, titulo, resto = contexto.partition(_TITULO_HISTORICO)
    historico, titulo_atual, atual = resto.partition(_TITULO_ATUAL)
    if not (regras.strip() and titulo and titulo_atual and atual.endswith(_FIM)):
        return None
    if versao == "sistema":
        return [
            {"role": "system", "content": regras},
            {"role": "user", "content": titulo.lstrip("\n") + resto},
        ]
    mensagens = _em_turnos(regras, historico, atual.removesuffix(_FIM))
    if versao == "guiada" and mensagens is not None:
        mensagens[0]["content"] += ORIENTACAO
    return mensagens


class ClienteComPapeis:
    """Cliente do Ollama que troca o bloco único por mensagens com papéis.

    Só muda `messages`; modelo, temperatura, janela e pensamento passam iguais.
    """

    def __init__(self, cliente, versao):
        if versao not in VERSOES:
            raise ValueError(f"Versão desconhecida: {versao!r}.")
        self._cliente = cliente
        self._versao = versao
        self.convertidas = 0
        self.sem_conversao = 0

    def chat(self, **argumentos):
        mensagens = argumentos.get("messages") or []
        novas = None
        if len(mensagens) == 1 and mensagens[0].get("role") == "user":
            novas = montar_mensagens(mensagens[0].get("content"), self._versao)
        if novas is None:
            self.sem_conversao += 1
        else:
            self.convertidas += 1
            argumentos["messages"] = novas
        return self._cliente.chat(**argumentos)
