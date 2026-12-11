#!/bin/bash
# Início explícito no Codespace. Nenhuma chave de serviço é necessária.
set -eu
cd "$(dirname "$0")"
if [ -z "${CODESPACES:-}" ]; then echo 'Use o terminal do GitHub Codespaces.'; exit 1; fi
unset OLLAMA_API_KEY GROQ_API_KEY TAVILY_API_KEY
export OLLAMA_HOST=127.0.0.1:11434 OLLAMA_NO_CLOUD=1
python -c 'import ollama, httpx, psutil' || { echo 'Aguarde a instalação das dependências.'; exit 1; }
if ollama list >/dev/null 2>&1; then echo 'Já existe um serviço de modelos. Confira o terminal aberto.'; exit 1; fi
ollama serve >/dev/null 2>&1 &
servidor=$!
trap 'kill "$servidor" 2>/dev/null || true' EXIT
for i in {1..40}; do
  kill -0 "$servidor" || exit 1
  if ollama list >/dev/null 2>&1; then break; fi
  sleep 1
done
ollama list >/dev/null 2>&1 || { echo 'O modelo não iniciou. Feche e tente novamente.'; exit 1; }
ollama show gemma3:1b >/dev/null 2>&1 || ollama pull gemma3:1b
echo 'Para conversar, digite primeiro: usar modelo gemma3:1b'
echo 'Ambiente remoto. Não envie dados pessoais. Para encerrar, digite sair.'
python main.py
