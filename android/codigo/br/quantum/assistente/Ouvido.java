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
    /** Chamado pela palavra: um pedido só. Se foi engano, o microfone fecha logo. */
    static final long SILENCIO_CHAMADO_MS = 12_000;
    private static final long PASSO_MS = 400;
    private static final String NAO_OUVI = "Não ouvi um pedido. Pode me chamar de novo.";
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
    private boolean umPedido;
    private boolean ouvindo;
    private boolean noAparelho;
    /** O aparelho não reconhece português sozinho ou falhou duas vezes seguidas: fica com o serviço de voz até o app fechar. */
    private boolean semModelo;
    private int falhas;
    /** Sem nenhum sinal do serviço por este tempo, ele travou: solta e tenta de novo. */
    private static final long SEM_SINAL_MS = 15_000;
    /** "Não entendi" antes disso não é silêncio, é o serviço recusando. */
    private static final long RAPIDO_DEMAIS_MS = 300;
    private long inicio;
    private long sinal;
    private long espera;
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

    void ligar() { ligar(false); }

    /** Com umPedido, desliga antes de entregar a primeira frase. */
    void ligar(boolean umPedido) {
        if (ligado) return;
        ligado = true;
        this.umPedido = umPedido;
        VigiaVoz.usar(true);
        falhas = 0;
        pausa = 0;
        espera = 0;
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
        VigiaVoz.usar(false);
        dono.desligou(motivo);
    }

    private void soltar() {
        ouvindo = false;
        SpeechRecognizer m = motor;
        motor = null;
        if (m == null) return;
        try {
            m.destroy();
        } catch (RuntimeException e) {
            // O serviço já tinha caído: não há mais nada para soltar.
        }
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
            if (agora - pausa > (umPedido ? SILENCIO_CHAMADO_MS : SILENCIO_MS)) {
                desligar(umPedido ? NAO_OUVI : "Parei de ouvir, porque fiquei 2 minutos em pausa. Toque em Falar para continuar.");
                return;
            }
            dono.estado("Em pausa");
        } else if (agora - ultimoToque > SEM_TOQUE_MS) {
            desligar("Parei de ouvir, porque já são 15 minutos sem um toque na tela. Toque em Falar para continuar.");
            return;
        } else if (agora - ultimaFala > (umPedido ? SILENCIO_CHAMADO_MS : SILENCIO_MS)) {
            desligar(umPedido ? NAO_OUVI : "Parei de ouvir, porque ficou 2 minutos em silêncio. Toque em Falar para continuar.");
            return;
        } else if (ouvindo && agora - Math.max(inicio, sinal) > SEM_SINAL_MS) {
            soltar();
            if (sinal == 0 && falhou("O serviço de voz do celular não está respondendo. Toque em Falar para tentar de novo.")) return;
        } else if (!ouvindo && agora >= espera && !comecar()) {
            desligar("Este celular não tem um serviço de voz que eu possa usar. Dá para usar o microfone do teclado.");
            return;
        }
        if (pode) pausa = 0;
        relogio.postDelayed(passo, PASSO_MS);
    }

    /** Conta a falha e espera cada vez mais, para não insistir num serviço ocupado. Verdadeiro se desistiu. */
    private boolean falhou(String motivo) {
        falhas++;
        espera = SystemClock.elapsedRealtime() + falhas * 1000L;
        if (noAparelho && falhas >= MAX_FALHAS_NO_APARELHO) {
            semModelo = true;
            falhas = 0;
        } else if (falhas >= MAX_FALHAS) {
            desligar(motivo);
            return true;
        }
        dono.estado("Um instante…");
        return false;
    }

    private boolean comecar() {
        try {
            return abrir();
        } catch (RuntimeException e) {
            // O serviço pode ter sido desinstalado, desativado ou recusar a ligação: conta como falha, sem derrubar o app.
            soltar();
            falhou("O serviço de voz do celular não abriu. Dá para usar o microfone do teclado.");
            return true;
        }
    }

    private boolean abrir() {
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
        inicio = SystemClock.elapsedRealtime();
        sinal = 0;
        // Só diz "Ouvindo" quando o serviço avisa que está pronto: antes disso a fala se perde.
        dono.estado("Um instante…");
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
            if (umPedido) desligar(null);
            dono.ouviu(t);
        }

        @Override public void onPartialResults(Bundle b) {
            if (velho()) return;
            vivo();
            String t = primeira(b);
            if (t.isEmpty()) return;
            ultimaFala = SystemClock.elapsedRealtime();
            dono.estado(t);
        }

        @Override public void onError(int e) {
            if (velho()) return;
            ouvindo = false;
            if (e == SpeechRecognizer.ERROR_NO_MATCH || e == SpeechRecognizer.ERROR_SPEECH_TIMEOUT) {
                if (SystemClock.elapsedRealtime() - inicio >= RAPIDO_DEMAIS_MS && sinal != 0) {
                    falhas = 0;
                    return;
                }
            }
            soltar();
            if (e == SpeechRecognizer.ERROR_INSUFFICIENT_PERMISSIONS) {
                desligar("O Android não deixou o QUANTUM usar o microfone. Para liberar: Configurações, Apps, QUANTUM, Permissões.");
            } else if (noAparelho && (e == SpeechRecognizer.ERROR_LANGUAGE_NOT_SUPPORTED || e == SpeechRecognizer.ERROR_LANGUAGE_UNAVAILABLE)) {
                semModelo = true;
                falhas = 0;
                dono.estado("Um instante…");
            } else falhou("O serviço de voz do celular não está respondendo. Confira a internet e toque em Falar de novo.");
        }

        /** Qualquer sinal quer dizer microfone aberto, mesmo que o serviço não avise que está pronto. */
        private void vivo() {
            if (motor != meu || !ouvindo) return;
            if (sinal == 0) dono.estado("Ouvindo…");
            sinal = SystemClock.elapsedRealtime();
        }

        @Override public void onReadyForSpeech(Bundle b) {
            if (velho()) return;
            vivo();
        }
        @Override public void onBeginningOfSpeech() { vivo(); }
        @Override public void onRmsChanged(float v) { vivo(); }
        @Override public void onBufferReceived(byte[] b) {}
        @Override public void onEndOfSpeech() {}
        @Override public void onEvent(int t, Bundle b) {}
    }
}
