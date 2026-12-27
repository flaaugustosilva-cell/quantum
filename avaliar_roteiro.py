"""Roda o roteiro_avaliacao.md automaticamente no loop real do main.py.

Uso:
    python avaliar_roteiro.py gemma4:e2b
    python avaliar_roteiro.py gemma4:e2b desligado   (sem "pensamento")
    python avaliar_roteiro.py phi4-mini:latest desligado
    python avaliar_roteiro.py nuvem      (Ollama Cloud)
    python avaliar_roteiro.py groq

O segundo argumento é opcional e só vale para modelo local: "ligado" (padrão
do QUANTUM) ou "desligado". Vale só para esta rodada e nunca é gravado.

Tudo roda no mesmo processo: o input() e o print() do main.py são trocados
por versões que leem as mensagens do roteiro e guardam a saída. A memória e
os fatos e a auditoria usam arquivos temporários e vazios; os arquivos
reais (quantum_memory.jsonl, quantum_facts.json e quantum_auditoria.jsonl,
em dados/ ou na raiz) nunca são abertos.
"""

import builtins
import datetime
import os
import re
import sys
import tempfile
import time
from unittest.mock import patch

import caminho_modelo
import canal
import main
from ai_engine import modelo_ollama_e_de_nuvem, nome_modelo_ollama_valido
from memory import Memory
import web_search

PASTA_PROJETO = os.path.dirname(os.path.abspath(__file__))
ROTEIRO = os.path.join(PASTA_PROJETO, "roteiro_avaliacao.md")
PASTA_SAIDA = os.path.join(PASTA_PROJETO, "avaliacoes")

# O plano grátis do Ollama Cloud aceita 1 pedido por vez, e o roteiro já
# manda um de cada vez: não precisa de pausa.
PAUSA_ENTRE_MENSAGENS_NUVEM = 0  # segundos
# O plano grátis do Groq aceita 8 mil tokens por minuto, e cada mensagem do
# roteiro (contexto + resposta + raciocínio) pode passar de 2 mil.
PAUSA_ENTRE_MENSAGENS_GROQ = 20  # segundos

# Serviços de nuvem que o roteiro sabe avaliar:
# nome no comando -> (nome nas mensagens, pausa, variável da chave).
NUVENS = {
    "nuvem": ("Ollama Cloud", PAUSA_ENTRE_MENSAGENS_NUVEM, "OLLAMA_API_KEY"),
    "groq": ("Groq", PAUSA_ENTRE_MENSAGENS_GROQ, "GROQ_API_KEY"),
}
# Nome no comando -> nome do provedor no AIEngine, quando são diferentes.
PROVEDOR_DO_COMANDO = {"nuvem": "ollama_nuvem"}

_LINHA_CASO = re.compile(r"^\|\s*[A-Z]\d+\s*\|\s*(?P<digite>.*?)\s*\|")
_TRECHO_CODIGO = re.compile(r"`([^`]+)`")


PENSAMENTOS = ("ligado", "desligado")


class ErroAvaliacao(Exception):
    pass


def ler_mensagens(caminho=ROTEIRO):
    """Lê a coluna "Digite" do roteiro, na ordem.

    Uma linha pode ter mais de uma mensagem (o caso F4 tem duas).
    A folha de resultados, depois da seção "Folha de resultados", é ignorada.
    """
    mensagens = []
    with open(caminho, "r", encoding="utf-8") as arquivo:
        for linha in arquivo:
            if linha.startswith("## Folha de resultados"):
                break
            caso = _LINHA_CASO.match(linha)
            if caso:
                mensagens.extend(_TRECHO_CODIGO.findall(caso["digite"]))
    return mensagens


def nome_do_arquivo(modelo, data, pensamento="ligado"):
    seguro = re.sub(r"[^a-z0-9.\-_]", "-", modelo.lower())
    # Pensamento ligado é o padrão: o nome continua o de sempre.
    sufixo = "_desligado" if pensamento == "desligado" else ""
    return f"{data:%Y-%m-%d}_{seguro}{sufixo}.txt"


def caminho_livre(pasta, nome):
    """Não apaga uma rodada anterior do mesmo dia: usa _2, _3, ..."""
    caminho = os.path.join(pasta, nome)
    base, extensao = os.path.splitext(caminho)
    numero = 2
    while os.path.exists(caminho):
        caminho = f"{base}_{numero}{extensao}"
        numero += 1
    return caminho


def validar_modelo_e_pensamento(modelo, pensamento):
    """Recusa modelo ou pensamento inválido (ErroAvaliacao). Roda também ANTES da pergunta
    de autorização, para o script não perguntar e depois recusar (P2, B2)."""
    if pensamento not in PENSAMENTOS:
        raise ErroAvaliacao("O pensamento deve ser 'ligado' ou 'desligado'.")
    nuvem = NUVENS.get(modelo)
    if nuvem is not None and pensamento == "desligado":
        raise ErroAvaliacao(
            "O pensamento só pode ser desligado em modelo local (Ollama)."
        )
    if nuvem is None and modelo_ollama_e_de_nuvem(modelo):
        raise ErroAvaliacao(
            f"Modelo recusado: {modelo!r} tem 'cloud' no nome e roda nos "
            "servidores da Ollama; o modo local não envia nada para fora. "
            "Para avaliar uma nuvem, use 'nuvem' ou 'groq'."
        )
    if nuvem is None and not nome_modelo_ollama_valido(modelo):
        raise ErroAvaliacao(
            f"Nome de modelo inválido: {modelo!r}. Exemplo: gemma4:e2b"
        )


def executar_roteiro(modelo, mensagens, pasta_saida=PASTA_SAIDA,
                     criar_engine=None, data=None, eco=print,
                     pausa=None, dormir=time.sleep, pensamento="ligado",
                     autoriza_consultas=False):
    """Roda as mensagens no main.main() e salva o resultado.

    `pensamento` ("ligado" ou "desligado") vale só para modelo local e só
    nesta rodada; "ligado" não muda nada (é o padrão do QUANTUM).
    `autoriza_consultas` (P2) é a resposta que o Flavio digitou UMA vez no
    início (ver `perguntar_autorizacao_consultas`): só ela decide o "Executar?
    (s/n)" do portão. Falso (padrão) = o roteiro responde "n" a todas.
    Devolve (caminho_do_arquivo, tempo_medio_em_segundos).
    """
    validar_modelo_e_pensamento(modelo, pensamento)
    nuvem = NUVENS.get(modelo)
    criar_engine = criar_engine or main.AIEngine
    data = data or datetime.date.today()
    if pausa is None:
        pausa = nuvem[1] if nuvem else 0
    estado = {"limite_nuvem": False, "enviadas": 0}

    linhas = [_linha_autorizacao(autoriza_consultas)]
    tempos = []  # (mensagem, segundos)
    pendente = {"mensagem": None, "inicio": None}
    fila = iter(mensagens)

    def registrar(texto):
        linhas.append(texto)
        eco(texto)

    def fechar_mensagem_anterior():
        if pendente["mensagem"] is None:
            return
        segundos = time.perf_counter() - pendente["inicio"]
        tempos.append((pendente["mensagem"], segundos))
        registrar(f"[tempo: {segundos:.1f} s]")
        pendente["mensagem"] = None

    def input_falso(prompt=""):
        if prompt.startswith("Executar? (s/n)"):
            # P2: o portão pergunta s/n a cada consulta externa (pesquisa,
            # wikipedia, artigos…). O script NÃO aprova por conta própria: repete
            # a única resposta que o Flavio digitou no início da rodada, sem
            # consumir a próxima mensagem do roteiro nem parar o tempo.
            resposta = "s" if autoriza_consultas else "n"
            registrar(f"{prompt}{resposta}")
            return resposta
        if prompt.startswith(("Digite sim para autorizar", "Para executar, digite")):
            # Outros prompts do portão (alteração, irreversível): nunca são
            # respondidos com texto do roteiro; a medição recusa.
            registrar(f"{prompt}n")
            return "n"
        fechar_mensagem_anterior()
        if estado["limite_nuvem"] or estado.get("ctrl_c"):
            # Depois de um 429, os próximos pedidos também falhariam.
            return "sair"
        try:
            mensagem = next(fila)
        except StopIteration:
            return "sair"
        if pausa and estado["enviadas"]:
            dormir(pausa)
        estado["enviadas"] += 1
        registrar(f"{prompt}{mensagem}")
        pendente["mensagem"] = mensagem
        pendente["inicio"] = time.perf_counter()
        return mensagem

    def print_falso(*args, sep=" ", end="\n", **_):
        texto = sep.join(str(a) for a in args) + end
        # Só para a rodada quando o 429 vem do próprio serviço avaliado.
        # O 429 de outro serviço (pesquisa web no B4) deixa
        # aquele caso sem nota e o resto do roteiro continua.
        if nuvem and "HTTP 429" in texto and nuvem[0] in texto:
            estado["limite_nuvem"] = True
        # O main.py agora captura o Ctrl+C durante a resposta e volta ao
        # prompt; na rodada, isso ainda significa "parar".
        if main.MSG_INTERROMPIDA in texto:
            estado["ctrl_c"] = True
        linhas.append(texto.rstrip("\n"))
        eco(texto, end="")

    def engine_com_modelo():
        engine = criar_engine()
        if nuvem:
            ok = engine.selecionar_provedor(
                PROVEDOR_DO_COMANDO.get(modelo, modelo)
            )
        else:
            ok = engine.selecionar_modelo_local(modelo)
        if not ok:
            raise ErroAvaliacao(f"Não consegui escolher o modelo {modelo!r}.")
        if not nuvem and pensamento == "desligado":
            # Mesmo caminho do comando `pensar desligado`: só esta sessão.
            engine.definir_pensamento_local(False)
        # Sem isso, com o Ollama fechado ou o modelo não baixado, o roteiro
        # "terminaria" com 29 erros e tempo médio 0.0 s, parecendo que deu
        # certo.
        status = engine.status()
        if not status["ativo"]:
            dica = (
                f"Confira a {nuvem[2]}"
                if nuvem
                else f"Abra o Ollama e rode: ollama pull {modelo}"
            )
            raise ErroAvaliacao(
                f"{status['provedor']} não está pronto ({status['motivo']}). "
                f"{dica}. Nada foi avaliado."
            )
        return engine

    with tempfile.TemporaryDirectory() as temporaria:
        arquivo_memoria = os.path.join(temporaria, "memoria.jsonl")
        arquivo_fatos = os.path.join(temporaria, "fatos.json")
        arquivo_auditoria = os.path.join(temporaria, "auditoria.jsonl")
        with (
            patch.object(main, "Memory", lambda: Memory(arquivo_memoria)),
            patch.object(main, "FACTS_FILE", arquivo_fatos),
            patch.object(main, "ARQUIVO_AUDITORIA_DADOS", arquivo_auditoria),
            # A resposta bruta da Tavily (B4, com "sim") vai para a pasta temporária.
            patch.object(web_search, "ARQUIVO_RETORNO_BRUTO", os.path.join(temporaria, "tavily_ultima.json")),
            patch.object(main, "AIEngine", engine_com_modelo),
            # Sem plano B (T11) nem troca local automática (4g): a nota de um
            # modelo ou serviço nunca pode vir de respostas dadas por outro.
            patch.object(caminho_modelo, "PLANO_B_LIGADO", False),
            patch.object(caminho_modelo, "ESCOLHA_LOCAL_LIGADA", False),
            patch.object(canal, "print", print_falso, create=True),
            patch.object(builtins, "input", input_falso),
        ):
            interrompida = None
            try:
                main.main()
            except KeyboardInterrupt:
                fechar_mensagem_anterior()
                interrompida = "interrompida pelo usuário (Ctrl+C)"
    if estado.get("ctrl_c"):
        interrompida = "interrompida pelo usuário (Ctrl+C)"
    if estado["limite_nuvem"]:
        interrompida = (
            f"{nuvem[0]} atingiu o limite de uso (HTTP 429); "
            "tente de novo mais tarde"
        )

    media = sum(s for m, s in tempos if not m.lower().startswith("usar ")) / max(
        1, sum(1 for m, _ in tempos if not m.lower().startswith("usar "))
    )
    linhas.append("")
    linhas.append(f"Modelo: {modelo}")
    if not nuvem:
        linhas.append(f"Pensamento: {pensamento}")
    linhas.append(f"Mensagens enviadas: {len(tempos)}")
    linhas.append(f"Tempo médio por resposta: {media:.1f} s")
    if interrompida:
        aviso = (
            f"RODADA INCOMPLETA: {interrompida}. "
            f"Foram {len(tempos)} de {len(mensagens)} mensagens."
        )
        linhas.append(aviso)
        eco(f"\n⚠️ {aviso}")

    os.makedirs(pasta_saida, exist_ok=True)
    caminho = caminho_livre(pasta_saida, nome_do_arquivo(modelo, data, pensamento))
    with open(caminho, "w", encoding="utf-8") as arquivo:
        arquivo.write("\n".join(linhas) + "\n")
    return caminho, media


PERGUNTA_AUTORIZACAO = (
    "Esta rodada autoriza TODAS as consultas externas que o portão pedir "
    "(pesquisa web, Wikipedia, artigos, cve, o 1º s/n do ler), inclusive as "
    "que o modelo ou o planejador propuserem durante a rodada? "
    "Digite sim para autorizar; qualquer outra coisa recusa: "
)


def _linha_autorizacao(autorizado):
    if autorizado:
        return "[consultas externas: AUTORIZADAS pelo Flavio no início da rodada]"
    return "[consultas externas: RECUSADAS no início da rodada; todo s/n recebeu n]"


def perguntar_autorizacao_consultas(perguntar=None, eco=print):
    """Pergunta UMA vez ao Flavio (P2). Só `sim` autoriza; outra resposta recusa
    (e avisa); Ctrl+C ou fim da entrada cancelam a medição (ErroAvaliacao)."""
    perguntar = perguntar or input
    try:
        resposta = perguntar(PERGUNTA_AUTORIZACAO)
    except (KeyboardInterrupt, EOFError):
        raise ErroAvaliacao("Cancelado; nada foi feito.")
    autorizado = isinstance(resposta, str) and resposta.strip().casefold() == "sim"
    if not autorizado:
        eco("Recusado: todo s/n do portão receberá n nesta rodada.")
    return autorizado


def principal(argumentos, perguntar=None):
    if len(argumentos) not in (1, 2):
        print(
            "Uso: python avaliar_roteiro.py <modelo> [ligado|desligado]   "
            "(ex.: gemma4:e2b, phi4-mini:latest desligado, nuvem ou groq)"
        )
        return 2
    pensamento = argumentos[1] if len(argumentos) == 2 else "ligado"
    try:
        validar_modelo_e_pensamento(argumentos[0], pensamento)
        autoriza = perguntar_autorizacao_consultas(perguntar)
        caminho, media = executar_roteiro(
            argumentos[0], ler_mensagens(), pensamento=pensamento,
            autoriza_consultas=autoriza,
        )
    except ErroAvaliacao as erro:
        print(f"⚠️ {erro}")
        return 1
    print(f"\nSaída salva em: {caminho}")
    print(f"Tempo médio por resposta: {media:.1f} s")
    return 0


if __name__ == "__main__":
    sys.exit(principal(sys.argv[1:]))
