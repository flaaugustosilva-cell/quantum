package com.k2fsa.sherpa.onnx;

/** Molde em Java dos dados que o componente nativo do sherpa-onnx (Apache-2.0) lê pelo nome: não renomear campos nem pacote. */
public final class FeatureConfig {
    public int sampleRate = 16000;
    public int featureDim = 80;
    public float dither = 0f;
}
