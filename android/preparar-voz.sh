#!/bin/sh
# Baixa o modelo que confere a chamada (Vosk pequeno em português, Apache-2.0), confere o SHA-256 e põe a parte usada em
# android/voz, que não vai ao Git. Rode antes do Gradle. Sem isto o app compila, mas "Chamar por voz" diz que não funciona.
set -eu
cd "$(dirname "$0")"
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
curl -fsSL --proto '=https' -o "$T/modelo.zip" https://alphacephei.com/vosk/models/vosk-model-small-pt-0.3.zip
echo "6e1ce909032e1afa7a88e68a3d628ecafff302bdf195befab308826c395e93b7  $T/modelo.zip" | sha256sum -c -
unzip -q "$T/modelo.zip" -d "$T"
M="$T/vosk-model-small-pt-0.3"
# O Gr.fst (16 MB) só serve para fala livre. Dele fica a lista de palavras, que o vocabulário fechado precisa.
python3 -I - "$M/Gr.fst" "$M/words.txt" <<'P'
import struct
import sys

dados = open(sys.argv[1], "rb").read()
p = dados.index(struct.pack("<i", 2125658996)) + 4      # começo da tabela de palavras do OpenFst
tamanho, = struct.unpack_from("<i", dados, p)
p += 4 + tamanho + 8
total, = struct.unpack_from("<q", dados, p)
p += 8
with open(sys.argv[2], "w", encoding="utf-8") as saida:
    for _ in range(total):
        tamanho, = struct.unpack_from("<i", dados, p)
        palavra = dados[p + 4:p + 4 + tamanho].decode("utf-8")
        p += 4 + tamanho
        numero, = struct.unpack_from("<q", dados, p)
        p += 8
        saida.write(f"{palavra} {numero}\n")
P
rm "$M/Gr.fst" "$M"/README*
rm -rf voz
mkdir -p voz/assets/voz
mv "$M" voz/assets/voz/frase
