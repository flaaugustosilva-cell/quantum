"""Prompt com papéis (tarefa 16): o bloco do chat local vira uma conversa de verdade.

O `main.preparar_contexto` monta um texto só, com regras, nome, histórico e pergunta. Aqui
esse texto é separado em mensagens: regras em "system", cada mensagem antiga no seu turno
("user" ou "assistant") e a pergunta atual sozinha no fim. Quem chama é o `OllamaProvider`,
só no chat local. Módulo puro: sem disco, sem rede e sem modelo.
Desenho, medição e critério: docs/item16_prompt_papeis.md.
"""

import re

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

# Acima da janela (4096 tokens), o Ollama corta os turnos mais antigos e guarda as regras; as
# marcas "1ª, 2ª..." passariam a apontar para a resposta errada. Bem antes disso, com folga
# para o português (cerca de 3 letras por token), a conversa fica no bloco único.
LIMITE_CARACTERES = 8000

# Medida junto com os turnos: sem ela o modelo respondia curto demais. Mudou, meça de novo.
ORIENTACAO = (
    "\n\nCOMO RESPONDER NESTA CONVERSA: ao explicar ciência, diga o nome do fenômeno ou processo e "
    "como ele acontece, num parágrafo curto, a não ser que o usuário peça outro tamanho. Palavras "
    'como "ele", "sua" e "isso" costumam falar do último assunto da conversa; só fale de você '
    "quando a pergunta for sobre o QUANTUM."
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


def montar_mensagens(contexto):
    """Mensagens com papéis, ou None se `contexto` não for o bloco do chat ou for longo demais.

    None quer dizer "não mexa": quem chama envia o texto original.
    """
    if not isinstance(contexto, str) or len(contexto) > LIMITE_CARACTERES:
        return None
    regras, titulo, resto = contexto.partition(_TITULO_HISTORICO)
    historico, titulo_atual, atual = resto.partition(_TITULO_ATUAL)
    if not (regras.strip() and titulo and titulo_atual and atual.endswith(_FIM)):
        return None
    antigas = [] if historico == _SEM_HISTORICO else _ler_mensagens(historico)
    pergunta = _ler_mensagens(atual.removesuffix(_FIM))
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
        {"role": "system", "content": regras + ORIENTACAO},
        *turnos,
        {"role": "user", "content": pergunta[0][2]},
    ]
