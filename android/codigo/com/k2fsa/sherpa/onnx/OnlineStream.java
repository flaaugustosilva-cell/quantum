package com.k2fsa.sherpa.onnx;

/** Fluxo de som do componente nativo. O nome do pacote e dos métodos é o que ele procura. */
public final class OnlineStream {
    long ptr;

    OnlineStream(long ptr) { this.ptr = ptr; }

    public void acceptWaveform(float[] som, int taxa) { acceptWaveform(ptr, som, taxa); }

    public void release() {
        if (ptr != 0) delete(ptr);
        ptr = 0;
    }

    private native void acceptWaveform(long ptr, float[] samples, int sampleRate);
    private native void delete(long ptr);
}
