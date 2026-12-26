#!/bin/sh
# Baixa o detector de palavra e o modelo (sherpa-onnx, Apache-2.0), confere o SHA-256 e põe em android/voz, que não vai ao Git.
# Rode antes do Gradle. Sem isto o app compila, mas "Chamar por voz" diz que não funciona.
set -eu
cd "$(dirname "$0")"
BASE=https://github.com/k2-fsa/sherpa-onnx/releases/download
MODELO=sherpa-onnx-kws-zipformer-gigaspeech-3.3M-2024-01-01
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
curl -fsSL --proto '=https' -o "$T/lib.aar" "$BASE/v1.12.20/sherpa-onnx-static-link-onnxruntime-1.12.20.aar"
curl -fsSL --proto '=https' -o "$T/modelo.tar.bz2" "$BASE/kws-models/$MODELO.tar.bz2"
sha256sum -c - <<FIM
c8a88a8390ea699b24c49a31c56e8b2e3515c5cd5a2a49f8555a3b3fd68d253a  $T/lib.aar
f170013b4716e41b62b9bfd809687c207cef798ef9bc6534d524e17af9b6561a  $T/modelo.tar.bz2
FIM
unzip -q "$T/lib.aar" 'jni/arm64-v8a/libsherpa-onnx-jni.so' -d "$T"
tar xjf "$T/modelo.tar.bz2" -C "$T"
rm -rf voz
mkdir -p voz/lib/arm64-v8a voz/assets/voz
cp "$T/jni/arm64-v8a/libsherpa-onnx-jni.so" voz/lib/arm64-v8a/
for p in encoder decoder joiner; do cp "$T/$MODELO/$p-epoch-12-avg-2-chunk-16-left-64.int8.onnx" "voz/assets/voz/$p.onnx"; done
cp "$T/$MODELO/tokens.txt" voz/assets/voz/
