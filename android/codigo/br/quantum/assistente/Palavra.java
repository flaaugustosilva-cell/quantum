package br.quantum.assistente;

import android.content.Context;
import com.k2fsa.sherpa.onnx.KeywordSpotter;
import com.k2fsa.sherpa.onnx.KeywordSpotterConfig;
import com.k2fsa.sherpa.onnx.OnlineStream;
import java.io.IOException;

/** Reconhece só a palavra que chama o QUANTUM, no próprio aparelho. Não guarda som, não entende o resto e não sabe quem falou. */
interface Palavra {
    int TAXA = 16_000;
    /** O que ele deve dizer. A mesma no PC. */
    String CHAMADO = "Quantum";

    /** Recebe um pedaço de som e diz se a palavra acabou de ser dita. */
    boolean ouviu(float[] som);

    void soltar();

    /** Trocado nos testes, que não têm o componente nativo. */
    interface Fabrica { Palavra abrir(Context c) throws IOException; }

    /** Falso em aparelho sem o componente (só há para 64 bits) ou se o app foi montado sem ele. */
    static boolean existe(Context c) {
        try {
            String[] l = c.getAssets().list("voz");
            return l != null && java.util.Arrays.asList(l).contains("encoder.onnx") && java.util.Arrays.asList(android.os.Build.SUPPORTED_ABIS).contains("arm64-v8a");
        } catch (IOException e) {
            return false;
        }
    }

    static Palavra doAparelho(Context c) throws IOException {
        KeywordSpotterConfig g = new KeywordSpotterConfig();
        g.modelConfig.transducer.encoder = "voz/encoder.onnx";
        g.modelConfig.transducer.decoder = "voz/decoder.onnx";
        g.modelConfig.transducer.joiner = "voz/joiner.onnx";
        g.modelConfig.tokens = "voz/tokens.txt";
        g.keywordsFile = "voz/palavra.txt";
        KeywordSpotter motor;
        try {
            motor = new KeywordSpotter(c.getAssets(), g);
        } catch (LinkageError | RuntimeException e) {
            throw new IOException("detector", e);
        }
        OnlineStream fluxo = motor.createStream();
        return new Palavra() {
            @Override public boolean ouviu(float[] som) {
                fluxo.acceptWaveform(som, TAXA);
                return motor.ouviu(fluxo);
            }
            @Override public void soltar() {
                fluxo.release();
                motor.release();
            }
        };
    }
}
