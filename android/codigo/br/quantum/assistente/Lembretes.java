package br.quantum.assistente;

import android.app.AlarmManager;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.os.Build;
import java.time.DayOfWeek;
import java.time.Instant;
import java.time.LocalTime;
import java.time.ZoneId;
import java.time.ZonedDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/** Lembretes do próprio QUANTUM. Cada um fica gravado só neste celular, na área privada do app, até tocar ou ser apagado. */
final class Lembretes {
    private Lembretes() {}

    static final int MAX = 50;
    private static final String CANAL = "lembretes";
    private static final String ID = "id";

    static final class Lembrete {
        final int id;
        final long quando;
        final String texto;

        Lembrete(int id, long quando, String texto) {
            this.id = id;
            this.quando = quando;
            this.texto = texto;
        }

        @Override public String toString() { return "• " + dia(quando) + ": " + texto; }
    }

    static String dia(long quando) {
        return DateTimeFormatter.ofPattern("EEE, dd/MM 'às' HH:mm", new Locale("pt", "BR")).format(Instant.ofEpochMilli(quando).atZone(ZoneId.systemDefault()));
    }

    /** Hora em que o pedido deve tocar, ou -1 se já passou. Sem dia dito, vale a próxima vez que der essa hora. */
    static long quando(Pedido p, ZonedDateTime agora) {
        if (p.a < 0) return agora.plusSeconds(p.b).toInstant().toEpochMilli();
        ZonedDateTime d = agora.with(LocalTime.of(p.a, p.b));
        if (p.dias >= Interprete.DIA_DA_SEMANA) {
            int faltam = Math.floorMod(p.dias - Interprete.DIA_DA_SEMANA - agora.getDayOfWeek().getValue(), DayOfWeek.values().length);
            d = agora.plusDays(faltam).with(LocalTime.of(p.a, p.b));
            if (!d.isAfter(agora)) d = agora.plusDays(faltam + 7).with(LocalTime.of(p.a, p.b));
        } else if (p.dias >= 0) d = agora.plusDays(p.dias).with(LocalTime.of(p.a, p.b));
        else if (!d.isAfter(agora)) d = agora.plusDays(1).with(LocalTime.of(p.a, p.b));
        return d.isAfter(agora) ? d.toInstant().toEpochMilli() : -1;
    }

    private static SharedPreferences memoria(Context c) { return c.getSharedPreferences(CANAL, Context.MODE_PRIVATE); }

    static synchronized List<Lembrete> todos(Context c) {
        List<Lembrete> r = new ArrayList<>();
        for (Map.Entry<String, ?> e : memoria(c).getAll().entrySet()) {
            String v = String.valueOf(e.getValue());
            int i = v.indexOf('|');
            if (e.getKey().equals("proximo") || i < 0) continue;
            r.add(new Lembrete(Integer.parseInt(e.getKey()), Long.parseLong(v.substring(0, i)), v.substring(i + 1)));
        }
        r.sort((x, y) -> Long.compare(x.quando, y.quando));
        return r;
    }

    /** Grava e agenda. Devolve false se não coube ou não deu para gravar. */
    static synchronized boolean criar(Context c, long quando, String texto) {
        if (todos(c).size() >= MAX) return false;
        int id = memoria(c).getInt("proximo", 1);
        if (!memoria(c).edit().putInt("proximo", id + 1).putString(String.valueOf(id), quando + "|" + texto).commit()) return false;
        agendar(c, new Lembrete(id, quando, texto));
        return true;
    }

    /** Devolve o lembrete que saiu, ou null se ele já não estava lá: assim ele nunca toca duas vezes. */
    static synchronized Lembrete tirar(Context c, int id) {
        for (Lembrete l : todos(c)) {
            if (l.id != id) continue;
            memoria(c).edit().remove(String.valueOf(id)).commit();
            c.getSystemService(AlarmManager.class).cancel(toque(c, id));
            return l;
        }
        return null;
    }

    private static PendingIntent toque(Context c, int id) {
        return PendingIntent.getBroadcast(c, id, new Intent(c, Toca.class).putExtra(ID, id), PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
    }

    private static void agendar(Context c, Lembrete l) {
        AlarmManager a = c.getSystemService(AlarmManager.class);
        if (Build.VERSION.SDK_INT < 31 || a.canScheduleExactAlarms()) a.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, l.quando, toque(c, l.id));
        else a.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, l.quando, toque(c, l.id));
    }

    static boolean podeAvisar(Context c) {
        NotificationManager n = c.getSystemService(NotificationManager.class);
        NotificationChannel canal = n.getNotificationChannel(CANAL);
        return n.areNotificationsEnabled() && (canal == null || canal.getImportance() != NotificationManager.IMPORTANCE_NONE);
    }

    /** Reagenda tudo: o Android esquece os alarmes ao reiniciar, atualizar ou forçar a parada do app. O que venceu toca agora. */
    static void religar(Context c) {
        long agora = System.currentTimeMillis();
        for (Lembrete l : todos(c)) {
            if (l.quando > agora) agendar(c, l);
            else if (podeAvisar(c)) tocar(c, l.id);
        }
    }

    /** Os que venceram sem poder avisar. Continuam guardados até o Flavio dizer que viu. */
    static List<Lembrete> perdidos(Context c) {
        List<Lembrete> r = new ArrayList<>();
        for (Lembrete l : todos(c)) if (l.quando <= System.currentTimeMillis()) r.add(l);
        return r;
    }

    private static void tocar(Context c, int id) {
        // Com os avisos desligados o lembrete fica guardado, e a tela mostra na próxima abertura.
        if (!podeAvisar(c)) return;
        Lembrete l = tirar(c, id);
        if (l == null) return;
        NotificationManager n = c.getSystemService(NotificationManager.class);
        n.createNotificationChannel(new NotificationChannel(CANAL, "Lembretes", NotificationManager.IMPORTANCE_HIGH));
        PendingIntent abrir = PendingIntent.getActivity(c, 0, new Intent(c, TelaAssistente.class), PendingIntent.FLAG_IMMUTABLE);
        // Particular: com a tela bloqueada, o Android esconde o texto se o Flavio escolheu esconder conteúdo sensível.
        n.notify(CANAL, id, new Notification.Builder(c, CANAL).setSmallIcon(R.drawable.aviso).setContentTitle("Lembrete").setContentText(l.texto)
                .setStyle(new Notification.BigTextStyle().bigText(l.texto)).setCategory(Notification.CATEGORY_REMINDER)
                .setVisibility(Notification.VISIBILITY_PRIVATE).setWhen(l.quando).setShowWhen(true).setContentIntent(abrir).setAutoCancel(true).build());
    }

    /** Chegou a hora. Não exportado: só o alarme do próprio app chama. */
    public static final class Toca extends BroadcastReceiver {
        @Override public void onReceive(Context c, Intent i) { tocar(c, i.getIntExtra(ID, 0)); }
    }

    /** Celular ligou ou o app foi atualizado. */
    public static final class Religa extends BroadcastReceiver {
        @Override public void onReceive(Context c, Intent i) {
            String a = i.getAction();
            if (Intent.ACTION_BOOT_COMPLETED.equals(a) || Intent.ACTION_MY_PACKAGE_REPLACED.equals(a)
                    || "android.app.action.SCHEDULE_EXACT_ALARM_PERMISSION_STATE_CHANGED".equals(a)) religar(c);
        }
    }
}
