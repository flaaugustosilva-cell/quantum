package br.quantum.assistente;

import android.app.ActivityOptions;
import android.app.Notification;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.ComponentName;
import android.content.Context;
import android.content.pm.PackageManager;
import android.os.Build;
import android.os.Bundle;
import android.service.notification.NotificationListenerService;
import android.service.notification.StatusBarNotification;
import java.util.ArrayList;
import java.util.List;

/**
 * Acesso às notificações, que o Flavio libera nas configurações. O QUANTUM só olha quando ele pede: não reage à chegada
 * de nenhuma notificação, não guarda histórico e não responde mensagens.
 */
public final class Notificacoes extends NotificationListenerService {
    private static Notificacoes ligado;

    @Override
    public void onListenerConnected() { ligado = this; }

    @Override
    public void onListenerDisconnected() { if (ligado == this) ligado = null; }

    @Override
    public void onDestroy() {
        if (ligado == this) ligado = null;
        super.onDestroy();
    }

    static ComponentName nome(Context c) { return new ComponentName(c, Notificacoes.class); }

    static boolean liberado(Context c) {
        return ((NotificationManager) c.getSystemService(NOTIFICATION_SERVICE)).isNotificationListenerAccessGranted(nome(c));
    }

    /** As notificações abertas agora, ou null se o Android ainda não ligou o serviço. */
    static List<Aviso> abertas(Context c) {
        StatusBarNotification[] todas = atuais();
        if (todas == null) return null;
        List<Aviso> r = new ArrayList<>();
        for (StatusBarNotification s : todas) {
            try {
                Notification n = s.getNotification();
                // Notificação secreta é a que o próprio app pede para não mostrar. O resumo de um grupo só repete as outras.
                if (n.visibility == Notification.VISIBILITY_SECRET || s.getPackageName().equals(c.getPackageName())
                        || ((n.flags & Notification.FLAG_GROUP_SUMMARY) != 0 && temIrma(s, todas))) continue;
                Bundle e = n.extras;
                CharSequence texto = e.getCharSequence(Notification.EXTRA_BIG_TEXT);
                if (texto == null || texto.length() == 0) texto = e.getCharSequence(Notification.EXTRA_TEXT);
                CharSequence titulo = e.getCharSequence(Notification.EXTRA_TITLE);
                r.add(new Aviso(s.getKey(), nomeDoApp(c, s.getPackageName()), titulo == null ? "" : titulo.toString(),
                        texto == null ? "" : texto.toString(), s.isClearable(), s.getPostTime()));
            } catch (RuntimeException e) {
                // Notificação malformada de outro app: pula só ela.
            }
        }
        return r;
    }

    private static boolean temIrma(StatusBarNotification s, StatusBarNotification[] todas) {
        for (StatusBarNotification o : todas) if (o != s && s.getGroupKey().equals(o.getGroupKey())) return true;
        return false;
    }

    private static StatusBarNotification[] atuais() {
        if (ligado == null) return null;
        try {
            return ligado.getActiveNotifications();
        } catch (RuntimeException e) {
            return null;
        }
    }

    private static String nomeDoApp(Context c, String pacote) {
        PackageManager pm = c.getPackageManager();
        try {
            return pm.getApplicationInfo(pacote, 0).loadLabel(pm).toString();
        } catch (PackageManager.NameNotFoundException e) {
            return pacote;
        }
    }

    /** Limpa só o que estava no cartão. Fica o que chegou depois, também quando a mesma conversa ganhou mensagem nova. */
    static int limpar(List<Aviso> avisos) {
        StatusBarNotification[] todas = atuais();
        if (todas == null) return 0;
        int limpas = 0;
        for (Aviso a : avisos) {
            for (StatusBarNotification s : todas) {
                if (!s.getKey().equals(a.chave) || s.getPostTime() != a.quando) continue;
                try {
                    ligado.cancelNotification(a.chave);
                    limpas++;
                } catch (RuntimeException e) {
                    // o Android recusou esta; segue para as outras
                }
            }
        }
        return limpas;
    }

    /** Abre o que a notificação abriria com um toque, se ela ainda for a mesma do cartão. */
    static boolean abrir(Context c, Aviso a) {
        StatusBarNotification[] todas = atuais();
        if (todas == null) return false;
        for (StatusBarNotification s : todas) {
            PendingIntent p = s.getNotification().contentIntent;
            if (!s.getKey().equals(a.chave) || s.getPostTime() != a.quando || p == null) continue;
            try {
                Bundle opcoes = null;
                if (Build.VERSION.SDK_INT >= 34) {
                    opcoes = ActivityOptions.makeBasic()
                            .setPendingIntentBackgroundActivityStartMode(ActivityOptions.MODE_BACKGROUND_ACTIVITY_START_ALLOWED).toBundle();
                }
                p.send(c, 0, null, null, null, null, opcoes);
                return true;
            } catch (PendingIntent.CanceledException | RuntimeException e) {
                return false;
            }
        }
        return false;
    }
}
