# Versão fixa (U1): não usar "latest". Ao atualizar, troque o número e confira o build do Codespace.
FROM ollama/ollama:0.40.22 AS modelo
FROM python:3.14-trixie
COPY --from=modelo /usr/bin/ollama /usr/bin/ollama
COPY --from=modelo /usr/lib/ollama /usr/lib/ollama
ENV OLLAMA_HOST=127.0.0.1:11434 OLLAMA_NO_CLOUD=1
