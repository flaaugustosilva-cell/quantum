"""
Teste do Gemini, passo a passo.

Não altera nenhum arquivo do projeto e NUNCA mostra a sua chave.

Uso (na pasta do projeto, com o ambiente virtual ativo):

    python testar_gemini.py
"""

import os
import time
from importlib import metadata

import ai_engine
from ai_engine import ErroProvedor, GeminiProvider


def titulo(texto):
    print()
    print(f"--- {texto} ---")


def main():
    print("=" * 56)
    print("TESTE DO GEMINI")
    print("=" * 56)

    # --------------------------------------------------------
    # 1. Chave
    # --------------------------------------------------------
    titulo("1. Chave de API")

    chave = os.getenv("GEMINI_API_KEY")

    if not chave:
        print("✗ GEMINI_API_KEY não encontrada neste terminal.")
        print("  No PowerShell, para esta janela:")
        print('    $env:GEMINI_API_KEY = "cole_sua_chave_aqui"')
        print("  Depois rode este teste de novo.")
        return

    print(f"✓ Chave encontrada ({len(chave)} caracteres).")

    # --------------------------------------------------------
    # 2. Biblioteca
    # --------------------------------------------------------
    titulo("2. Biblioteca google-genai")

    try:
        versao = metadata.version("google-genai")
    except Exception:
        versao = "não instalada"

    print(f"Versão instalada: {versao}")

    provedor = GeminiProvider()
    status = provedor.status()

    if not status["ativo"]:
        print(f"✗ {status['motivo']}")
        return

    print("✓ Cliente criado e com suporte à chamada 'interactions'.")

    # --------------------------------------------------------
    # 3. Modelos que a chave enxerga
    # --------------------------------------------------------
    titulo("3. Modelos disponíveis para a sua chave")

    try:
        nomes = []

        for modelo in provedor.client.models.list():
            nome = getattr(modelo, "name", "") or ""
            nome = nome.replace("models/", "")

            if nome.startswith("gemini"):
                nomes.append(nome)

        nomes = sorted(set(nomes))

        if nomes:
            for nome in nomes:
                marca = "   <-- configurado no QUANTUM" if nome == ai_engine.GEMINI_MODELO else ""
                print(f"  {nome}{marca}")
        else:
            print("  (nenhum modelo gemini listado)")

        if ai_engine.GEMINI_MODELO not in nomes:
            print()
            print(f"⚠️ O modelo '{ai_engine.GEMINI_MODELO}' NÃO está na lista.")
            print("  Escolha um nome da lista e troque GEMINI_MODELO")
            print("  no topo do ai_engine.py.")

    except Exception as erro:
        print(f"⚠️ Não consegui listar os modelos: {type(erro).__name__}: {erro}")
        print("  (isso não impede a chamada de teste abaixo)")

    # --------------------------------------------------------
    # 4. Chamada real
    # --------------------------------------------------------
    titulo(f"4. Chamada de teste ({ai_engine.GEMINI_MODELO})")

    perguntas = [
        "Responda apenas com a palavra: ok",
        "O que é um átomo? Responda em português, em no máximo 3 frases.",
    ]

    falhas = 0

    for pergunta in perguntas:

        inicio = time.time()

        try:
            resposta = provedor.gerar_resposta(pergunta)

        except ErroProvedor as erro:
            print(f"✗ {erro}")

            # O parâmetro store=False pode ser recusado pelo servidor.
            if "400" in str(erro) and ai_engine.GEMINI_NAO_GUARDAR:
                print()
                print("  Vou tentar de novo SEM o parâmetro store=False...")

                ai_engine.GEMINI_NAO_GUARDAR = False

                try:
                    resposta = provedor.gerar_resposta(pergunta)
                    print("  ✓ Funcionou sem ele. Em ai_engine.py, mude")
                    print("    GEMINI_NAO_GUARDAR = True  para  False")
                except ErroProvedor as erro2:
                    print(f"  ✗ {erro2}")
                    falhas += 1
                    print()
                    continue
            else:
                # Não para o teste: tenta a próxima pergunta.
                falhas += 1
                print()
                continue

        tempo = time.time() - inicio

        print(f"✓ Pergunta: {pergunta}")
        print(f"  Resposta ({tempo:.1f} s): {resposta}")
        print()

    if falhas == 0:
        print("Tudo certo: o Gemini está funcionando no QUANTUM.")
        print("No QUANTUM, use o comando:  usar gemini")
    else:
        print(f"{falhas} de {len(perguntas)} chamadas falharam.")
        print("Erros 503 e de conexão costumam ser temporários:")
        print("espere um minuto e rode o teste de novo.")


if __name__ == "__main__":
    main()