package com.k2fsa.sherpa.onnx;

/** Molde em Java dos dados que o componente nativo do sherpa-onnx (Apache-2.0) lê pelo nome: não renomear campos nem pacote. */
public final class KeywordSpotterConfig {
    public FeatureConfig featConfig = new FeatureConfig();
    public OnlineModelConfig modelConfig = new OnlineModelConfig();
    public int maxActivePaths = 4;
    public String keywordsFile = "";
    public float keywordsScore = 1f;
    public float keywordsThreshold = 0.25f;
    public int numTrailingBlanks = 1;
}
