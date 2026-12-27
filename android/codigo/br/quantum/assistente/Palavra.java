package br.quantum.assistente;

import ai.onnxruntime.OnnxTensor;
import ai.onnxruntime.OrtEnvironment;
import ai.onnxruntime.OrtException;
import ai.onnxruntime.OrtSession;
import android.content.Context;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.FloatBuffer;
import java.util.Arrays;
import java.util.Collections;

/** Reconhece só a chamada do QUANTUM, no próprio aparelho. Não guarda som, não entende o resto e não sabe quem falou. */
interface Palavra {
    int TAXA = 16_000;
    /** O que ele deve dizer. A mesma no PC. */
    String CHAMADO = "Quantum";

    /** Recebe os primeiros n valores de som e diz se a chamada acabou de ser dita. */
    boolean ouviu(short[] som, int n) throws IOException;

    void soltar();

    /** Trocado nos testes do serviço. */
    interface Fabrica { Palavra abrir(Context c) throws IOException; }

    /** Falso em aparelho sem o motor, que só vai no instalador para 64 bits, ou se o app foi montado sem preparar-voz.sh. */
    static boolean existe(Context c) { return Arrays.asList(android.os.Build.SUPPORTED_ABIS).contains("arm64-v8a") && Conferencia.existe(c); }

    static Palavra doAparelho(Context c) throws IOException { return new Detector(c); }

    /**
     * Três redes em fila, a cada 80 ms: o som vira um desenho das frequências, o desenho vira um resumo, e os últimos 16 resumos
     * viram uma nota de 0 a 1. Os números são os do treino, feito na conversa do PC: mudar um aqui estraga o resultado.
     */
    final class Detector implements Palavra {
        static final int PASSO = 1_280;
        private static final int ANTES = 480;
        private static final int QUADROS = 76;
        private static final int FAIXAS = 32;
        private static final int RESUMOS = 16;
        private static final int TAMANHO = 96;
        /**
         * Medido no PC com vozes sintéticas, já com a {@link Conferencia}: no silêncio, 38 de 49 chamadas e 1 engano em 7 h de fala.
         * Mais atento: 44 de 49 e 8 enganos. Falta medir com a voz do Flavio.
         */
        private static final float LIMIAR = 0.98f;
        private static final float LIMIAR_ATENTO = 0.5f;
        /** A conferência ouve 1,5 s antes e 0,5 s depois do disparo. */
        private static final int FALTA = TAXA / 2;
        private static final int OUVE = TAXA * 2;

        private final OrtEnvironment motor;
        private OrtSession som;
        private OrtSession resumo;
        private OrtSession nota;
        private final short[] resto = new short[PASSO];
        private int guardados;
        private final float[] janela = new float[ANTES + PASSO];
        private final float[] quadros = new float[QUADROS * FAIXAS];
        private final float[] resumos = new float[RESUMOS * TAMANHO];
        private int quantos;
        private boolean anterior;
        private final java.util.function.BooleanSupplier atento;
        private final Conferencia conferencia;
        /** Os últimos segundos, só na memória. */
        private final short[] recente = new short[OUVE + PASSO];
        /** Amostras que faltam para conferir um disparo; 0 = nenhum disparo. */
        private int falta;

        Detector(Context c) throws IOException {
            Arrays.fill(quadros, 1f);
            atento = () -> VigiaVoz.atenta(c);
            conferencia = new Conferencia(c);
            try {
                motor = OrtEnvironment.getEnvironment();
                som = abrir(c, "chamada_som.onnx");
                resumo = abrir(c, "chamada_resumo.onnx");
                nota = abrir(c, "chamada_nota.onnx");
            } catch (OrtException | LinkageError | RuntimeException e) {
                soltar();
                throw new IOException("detector", e);
            } catch (IOException e) {
                soltar();
                throw e;
            }
        }

        private OrtSession abrir(Context c, String nome) throws IOException, OrtException {
            try (InputStream e = c.getAssets().open("voz/" + nome); OrtSession.SessionOptions o = new OrtSession.SessionOptions()) {
                ByteArrayOutputStream b = new ByteArrayOutputStream();
                byte[] p = new byte[65_536];
                for (int n = e.read(p); n > 0; n = e.read(p)) b.write(p, 0, n);
                // Um núcleo só: a conta é pequena, e mais fios gastariam bateria esperando.
                o.setIntraOpNumThreads(1);
                o.setInterOpNumThreads(1);
                return motor.createSession(b.toByteArray(), o);
            }
        }

        @Override
        public boolean ouviu(short[] novo, int n) throws IOException {
            boolean achou = false;
            for (int i = 0; i < n; ) {
                int k = Math.min(PASSO - guardados, n - i);
                System.arraycopy(novo, i, resto, guardados, k);
                guardados += k;
                i += k;
                if (guardados < PASSO) break;
                guardados = 0;
                System.arraycopy(recente, PASSO, recente, 0, OUVE);
                System.arraycopy(resto, 0, recente, OUVE, PASSO);
                boolean alta = passo(resto) >= (atento.getAsBoolean() ? LIMIAR_ATENTO : LIMIAR);
                if (falta > 0) {
                    falta -= PASSO;
                    if (falta > 0) continue;
                    // O último pedaço passou do ponto: recua para terminar 0,5 s depois do disparo.
                    int fim = recente.length + falta;
                    falta = 0;
                    if (conferencia.confirma(Arrays.copyOfRange(recente, fim - OUVE, fim))) achou = true;
                    continue;
                }
                // Duas seguidas: um estalo sozinho não chama.
                if (alta && anterior) {
                    falta = FALTA;
                    quantos = 0;
                    alta = false;
                }
                anterior = alta;
            }
            return achou;
        }

        /** A nota depois de mais 80 ms de som, ou -1 enquanto não há som bastante. */
        float passo(short[] novo) throws IOException {
            System.arraycopy(janela, PASSO, janela, 0, ANTES);
            for (int i = 0; i < PASSO; i++) janela[ANTES + i] = novo[i];
            float[] q = conta(som, "input", janela, 1, janela.length);
            int n = Math.min(q.length, quadros.length);
            System.arraycopy(quadros, n, quadros, 0, quadros.length - n);
            for (int i = 0; i < n; i++) quadros[quadros.length - n + i] = q[q.length - n + i] / 10f + 2f;
            float[] r = conta(resumo, "input_1", quadros, 1, QUADROS, FAIXAS, 1);
            if (r.length != TAMANHO) throw new IOException("detector");
            System.arraycopy(resumos, TAMANHO, resumos, 0, resumos.length - TAMANHO);
            System.arraycopy(r, 0, resumos, resumos.length - TAMANHO, TAMANHO);
            if (quantos < RESUMOS) quantos++;
            return quantos < RESUMOS ? -1 : conta(nota, "resumos", resumos, 1, RESUMOS, TAMANHO)[0];
        }

        private float[] conta(OrtSession s, String entrada, float[] v, long... forma) throws IOException {
            try (OnnxTensor t = OnnxTensor.createTensor(motor, FloatBuffer.wrap(v), forma); OrtSession.Result r = s.run(Collections.singletonMap(entrada, t))) {
                FloatBuffer b = ((OnnxTensor) r.get(0)).getFloatBuffer();
                float[] f = new float[b.remaining()];
                b.get(f);
                return f;
            } catch (OrtException e) {
                throw new IOException("detector", e);
            }
        }

        @Override
        public void soltar() {
            for (OrtSession s : new OrtSession[] {som, resumo, nota}) {
                try {
                    if (s != null) s.close();
                } catch (OrtException e) {
                    // Já estava fechada: não há mais nada para soltar.
                }
            }
            som = resumo = nota = null;
        }
    }
}
