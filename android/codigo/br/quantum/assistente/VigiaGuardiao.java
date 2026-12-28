package br.quantum.assistente;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.ServiceInfo;
import android.os.Build;
import android.os.Handler;
import android.os.IBinder;
import android.os.Looper;
import android.os.SystemClock;
import java.io.IOException;
import java.security.GeneralSecurityException;
import org.json.JSONException;
import org.json.JSONObject;

/**
 * Espera pedidos do guardião do PC com o app fechado e mostra um aviso no alto da tela. Só liga depois que o Flavio cadastra o
 * celular, com um aviso fixo à vista. Não ouve, não lê em voz alta e não responde nada: isso é da {@link TelaGuardiao}.
 */
public final class VigiaGuardiao extends Service {
    private static final String CANAL_FIXO = "guardiao_fixo";
    private static final String CANAL = "guardiao";
    private static final int FIXO = 71;
    private static final int PEDIDO = 72;
    /** A ponte segura a ligação por uns 40 s. Se ela responder antes sem pedido, espera ao menos isto. */
    static final long MINIMO_MS = 5_000;
    static final long MAXIMO_MS = 60_000;

    private static volatile Guardiao.PedidoDoPc atual;
    private static volatile long vence;
    private static volatile Runnable aoChegar;
    private volatile Thread fio;

    static SharedPreferences ajustes(Context c) { return c.getSharedPreferences("guardiao", Context.MODE_PRIVATE); }

    static boolean ligada(Context c) { return ajustes(c).getBoolean("ligada", false); }

    static boolean ligar(Context c) {
        ajustes(c).edit().putBoolean("ligada", true).apply();
        return comecar(c);
    }

    /** O Android pode recusar o começo de um serviço com o app fechado. Recusar não pode derrubar o app. */
    private static boolean comecar(Context c) {
        try {
            c.startForegroundService(new Intent(c, VigiaGuardiao.class));
            return true;
        } catch (RuntimeException e) {
            return false;
        }
    }

    /** Ao abrir o app: volta a esperar, se estava ligado e o Android parou o serviço. */
    static void conferir(Context c) { if (ligada(c)) comecar(c); }

    static void desligar(Context c) {
        ajustes(c).edit().putBoolean("ligada", false).apply();
        c.stopService(new Intent(c, VigiaGuardiao.class));
        esquecer(c, null);
    }

    /** O pedido aberto, ou null se não há ou se já venceu. */
    static synchronized Guardiao.PedidoDoPc atual() { return SystemClock.elapsedRealtime() < vence ? atual : null; }

    static synchronized void avisarTela(Runnable r) { aoChegar = r; }

    /** Tira o aviso. {@code numero} null = qualquer pedido. */
    static synchronized void esquecer(Context c, String numero) {
        Guardiao.PedidoDoPc p = atual;
        if (numero != null && p != null && !p.numero.equals(numero)) return;
        atual = null;
        vence = 0;
        c.getSystemService(NotificationManager.class).cancel(PEDIDO);
    }

    static synchronized void chegou(Context c, Guardiao.PedidoDoPc p) {
        atual = p;
        vence = SystemClock.elapsedRealtime() + Guardiao.VALIDADE_MS;
        Runnable r = aoChegar;
        // Com a tela do pedido aberta, ela mesma mostra: não precisa de aviso por cima.
        if (r != null) new Handler(Looper.getMainLooper()).post(r);
        else avisar(c);
    }

    private static PendingIntent abrir(Context c) {
        return PendingIntent.getActivity(c, 1, new Intent(c, TelaGuardiao.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK), PendingIntent.FLAG_IMMUTABLE);
    }

    private static void avisar(Context c) {
        NotificationManager n = c.getSystemService(NotificationManager.class);
        n.createNotificationChannel(new NotificationChannel(CANAL, "Pedidos do PC", NotificationManager.IMPORTANCE_HIGH));
        // O conteúdo do pedido não aparece no aviso, que qualquer pessoa por perto vê.
        n.notify(PEDIDO, new Notification.Builder(c, CANAL).setSmallIcon(R.drawable.aviso).setContentTitle("O PC pede sua autorização")
                .setContentText("Toque para ouvir e responder.").setCategory(Notification.CATEGORY_REMINDER).setVisibility(Notification.VISIBILITY_PRIVATE)
                .setContentIntent(abrir(c)).setAutoCancel(true).setTimeoutAfter(Guardiao.VALIDADE_MS).build());
    }

    @Override public IBinder onBind(Intent i) { return null; }

    @Override
    public int onStartCommand(Intent i, int marcas, int id) {
        getSystemService(NotificationManager.class).createNotificationChannel(new NotificationChannel(CANAL_FIXO, "Esperando pedidos do PC", NotificationManager.IMPORTANCE_MIN));
        Notification fixo = new Notification.Builder(this, CANAL_FIXO).setSmallIcon(R.drawable.aviso).setContentTitle("Esperando pedidos do PC")
                .setContentText("Toque para ver ou desligar.").setOngoing(true).setShowWhen(false)
                .setContentIntent(PendingIntent.getActivity(this, 2, new Intent(this, TelaGuardiao.class).setAction(TelaGuardiao.CONFIGURAR).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK), PendingIntent.FLAG_IMMUTABLE)).build();
        try {
            if (Build.VERSION.SDK_INT >= 34) startForeground(FIXO, fixo, ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE);
            else startForeground(FIXO, fixo);
        } catch (RuntimeException e) {
            stopSelf();                 // volta quando o app for aberto ou o celular ligar
            return START_NOT_STICKY;
        }
        if (!ligada(this) || !Guardiao.temChaves() || new Ponte(this).endereco() == null) {
            stopSelf();
            return START_NOT_STICKY;
        }
        if (fio == null) {
            fio = new Thread(this::esperar, "vigia-guardiao");
            fio.start();
        }
        return START_STICKY;
    }

    @Override
    public void onDestroy() {
        Thread f = fio;
        fio = null;
        if (f != null) f.interrupt();
        super.onDestroy();
    }

    private void esperar() {
        Ponte ponte = new Ponte(this);
        String visto = "";
        long pausa = MINIMO_MS;
        while (fio == Thread.currentThread()) {
            long inicio = SystemClock.elapsedRealtime();
            boolean novo = false;
            boolean ruim = false;
            try {
                JSONObject r = ponte.guardiao(new JSONObject().put("acao", "ver").put("esperar", true).put("visto", visto));
                pausa = MINIMO_MS;
                JSONObject p = r.optJSONObject("pedido");
                if (p != null && fio == Thread.currentThread()) {
                    visto = p.optString("id");
                    novo = true;
                    chegou(this, Guardiao.receber(p));
                }
            } catch (Ponte.Falha e) {
                pausa = Math.min(MAXIMO_MS, pausa * 2);
            } catch (GeneralSecurityException | IOException | JSONException | RuntimeException e) {
                // Pedido que não é para esta chave ou fora do formato: fica só na janela do PC.
                ruim = true;
                pausa = Math.min(MAXIMO_MS, pausa * 2);
            }
            long falta = novo && !ruim ? 0 : pausa - (SystemClock.elapsedRealtime() - inicio);
            try {
                if (falta > 0) Thread.sleep(falta);
            } catch (InterruptedException e) {
                return;
            }
        }
    }

    /** O celular reiniciou ou o app se atualizou: volta a esperar, se estava ligado. */
    public static final class Religa extends BroadcastReceiver {
        @Override public void onReceive(Context c, Intent i) {
            String a = i.getAction();
            if (!Intent.ACTION_BOOT_COMPLETED.equals(a) && !Intent.ACTION_MY_PACKAGE_REPLACED.equals(a)) return;
            conferir(c);
        }
    }
}
