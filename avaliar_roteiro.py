"""Roda o roteiro_avaliacao.md automaticamente no loop real do main.py.

Uso:
    python avaliar_roteiro.py qwen3:1.7b
    python avaliar_roteiro.py gemini
    python avaliar_roteiro.py mistral
    python avaliar_roteiro.py nuvem      (Ollama Cloud)
    python avaliar_roteiro.py groq

Tudo roda no mesmo processo: o input() e o print() do main.py são trocados
por versões que leem as mensagens do roteiro e guardam a saída. A memória e
os fatos usam arquivos temporários e vazios; quantum_memory.jsonl e
quantum_facts.json nunca são abertos.
"""

import builtins
import datetime
import os
import re
import sys
import tempfile
import time
from unittest.mock import patch

import main
from ai_engine import nome_modelo_ollama_valido
from memory import Memory

PASTA_PROJETO = os.path.dirname(os.path.abspath(__file__))
ROTEIRO = os.path.join(PASTA_PROJETO, "roteiro_avaliacao.md")
PASTA_SAIDA = os.path.join(PASTA_PROJETO, "avaliacoes")

# O plano gratuito do Gemini limita quantos pedidos cabem por minuto, e no
# modo Gemini cada mensagem pode virar dois pedidos (resposta e
# verificação). Uma pausa entre as mensagens evita bater nesse limite.
PAUSA_ENTRE_MENSAGENS_GEMINI = 15  # segundos
# O plano gratuito da Mistral aceita cerca de 1 pedido por segundo.
PAUSA_ENTRE_MENSAGENS_MISTRAL = 2  # segundos
# O plano grátis do Ollama Cloud aceita 1 pedido por vez, e o roteiro já
# manda um de cada vez: não precisa de pausa.
PAUSA_ENTRE_MENSAGENS_NUVEM = 0  # segundos
# O plano grátis do Groq aceita 8 mil tokens por minuto, e cada mensagem do
# roteiro (contexto + resposta + raciocínio) pode passar de 2 mil.
PAUSA_ENTRE_MENSAGENS_GROQ = 20  # segundos

# Serviços de nuvem que o roteiro sabe avaliar:
# nome no comando -> (nome nas mensagens, pausa, variável da chave).
NUVENS = {
    "gemini": ("Gemini", PAUSA_ENTRE_MENSAGENS_GEMINI, "GEMINI_API_KEY"),
    "mistral": ("Mistral", PAUSA_ENTRE_MENSAGENS_MISTRAL, "MISTRAL_API_KEY"),
    "nuvem": ("Ollama Cloud", PAUSA_ENTRE_MENSAGENS_NUVEM, "OLLAMA_API_KEY"),
    "groq": ("Groq", PAUSA_ENTRE_MENSAGENS_GROQ, "GROQ_API_KEY"),
}
# Nome no comando -> nome do provedor no AIEngine, quando são diferentes.
PROVEDOR_DO_COMANDO = {"nuvem": "ollama_nuvem"}

_LINHA_CASO = re.compile(r"^\|\s*[A-Z]\d+\s*\|\s*(?P<digite>.*?)\s*\|")
_TRECHO_CODIGO = re.compile(r"`([^`]+)`")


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


def nome_do_arquivo(modelo, data):
    seguro = re.sub(r"[^a-z0-9.\-_]", "-", modelo.lower())
    return f"{data:%Y-%m-%d}_{seguro}.txt"


def caminho_livre(pasta, nome):
    """Não apaga uma rodada anterior do mesmo dia: usa _2, _3, ..."""
    caminho = os.path.join(pasta, nome)
    base, extensao = os.path.splitext(caminho)
    numero = 2
    while os.path.exists(caminho):
        caminho = f"{base}_{numero}{extensao}"
        numero += 1
    return caminho


def executar_roteiro(modelo, mensagens, pasta_saida=PASTA_SAIDA,
                     criar_engine=None, data=None, eco=print,
                     pausa=None, dormir=time.sleep):
    """Roda as mensagens no main.main() e salva o resultado.

    Devolve (caminho_do_arquivo, tempo_medio_em_segundos).
    """
    nuvem = NUVENS.get(modelo)
    if nuvem is None and not nome_modelo_ollama_valido(modelo):
        raise ErroAvaliacao(
            f"Nome de modelo inválido: {modelo!r}. Exemplo: qwen3:1.7b"
        )
    criar_engine = criar_engine or main.AIEngine
    data = data or datetime.date.today()
    if pausa is None:
        pausa = nuvem[1] if nuvem else 0
    estado = {"limite_nuvem": False, "enviadas": 0}

    linhas = []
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
        fechar_mensagem_anterior()
        if estado["limite_nuvem"]:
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
        # O 429 de outro serviço (pesquisa web no B4, Gemini no F4) deixa
        # aquele caso sem nota e o resto do roteiro continua.
        if nuvem and "HTTP 429" in texto and nuvem[0] in texto:
            estado["limite_nuvem"] = True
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
        with (
            patch.object(main, "Memory", lambda: Memory(arquivo_memoria)),
            patch.object(main, "FACTS_FILE", arquivo_fatos),
            patch.object(main, "AIEngine", engine_com_modelo),
            patch.object(main, "print", print_falso, create=True),
            patch.object(builtins, "input", input_falso),
        ):
            interrompida = None
            try:
                main.main()
            except KeyboardInterrupt:
                fechar_mensagem_anterior()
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
    caminho = caminho_livre(pasta_saida, nome_do_arquivo(modelo, data))
    with open(caminho, "w", encoding="utf-8") as arquivo:
        arquivo.write("\n".join(linhas) + "\n")
    return caminho, media


def principal(argumentos):
    if len(argumentos) != 1:
        print("Uso: python avaliar_roteiro.py <modelo>   (ex.: qwen3:1.7b, nuvem, groq, gemini ou mistral)")
        return 2
    try:
        caminho, media = executar_roteiro(argumentos[0], ler_mensagens())
    except ErroAvaliacao as erro:
        print(f"⚠️ {erro}")
        return 1
    print(f"\nSaída salva em: {caminho}")
    print(f"Tempo médio por resposta: {media:.1f} s")
    return 0


if __name__ == "__main__":
    sys.exit(principal(sys.argv[1:]))
