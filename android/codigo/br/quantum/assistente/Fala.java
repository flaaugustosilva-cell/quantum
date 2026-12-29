package br.quantum.assistente;

import android.content.Context;
import android.content.SharedPreferences;
import android.os.Handler;
import android.os.Looper;
import android.speech.tts.TextToSpeech;
import android.speech.tts.UtteranceProgressListener;
import android.speech.tts.Voice;
import java.util.Locale;
import java.util.Set;

/**
 * A voz do QUANTUM. Usa só uma voz em português que funciona dentro do celular: o que ele fala não sai daqui para virar som.
 * Enquanto fala, a escuta da palavra "Quantum" para, senão ele se chamaria sozinho.
 */
final class Fala {
    /** O que é dito em voz alta quando o pedido veio por voz. */
    static final int TUDO = 0, MENOS_O_PESSOAL = 1, NADA = 2;
    static final int MAX = 1200;
    private static final long LIGAR_MS = 5_000;
    private static final String RESTO = " O resto está na tela.";

    /** Chamado quando começa e quando termina de falar. */
    private final Runnable mudou;
    private final Handler relogio = new Handler(Looper.getMainLooper());
    private final Runnable demorou = this::calar;
    private TextToSpeech motor;
    private boolean pronta;
    private boolean falhou;
    private String espera;
    private boolean falando;
    private int numero;
    private Runnable leituraCompleta;

    Fala(Context c, Runnable mudou) {
        this.mudou = mudou;
        // O aviso do Android pode chegar antes de o campo existir: por isso vai para a fila.
        motor = new TextToSpeech(c, s -> relogio.post(() -> ligou(s)));
    }

    // ---------------------------------------------------------------- a escolha dele

    private static SharedPreferences memoria(Context c) { return c.getSharedPreferences("fala", Context.MODE_PRIVATE); }

    static int modo(Context c) { return memoria(c).getInt("modo", MENOS_O_PESSOAL); }

    static boolean escolher(Context c, int modo) { return memoria(c).edit().putInt("modo", modo).commit(); }

    // ---------------------------------------------------------------- falar

    private void ligou(int s) {
        if (motor == null) return;
        pronta = s == TextToSpeech.SUCCESS && motor.setLanguage(new Locale("pt", "BR")) >= TextToSpeech.LANG_AVAILABLE && daqui();
        falhou = !pronta;
        String t = espera;
        if (!pronta) {
            parou();
            return;
        }
        espera = null;
        motor.setOnUtteranceProgressListener(new UtteranceProgressListener() {
            @Override public void onStart(String id) {}
            @Override public void onDone(String id) { acabou(id, true); }
            @Override public void onError(String id) { acabou(id, false); }
            @Override public void onStop(String id, boolean interrompida) { acabou(id, false); }
        });
        if (t != null) dizer(t, leituraCompleta);
    }

    /** Algumas vozes são feitas na internet, e o texto iria para lá. Troca por uma do celular; sem nenhuma, não fala. */
    private boolean daqui() {
        Voice atual = motor.getVoice();
        if (atual != null && !atual.isNetworkConnectionRequired()) return true;
        Set<Voice> todas = motor.getVoices();
        if (todas != null) for (Voice v : todas) {
            boolean falta = v.getFeatures() != null && v.getFeatures().contains(TextToSpeech.Engine.KEY_FEATURE_NOT_INSTALLED);
            if (!v.isNetworkConnectionRequired() && !falta && v.getLocale().getLanguage().equals("pt") && v.getLocale().getCountry().equals("BR") && motor.setVoice(v) == TextToSpeech.SUCCESS) return true;
        }
        return false;
    }

    private void acabou(String id, boolean sucesso) {
        relogio.post(() -> {
            if (!falando || !String.valueOf(numero).equals(id)) return;
            Runnable terminou = sucesso ? leituraCompleta : null;
            parou();
            if (terminou != null) terminou.run();
        });
    }

    /** Verdadeiro também com a fala ainda na fila, para o microfone não abrir no meio. */
    boolean falando() { return falando || espera != null; }

    /** O celular não tem voz em português que funcione sem internet. */
    boolean semVoz() { return falhou; }

    void dizer(String texto) { dizer(texto, null); }

    void dizer(String texto, Runnable aoCompletar) {
        leituraCompleta = null;
        String t = limpar(texto);
        if (t.isEmpty() || motor == null || falhou) return;
        leituraCompleta = aoCompletar;
        if (!pronta) {
            espera = t;
            // Um serviço de voz que não liga não pode segurar a conversa.
            relogio.removeCallbacks(demorou);
            relogio.postDelayed(demorou, LIGAR_MS);
            return;
        }
        if (!falando) {
            falando = true;
            VigiaVoz.usar(true);
        }
        relogio.removeCallbacks(demorou);
        // Se o Android nunca avisar que terminou, a conversa não pode ficar parada.
        relogio.postDelayed(demorou, 8_000 + t.length() * 120L);
        mudou.run();
        if (motor.speak(t, TextToSpeech.QUEUE_FLUSH, null, String.valueOf(++numero)) != TextToSpeech.SUCCESS) parou();
    }

    void calar() {
        numero++;
        if (motor != null) motor.stop();
        parou();
    }

    private void parou() {
        leituraCompleta = null;
        relogio.removeCallbacks(demorou);
        if (!falando()) return;
        espera = null;
        if (falando) VigiaVoz.usar(false);
        falando = false;
        mudou.run();
    }

    void desligar() {
        calar();
        if (motor != null) motor.shutdown();
        motor = null;
    }

    /** Verdadeiro se dá para ouvir o texto inteiro. */
    static boolean cabe(String t) { return !limpar(t).endsWith(RESTO); }

    /** O que se ouve: sem endereços, marcas e símbolos, e só o começo do que for longo. */
    static String limpar(String t) {
        String s = t.replaceAll("https?://\\S+", "um link").replaceAll("[*_#`|«»]", " ").replaceAll("\\s*[•▪●]\\s*", ". ").replaceAll("[\\x{1F000}-\\x{1FAFF}\\x{2600}-\\x{27BF}]", " ")
                .replaceAll("\\s*\\n+\\s*", ". ").replaceAll("\\s+", " ").replaceAll("([.!?:;,])(?:\\s*\\.)+", "$1").replaceAll("^[.\\s]+", "").trim();
        if (s.length() <= MAX) return s;
        int fim = Math.max(s.lastIndexOf(". ", MAX), Math.max(s.lastIndexOf("? ", MAX), s.lastIndexOf("! ", MAX)));
        return (fim > MAX / 2 ? s.substring(0, fim + 1) : s.substring(0, MAX) + "…") + RESTO;
    }
}
