package br.quantum.assistente;

import android.app.ActivityOptions;
import android.app.Notification;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.RemoteInput;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.os.Build;
import android.os.Bundle;
import android.service.notification.NotificationListenerService;
import android.service.notification.StatusBarNotification;
import java.util.ArrayList;
import java.util.List;

/**
 * Acesso às notificações, que o Flavio libera nas configurações. O QUANTUM só olha quando ele pede: não reage à chegada
 * de nenhuma notificação, não guarda histórico e só responde uma conversa depois do "Fazer" no cartão com o texto exato.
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
                Resposta resposta = respostaDe(s);
                Aviso a = new Aviso(s.getKey(), nomeDoApp(c, s.getPackageName()), titulo == null ? "" : titulo.toString(),
                        texto == null ? "" : texto.toString(), s.isClearable(), s.getPostTime(),
                        String.valueOf(e.getCharSequence(Notification.EXTRA_CONVERSATION_TITLE, "")),
                        e.getBoolean(Notification.EXTRA_IS_GROUP_CONVERSATION), resposta != null);
                a.resposta = resposta;
                r.add(a);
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

    /** O botão de responder de uma notificação, com tudo o que o distingue de outro. */
    static final class Resposta {
        final String botao;
        private final String campo;
        private final PendingIntent destino;
        private final RemoteInput[] campos;

        private Resposta(String botao, String campo, PendingIntent destino, RemoteInput[] campos) {
            this.botao = botao;
            this.campo = campo;
            this.destino = destino;
            this.campos = campos;
        }

        private boolean igual(Resposta o) { return o != null && botao.equals(o.botao) && campo.equals(o.campo) && destino.equals(o.destino); }
    }

    /**
     * O botão de responder do próprio app, ou null. Só vale o que se apresenta como resposta, pelo Android ou pelo nome, com um
     * único campo de texto livre e criado pelo app da notificação. "Adicionar comentário" não serve, nem dois botões de resposta.
     */
    private static Resposta respostaDe(StatusBarNotification s) {
        Notification n = s.getNotification();
        if (n.actions == null) return null;
        Resposta unica = null;
        for (Notification.Action a : n.actions) {
            if (a == null) continue;
            String botao = a.title == null ? "" : a.title.toString().trim();
            boolean marcada = a.getSemanticAction() == Notification.Action.SEMANTIC_ACTION_REPLY;
            if (!marcada && !(a.getSemanticAction() == Notification.Action.SEMANTIC_ACTION_NONE && Interprete.normalizar(botao).matches("responder|resposta|resposta rapida|reply|quick reply"))) continue;
            if (Interprete.normalizar(botao).matches(".*\\b(?:comentar|comentarios?|comments?|publicar|post|postar)\\b.*")) continue;
            RemoteInput livre = null;
            int campos = 0;
            if (a.getRemoteInputs() != null) for (RemoteInput r : a.getRemoteInputs()) {
                if (!r.getAllowFreeFormInput()) continue;
                livre = r;
                campos++;
            }
            if (campos == 0) continue;
            // Com intenção travada, o texto se perderia sem aviso.
            if (campos > 1 || unica != null || a.actionIntent == null || Build.VERSION.SDK_INT >= 31 && a.actionIntent.isImmutable()
                    || !s.getPackageName().equals(a.actionIntent.getCreatorPackage())) return null;
            unica = new Resposta(botao, livre.getResultKey(), a.actionIntent, a.getRemoteInputs());
        }
        return unica;
    }

    enum Envio { ENTREGUE, MUDOU, RECUSADO, SEM_ACESSO }

    /** Entrega o texto ao app da conversa, se a notificação ainda for a mesma do cartão. */
    static Envio responder(Context c, Aviso a, String texto) {
        StatusBarNotification[] todas = atuais();
        if (todas == null) return Envio.SEM_ACESSO;
        for (StatusBarNotification s : todas) {
            if (!s.getKey().equals(a.chave) || s.getPostTime() != a.quando) continue;
            Resposta r = respostaDe(s);
            if (r == null || !r.igual(a.resposta)) return Envio.MUDOU;
            Bundle resposta = new Bundle();
            resposta.putCharSequence(r.campo, texto);
            Intent i = new Intent();
            RemoteInput.addResultsToIntent(r.campos, i, resposta);
            RemoteInput.setResultsSource(i, RemoteInput.SOURCE_FREE_FORM_INPUT);
            try {
                r.destino.send(c, 0, i);
                return Envio.ENTREGUE;
            } catch (PendingIntent.CanceledException | RuntimeException e) {
                return Envio.RECUSADO;
            }
        }
        return Envio.MUDOU;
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
