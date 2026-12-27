package br.quantum.assistente;

import android.annotation.SuppressLint;
import android.app.KeyguardManager;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.BroadcastReceiver;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.content.pm.ServiceInfo;
import android.media.AudioFormat;
import android.media.AudioManager;
import android.media.AudioRecord;
import android.media.MediaRecorder;
import android.media.ToneGenerator;
import android.os.BatteryManager;
import android.os.Build;
import android.os.Handler;
import android.os.IBinder;
import android.os.Looper;
import android.os.PowerManager;
import android.os.SystemClock;
import android.service.voice.VoiceInteractionService;
import java.io.IOException;

/**
 * Espera a palavra que chama o QUANTUM, com o app fechado. Vem desligado; ligado, há sempre um aviso fixo com "Parar de ouvir".
 * O som passa pela memória, em pedaços de menos de meio segundo, e se perde: nada é gravado nem enviado. A palavra só abre a escuta
 * de um pedido. Ela não autoriza nada e não prova quem falou.
 */
public final class VigiaVoz extends Service {
    private static final String CANAL = "voz";
    private static final int FIXO = 73;
    private static final String PARAR = "parar";
    private static final int PEDACO = Palavra.TAXA * 32 / 100;
    /** Depois da palavra, espera a tela abrir e pegar o microfone, sem ouvir a si mesmo. */
    static final long DEPOIS_MS = 8_000;
    /** De quanto em quanto tempo confere se outro uso do microfone já acabou. */
    private static final long CONFERE_MS = 1_000;

    static Palavra.Fabrica fabrica = Palavra::doAparelho;
    /** Quantas escutas do próprio QUANTUM estão abertas: elas têm prioridade. */
    private static volatile int emUso;
    private static volatile long ate;
    /** Aberto pela palavra, não por outro app que imite o nosso pedido de abrir. */
    private static long chamado;
    private static String pedido;
    /** Por que está ligado e não ouve, no fim de "Está ligado, mas ...". Vazio se ouve. */
    static volatile String problema = "";

    private final Handler relogio = new Handler(Looper.getMainLooper());
    private final Object sinal = new Object();
    private volatile boolean vivo;
    private volatile boolean pode;
    private boolean naTomada;
    private Thread fio;
    private BroadcastReceiver mudou;
    private String mostrado = "";

    // ---------------------------------------------------------------- ligar e desligar

    static SharedPreferences ajustes(Context c) { return c.getSharedPreferences("voz", Context.MODE_PRIVATE); }

    static boolean ligada(Context c) { return ajustes(c).getBoolean("ligada", false); }

    /** Só com a tela ligada ou carregando. */
    static boolean economica(Context c) { return ajustes(c).getBoolean("economica", false); }

    /** Atende mais chamadas e se engana mais. */
    static boolean atenta(Context c) { return ajustes(c).getBoolean("atenta", false); }

    static void ficarAtenta(Context c, boolean sim) { ajustes(c).edit().putBoolean("atenta", sim).apply(); }

    static boolean assistente(Context c) { return VoiceInteractionService.isActiveService(c, new ComponentName(c, ServicoAssistente.class)); }

    static boolean temMicrofone(Context c) { return c.checkSelfPermission(android.Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED; }

    /** O aviso fixo aparece? Sem ele, não há escuta. */
    static boolean podeMostrar(Context c) {
        NotificationManager n = c.getSystemService(NotificationManager.class);
        NotificationChannel canal = n.getNotificationChannel(CANAL);
        return n.areNotificationsEnabled() && (canal == null || canal.getImportance() != NotificationManager.IMPORTANCE_NONE);
    }

    static boolean ligar(Context c, boolean economica) {
        ajustes(c).edit().putBoolean("ligada", true).putBoolean("economica", economica).apply();
        problema = "";
        if (conferir(c)) return true;
        desligar(c);                    // disse que não ligou: não pode ligar sozinho depois
        return false;
    }

    static void desligar(Context c) {
        ajustes(c).edit().putBoolean("ligada", false).apply();
        c.stopService(new Intent(c, VigiaVoz.class));
    }

    /** Chamado pelo serviço do assistente quando o celular liga, e ao abrir o app. Recusa do Android não derruba nada. */
    static boolean conferir(Context c) {
        if (!ligada(c) || !temMicrofone(c) || !assistente(c) || !podeMostrar(c)) {
            c.stopService(new Intent(c, VigiaVoz.class));
            return false;
        }
        try {
            c.startForegroundService(new Intent(c, VigiaVoz.class));
            return true;
        } catch (RuntimeException e) {
            return false;
        }
    }

    /** A conversa por voz abriu ou fechou o microfone. */
    static synchronized void usar(boolean abriu) { emUso = Math.max(0, emUso + (abriu ? 1 : -1)); }

    // ---------------------------------------------------------------- da palavra para a tela

    /** Verdadeiro uma vez, se a palavra foi dita há poucos segundos. */
    static synchronized boolean pegarChamado() {
        boolean r = chamado != 0 && SystemClock.elapsedRealtime() - chamado < DEPOIS_MS;
        chamado = 0;
        return r;
    }

    /** O que foi dito com o celular bloqueado e espera o desbloqueio. */
    static synchronized void deixarPedido(String t) { pedido = t; }

    static synchronized String pegarPedido() {
        String r = pedido;
        pedido = null;
        return r;
    }

    void chamou() {
        if (!vivo || !ligada(this)) return;
        synchronized (VigiaVoz.class) {
            chamado = SystemClock.elapsedRealtime();
            pedido = null;              // o que ficou de um chamado anterior não segue
        }
        // Tela apagada e ainda sem bloqueio também precisa da tela que acende.
        boolean trancado = getSystemService(KeyguardManager.class).isKeyguardLocked() || !getSystemService(PowerManager.class).isInteractive();
        try {
            startActivity(new Intent(this, trancado ? TelaVoz.class : TelaAssistente.class).setAction(TelaAssistente.ACAO_VOZ).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
        } catch (RuntimeException e) {
            pegarChamado();
            ate = 0;
        }
    }

    // ---------------------------------------------------------------- serviço

    @Override public IBinder onBind(Intent i) { return null; }

    @Override
    public int onStartCommand(Intent i, int marcas, int id) {
        if (i != null && PARAR.equals(i.getAction())) {
            desligar(this);
            stopSelf();
            return START_NOT_STICKY;
        }
        try {
            iniciarAviso(estado());
        } catch (RuntimeException e) {
            stopSelf();                 // o Android só deixa começar pelo serviço do assistente ou com o app aberto
            return START_NOT_STICKY;
        }
        if (!ligada(this) || !temMicrofone(this) || !assistente(this) || !podeMostrar(this)) {
            stopSelf();
            return START_NOT_STICKY;
        }
        if (fio == null) comecar();
        conferirPausa();
        return START_STICKY;
    }

    private void comecar() {
        vivo = true;
        Intent bateria = registerReceiver(null, new IntentFilter(Intent.ACTION_BATTERY_CHANGED));
        naTomada = bateria != null && bateria.getIntExtra(BatteryManager.EXTRA_PLUGGED, 0) != 0;
        mudou = new BroadcastReceiver() {
            @Override public void onReceive(Context c, Intent i) {
                if (Intent.ACTION_POWER_CONNECTED.equals(i.getAction())) naTomada = true;
                else if (Intent.ACTION_POWER_DISCONNECTED.equals(i.getAction())) naTomada = false;
                conferirPausa();
            }
        };
        IntentFilter f = new IntentFilter(Intent.ACTION_SCREEN_ON);
        f.addAction(Intent.ACTION_SCREEN_OFF);
        f.addAction(Intent.ACTION_POWER_CONNECTED);
        f.addAction(Intent.ACTION_POWER_DISCONNECTED);
        f.addAction(PowerManager.ACTION_POWER_SAVE_MODE_CHANGED);
        f.addAction(NotificationManager.ACTION_APP_BLOCK_STATE_CHANGED);
        f.addAction(NotificationManager.ACTION_NOTIFICATION_CHANNEL_BLOCK_STATE_CHANGED);
        registerReceiver(mudou, f);
        fio = new Thread(this::ouvir, "vigia-voz");
        fio.start();
    }

    @Override
    public void onDestroy() {
        vivo = false;
        synchronized (sinal) { sinal.notifyAll(); }
        if (mudou != null) unregisterReceiver(mudou);
        mudou = null;
        fio = null;
        relogio.removeCallbacksAndMessages(null);
        super.onDestroy();
    }

    /** Vazio = pode ouvir agora. */
    static String pausa(boolean economica, boolean telaLigada, boolean carregando, boolean poupando) {
        if (poupando && !carregando) return "Em pausa: a economia de bateria está ligada.";
        return economica && !telaLigada && !carregando ? "Em pausa até a tela ligar." : "";
    }

    private String estado() {
        PowerManager e = getSystemService(PowerManager.class);
        String p = pausa(economica(this), e.isInteractive(), naTomada, e.isPowerSaveMode());
        if (p.isEmpty() && !problema.isEmpty()) return "Agora não estou ouvindo: " + problema;
        return p.isEmpty() ? "Diga \"" + Palavra.CHAMADO + "\" para me chamar. O som não é gravado." : p;
    }

    private void conferirPausa() {
        if (!podeMostrar(this)) {
            stopSelf();                 // aviso desligado nas configurações: a escuta nunca fica escondida
            return;
        }
        String t = estado();
        pode = !t.startsWith("Em pausa");
        synchronized (sinal) { sinal.notifyAll(); }
        if (vivo && !t.equals(mostrado)) {
            getSystemService(NotificationManager.class).notify(FIXO, montarAviso(t));
            mostrado = t;
        }
    }

    private Notification montarAviso(String t) {
        getSystemService(NotificationManager.class).createNotificationChannel(new NotificationChannel(CANAL, "Esperando você chamar", NotificationManager.IMPORTANCE_LOW));
        PendingIntent parar = PendingIntent.getService(this, 3, new Intent(this, VigiaVoz.class).setAction(PARAR), PendingIntent.FLAG_IMMUTABLE);
        // Dispensado com o dedo, volta: enquanto o microfone estiver ligado, o aviso e o botão ficam à vista.
        PendingIntent volta = PendingIntent.getService(this, 4, new Intent(this, VigiaVoz.class), PendingIntent.FLAG_IMMUTABLE);
        return new Notification.Builder(this, CANAL).setSmallIcon(R.drawable.aviso).setContentTitle("QUANTUM esperando você chamar").setContentText(t)
                .setOngoing(true).setShowWhen(false).setVisibility(Notification.VISIBILITY_PUBLIC).setDeleteIntent(volta)
                .setContentIntent(PendingIntent.getActivity(this, 5, new Intent(this, TelaAssistente.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK), PendingIntent.FLAG_IMMUTABLE))
                .addAction(new Notification.Action.Builder(null, "Parar de ouvir", parar).build()).build();
    }

    private void iniciarAviso(String t) {
        Notification n = montarAviso(t);
        if (Build.VERSION.SDK_INT >= 30) startForeground(FIXO, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE);
        else startForeground(FIXO, n);
        mostrado = t;
    }

    // ---------------------------------------------------------------- escuta

    private boolean livre() {
        int m = getSystemService(AudioManager.class).getMode();
        return pode && emUso == 0 && VigiaGuardiao.atual() == null && SystemClock.elapsedRealtime() >= ate && m != AudioManager.MODE_IN_CALL && m != AudioManager.MODE_IN_COMMUNICATION && m != AudioManager.MODE_RINGTONE;
    }

    private void ouvir() {
        Palavra palavra = null;
        AudioRecord gravador = null;
        int falhas = 0;
        try {
            palavra = fabrica.abrir(this);
            short[] som = new short[PEDACO];
            while (vivo) {
                if (!livre()) {
                    gravador = soltar(gravador);
                    dormir(pode ? CONFERE_MS : 0);
                    continue;
                }
                if (gravador == null) {
                    gravador = abrir();
                    if (gravador == null) {
                        contar("o microfone não abriu. Tento de novo sozinho.");
                        dormir(Math.min(60_000, CONFERE_MS << Math.min(++falhas, 6)));
                        continue;
                    }
                }
                int n = gravador.read(som, 0, som.length);
                if (n <= 0) {
                    gravador = soltar(gravador);
                    dormir(Math.min(60_000, CONFERE_MS << Math.min(++falhas, 6)));
                    continue;
                }
                falhas = 0;
                if (!problema.isEmpty()) contar("");
                if (!palavra.ouviu(som, n) || !livre()) continue;
                gravador = soltar(gravador);
                ate = SystemClock.elapsedRealtime() + DEPOIS_MS;
                bipe();
                relogio.post(this::chamou);
            }
        } catch (IOException | RuntimeException e) {
            // Detector que não abre não pode ficar com o aviso dizendo que ouve.
            problema = "não consegui abrir o detector da palavra. Desligue e ligue de novo.";
            relogio.post(this::stopSelf);
        } finally {
            soltar(gravador);
            if (palavra != null) palavra.soltar();
        }
    }

    private void contar(String p) {
        problema = p;
        relogio.post(this::conferirPausa);
    }

    /** 0 = até algo mudar. */
    private void dormir(long ms) {
        synchronized (sinal) {
            if (!vivo || ms == 0 && pode) return;
            try {
                sinal.wait(ms);
            } catch (InterruptedException e) {
                vivo = false;
            }
        }
    }

    @SuppressLint("MissingPermission") // conferida antes de começar; se cair no meio, o Android recusa e tratamos como falha
    private static AudioRecord abrir() {
        AudioRecord g = null;
        try {
            int minimo = AudioRecord.getMinBufferSize(Palavra.TAXA, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT);
            g = new AudioRecord(MediaRecorder.AudioSource.VOICE_RECOGNITION, Palavra.TAXA, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT, Math.max(minimo, PEDACO * 2 * 4));
            if (g.getState() != AudioRecord.STATE_INITIALIZED) return soltar(g);
            g.startRecording();
            return g.getRecordingState() == AudioRecord.RECORDSTATE_RECORDING ? g : soltar(g);
        } catch (RuntimeException e) {
            return soltar(g);
        }
    }

    private static AudioRecord soltar(AudioRecord g) {
        if (g != null) g.release();
        return null;
    }

    private static void bipe() {
        try {
            ToneGenerator t = new ToneGenerator(AudioManager.STREAM_NOTIFICATION, 60);
            t.startTone(ToneGenerator.TONE_PROP_ACK, 150);
            SystemClock.sleep(180);
            t.release();
        } catch (RuntimeException e) {
            // Sem som disponível, a tela abrindo já avisa.
        }
    }
}
