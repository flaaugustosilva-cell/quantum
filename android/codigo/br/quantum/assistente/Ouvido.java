package br.quantum.assistente;

import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.pm.ResolveInfo;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.os.SystemClock;
import android.speech.RecognitionListener;
import android.speech.RecognitionService;
import android.speech.RecognizerIntent;
import android.speech.SpeechRecognizer;
import java.util.List;

/**
 * Conversa por voz: ouve uma frase, entrega o texto e volta a ouvir, só com a tela do QUANTUM aberta. O som não é gravado
 * aqui; quem transforma em texto é o próprio aparelho, se ele souber português, ou o serviço de voz do celular.
 */
final class Ouvido {
    interface Dono {
        /** Falso enquanto há cartão aberto, resposta chegando ou outra janela na frente. */
        boolean podeOuvir();
        void estado(String t);
        void ouviu(String t);
        void desligou(String motivo);
    }

    static final long SILENCIO_MS = 2 * 60_000L;
    /** Uma TV ligada não pode manter o microfone aberto para sempre. */
    static final long SEM_TOQUE_MS = 15 * 60_000L;
    private static final long PASSO_MS = 400;
    private static final int MAX_FALHAS = 4;
    private static final int MAX_FALHAS_NO_APARELHO = 2;
    private static final String GOOGLE_TTS = "com.google.android.tts";
    private static final String GOOGLE = "com.google.android.googlequicksearchbox";

    private final Context contexto;
    private final Dono dono;
    private final Handler relogio = new Handler(Looper.getMainLooper());
    private final Runnable passo = this::passo;
    private SpeechRecognizer motor;
    private boolean ligado;
    private boolean ouvindo;
    private boolean noAparelho;
    /** O aparelho não reconhece português sozinho ou falhou duas vezes seguidas: fica com o serviço de voz até o app fechar. */
    private boolean semModelo;
    private int falhas;
    private long ultimaFala;
    private long ultimoToque;
    private long pausa;

    Ouvido(Context c, Dono d) {
        contexto = c;
        dono = d;
    }

    boolean ligado() { return ligado; }

    static boolean existe(Context c) { return Build.VERSION.SDK_INT >= 31 && SpeechRecognizer.isOnDeviceRecognitionAvailable(c) || servico(c) != null; }

    void tocou() { ultimoToque = SystemClock.elapsedRealtime(); }

    /** Um cartão abriu ou outra janela veio para a frente: pausa agora, sem esperar o relógio. */
    void conferir() { if (ligado && !dono.podeOuvir()) passo(); }

    void ligar() {
        if (ligado) return;
        ligado = true;
        falhas = 0;
        pausa = 0;
        ultimaFala = SystemClock.elapsedRealtime();
        tocou();
        passo();
    }

    /** Solta o microfone na hora. */
    void desligar(String motivo) {
        if (!ligado) return;
        ligado = false;
        relogio.removeCallbacks(passo);
        soltar();
        dono.desligou(motivo);
    }

    private void soltar() {
        ouvindo = false;
        if (motor != null) motor.destroy();
        motor = null;
    }

    private void passo() {
        relogio.removeCallbacks(passo);
        if (!ligado) return;
        boolean pode = dono.podeOuvir();
        long agora = SystemClock.elapsedRealtime();
        if (!pode) {
            // Um cartão ou outra janela apareceu: o que se fala agora não é para o QUANTUM.
            if (ouvindo) soltar();
            ultimaFala = agora;
            if (pausa == 0) pausa = agora;
            if (agora - pausa > SILENCIO_MS) {
                desligar("Parei de ouvir, porque fiquei 2 minutos em pausa. Toque em Falar para continuar.");
                return;
            }
            dono.estado("Em pausa");
        } else if (agora - ultimoToque > SEM_TOQUE_MS) {
            desligar("Parei de ouvir, porque já são 15 minutos sem um toque na tela. Toque em Falar para continuar.");
            return;
        } else if (agora - ultimaFala > SILENCIO_MS) {
            desligar("Parei de ouvir, porque ficou 2 minutos em silêncio. Toque em Falar para continuar.");
            return;
        } else if (!ouvindo && !comecar()) {
            desligar("Este celular não tem um serviço de voz que eu possa usar. Dá para usar o microfone do teclado.");
            return;
        }
        if (pode) pausa = 0;
        relogio.postDelayed(passo, PASSO_MS);
    }

    private boolean comecar() {
        if (motor == null) {
            noAparelho = !semModelo && Build.VERSION.SDK_INT >= 31 && SpeechRecognizer.isOnDeviceRecognitionAvailable(contexto);
            if (noAparelho && Build.VERSION.SDK_INT >= 31) motor = SpeechRecognizer.createOnDeviceSpeechRecognizer(contexto);
            else {
                ComponentName s = servico(contexto);
                if (s == null) return false;
                motor = SpeechRecognizer.createSpeechRecognizer(contexto, s);
            }
            motor.setRecognitionListener(new Escuta(motor));
        }
        ouvindo = true;
        dono.estado("Ouvindo…");
        motor.startListening(new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
                .putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                .putExtra(RecognizerIntent.EXTRA_LANGUAGE, "pt-BR")
                .putExtra(RecognizerIntent.EXTRA_CALLING_PACKAGE, contexto.getPackageName())
                .putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, true)
                .putExtra(RecognizerIntent.EXTRA_SPEECH_INPUT_COMPLETE_SILENCE_LENGTH_MILLIS, 1500L));
        return true;
    }

    /** O serviço padrão pode ser o do próprio QUANTUM, que sempre recusa: por isso a escolha é feita aqui. */
    static ComponentName servico(Context c) {
        List<ResolveInfo> l = c.getPackageManager().queryIntentServices(new Intent(RecognitionService.SERVICE_INTERFACE), 0);
        ComponentName melhor = null;
        int nota = 0;
        for (ResolveInfo r : l) {
            String p = r.serviceInfo.packageName;
            int n = p.equals(c.getPackageName()) || !r.serviceInfo.exported ? 0 : p.equals(GOOGLE_TTS) ? 3 : p.equals(GOOGLE) ? 2 : 1;
            if (n > nota) {
                nota = n;
                melhor = new ComponentName(p, r.serviceInfo.name);
            }
        }
        return melhor;
    }

    private static String primeira(Bundle b) {
        List<String> l = b == null ? null : b.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION);
        return l == null || l.isEmpty() || l.get(0) == null ? "" : l.get(0).trim();
    }

    private final class Escuta implements RecognitionListener {
        private final SpeechRecognizer meu;

        Escuta(SpeechRecognizer m) { meu = m; }

        /** Aviso atrasado de um motor já solto não vale. */
        private boolean velho() {
            if (!ligado || motor != meu || !ouvindo) return true;
            // Falou enquanto um cartão ou outra janela abria: não era para o QUANTUM.
            conferir();
            return !ouvindo;
        }

        @Override public void onResults(Bundle b) {
            if (velho()) return;
            ouvindo = false;
            falhas = 0;
            String t = primeira(b);
            if (t.isEmpty()) return;
            ultimaFala = SystemClock.elapsedRealtime();
            dono.ouviu(t);
        }

        @Override public void onPartialResults(Bundle b) {
            if (velho()) return;
            String t = primeira(b);
            if (t.isEmpty()) return;
            ultimaFala = SystemClock.elapsedRealtime();
            dono.estado(t);
        }

        @Override public void onError(int e) {
            if (velho()) return;
            ouvindo = false;
            if (e == SpeechRecognizer.ERROR_NO_MATCH || e == SpeechRecognizer.ERROR_SPEECH_TIMEOUT) {
                falhas = 0;
                return;
            }
            soltar();
            if (e == SpeechRecognizer.ERROR_INSUFFICIENT_PERMISSIONS) {
                desligar("O Android não deixou o QUANTUM usar o microfone. Para liberar: Configurações, Apps, QUANTUM, Permissões.");
            } else if (noAparelho && (e == SpeechRecognizer.ERROR_LANGUAGE_NOT_SUPPORTED || e == SpeechRecognizer.ERROR_LANGUAGE_UNAVAILABLE || ++falhas >= MAX_FALHAS_NO_APARELHO)) {
                semModelo = true;
                falhas = 0;
            } else if (noAparelho) return;
            else if (++falhas >= MAX_FALHAS) desligar("O serviço de voz do celular não está respondendo. Confira a internet e toque em Falar de novo.");
        }

        @Override public void onReadyForSpeech(Bundle b) {}
        @Override public void onBeginningOfSpeech() {}
        @Override public void onRmsChanged(float v) {}
        @Override public void onBufferReceived(byte[] b) {}
        @Override public void onEndOfSpeech() {}
        @Override public void onEvent(int t, Bundle b) {}
    }
}
