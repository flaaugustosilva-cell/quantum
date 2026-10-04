"""
Diagnóstico do modelo local (Ollama).

Envia a MESMA pergunta, com o contexto real do QUANTUM (prompt de
sistema + fatos + histórico recente), variando duas configurações:

  - thinking (o "pensar em voz baixa" do Qwen3) ligado ou desligado
  - temperature 0.3 ou 0.6

Para cada execução mostra tempo, tamanho do prompt, tokens gerados
e o motivo da parada. Não altera nenhum arquivo do projeto.

Uso (na pasta do projeto, com o ambiente virtual ativo):

    python diagnostico_ollama.py        # 2 execuções por configuração
    python diagnostico_ollama.py 1      # 1 execução por configuração
"""

import sys
import time

import ollama

from ai_engine import OLLAMA_NUM_CTX
from main import carregar_fatos, preparar_contexto
from memory import Memory


MODELO = "qwen3:0.6b"
PERGUNTA = "O que são elétrons?"

# Corta gerações descontroladas (laços de repetição) para o teste
# não demorar para sempre.
LIMITE_TOKENS = 1024

TIMEOUT = 240

CONFIGURACOES = [
    ("A) thinking padrão,       temp 0.3", {}, 0.3),
    ("B) thinking desligado,    temp 0.3", {"think": False}, 0.3),
    ("C) thinking padrão,       temp 0.6", {}, 0.6),
    ("D) thinking desligado,    temp 0.6", {"think": False}, 0.6),
]


def numero(valor):
    return valor if isinstance(valor, (int, float)) else 0


def executar(cliente, contexto, extras, temperatura):
    inicio = time.time()

    try:
        resposta = cliente.chat(
            model=MODELO,
            messages=[{"role": "user", "content": contexto}],
            options={
                "temperature": temperatura,
                "num_ctx": OLLAMA_NUM_CTX,
                "num_predict": LIMITE_TOKENS
            },
            **extras
        )

    except TypeError:
        return None, (
            "a biblioteca ollama é antiga demais para 'think' "
            "(atualize com: pip install -U ollama)"
        )

    except Exception as erro:
        return None, f"erro: {erro}"

    tempo = time.time() - inicio

    mensagem = resposta["message"]

    conteudo = getattr(mensagem, "content", None) or ""
    pensamento = getattr(mensagem, "thinking", None) or ""

    gerados = numero(getattr(resposta, "eval_count", None))
    duracao_geracao = numero(getattr(resposta, "eval_duration", None)) / 1e9
    carga = numero(getattr(resposta, "load_duration", None)) / 1e9

    return {
        "tempo": tempo,
        "prompt": numero(getattr(resposta, "prompt_eval_count", None)),
        "gerados": gerados,
        "velocidade": gerados / duracao_geracao if duracao_geracao > 0 else 0,
        "parada": getattr(resposta, "done_reason", None) or "?",
        "carga": carga,
        "chars_resposta": len(conteudo),
        "chars_pensamento": len(pensamento),
        "think_no_texto": "<think>" in conteudo,
        "inicio_resposta": conteudo.strip()[:300],
    }, None


def main():
    execucoes = 2

    if len(sys.argv) > 1:
        try:
            execucoes = max(1, int(sys.argv[1]))
        except ValueError:
            pass

    memoria = Memory()
    memoria.carregar()
    fatos = carregar_fatos()

    contexto = preparar_contexto(PERGUNTA, fatos, memoria, provedor="local")

    cliente = ollama.Client(timeout=TIMEOUT)

    print("=" * 60)
    print("DIAGNÓSTICO DO OLLAMA")
    print("=" * 60)
    print(f"Modelo: {MODELO}")
    print(f"Pergunta: {PERGUNTA}")
    print(f"Contexto enviado: {len(contexto)} caracteres")
    print(f"num_ctx: {OLLAMA_NUM_CTX} | limite de geração: {LIMITE_TOKENS} tokens")
    print(f"Execuções por configuração: {execucoes}")
    print("(a primeira execução inclui o carregamento do modelo)")
    print()

    for nome, extras, temperatura in CONFIGURACOES:

        print(nome)

        for numero_execucao in range(1, execucoes + 1):

            dados, erro = executar(cliente, contexto, extras, temperatura)

            if erro:
                print(f"  #{numero_execucao}: {erro}")
                continue

            aviso = ""

            if dados["parada"] == "length":
                aviso = "  <-- ATINGIU O LIMITE (possível laço)"

            print(
                f"  #{numero_execucao}: "
                f"{dados['tempo']:.1f} s | "
                f"prompt {dados['prompt']:.0f} tok | "
                f"gerados {dados['gerados']:.0f} tok "
                f"({dados['velocidade']:.1f} tok/s) | "
                f"parou: {dados['parada']} | "
                f"resposta {dados['chars_resposta']} car. | "
                f"thinking {dados['chars_pensamento']} car. | "
                f"carga {dados['carga']:.1f} s"
                f"{aviso}"
            )

            if dados["think_no_texto"]:
                print("      (a resposta contém <think> no texto)")

            print(f"      início: {dados['inicio_resposta']!r}")

        print()

    print("Fim do diagnóstico.")


if __name__ == "__main__":
    main()