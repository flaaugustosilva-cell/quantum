package com.k2fsa.sherpa.onnx;

import android.content.res.AssetManager;

/** Detector de palavra do sherpa-onnx (Apache-2.0). O nome do pacote e dos métodos é o que o componente nativo procura. */
public final class KeywordSpotter {
    static { System.loadLibrary("sherpa-onnx-jni"); }

    private long ptr;

    /** Sem {@code pasta}, os arquivos são lidos do disco (usado nos testes fora do celular). */
    public KeywordSpotter(AssetManager pasta, KeywordSpotterConfig c) {
        ptr = pasta == null ? newFromFile(c) : newFromAsset(pasta, c);
        if (ptr == 0) throw new IllegalStateException("O detector de voz não abriu.");
    }

    public OnlineStream createStream() { return new OnlineStream(createStream(ptr, "")); }

    /** Processa o que chegou. Verdadeiro se ouviu a palavra. */
    public boolean ouviu(OnlineStream s) {
        boolean sim = false;
        while (isReady(ptr, s.ptr)) {
            decode(ptr, s.ptr);
            if (((String) getResult(ptr, s.ptr)[0]).isEmpty()) continue;
            sim = true;
            reset(ptr, s.ptr);
        }
        return sim;
    }

    public void release() {
        if (ptr != 0) delete(ptr);
        ptr = 0;
    }

    private native void delete(long ptr);
    private native long newFromAsset(AssetManager assetManager, KeywordSpotterConfig config);
    private native long newFromFile(KeywordSpotterConfig config);
    private native long createStream(long ptr, String keywords);
    private native boolean isReady(long ptr, long streamPtr);
    private native void decode(long ptr, long streamPtr);
    private native void reset(long ptr, long streamPtr);
    private native Object[] getResult(long ptr, long streamPtr);
}
