package br.quantum.assistente;

import android.content.ContentUris;
import android.content.Context;
import android.database.Cursor;
import android.net.Uri;
import android.provider.CalendarContract.Attendees;
import android.provider.CalendarContract.Instances;
import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneId;
import java.time.format.DateTimeFormatter;
import java.util.Locale;
import java.util.Map;
import java.util.TreeMap;

/** Lê os compromissos do celular, só quando o Flavio pede. O resultado vai só para a tela: não é gravado nem enviado. */
final class Agenda {
    private Agenda() {}

    private static final int MAX = 60;
    /** O Android conta os dias da agenda a partir desta data (dia juliano de 01/01/1970). */
    private static final long JULIANO = 2440588;
    private static final String[] COLUNAS = {Instances.TITLE, Instances.BEGIN, Instances.ALL_DAY, Instances.START_DAY, Instances.END_DAY, Instances.EVENT_LOCATION,
            Instances.VISIBLE, Instances.STATUS, Instances.SELF_ATTENDEE_STATUS};

    /** Os compromissos de {@code dias} dias, a partir de {@code inicio}, ou null se a agenda não respondeu. */
    static String ler(Context c, LocalDate inicio, int dias) {
        ZoneId z = ZoneId.systemDefault();
        long primeiro = inicio.toEpochDay() + JULIANO;
        long ultimo = primeiro + dias - 1;
        Uri.Builder u = Instances.CONTENT_URI.buildUpon();
        // Um dia a mais de cada lado: eventos de dia inteiro são gravados em outro fuso. O filtro certo é o do dia, abaixo.
        ContentUris.appendId(u, inicio.minusDays(1).atStartOfDay(z).toInstant().toEpochMilli());
        ContentUris.appendId(u, inicio.plusDays(dias + 1).atStartOfDay(z).toInstant().toEpochMilli());
        DateTimeFormatter hora = DateTimeFormatter.ofPattern("HH:mm");
        Map<Long, StringBuilder> porDia = new TreeMap<>();
        int total = 0;
        // Sem filtro na consulta: cada fabricante tem a sua agenda, e filtrar aqui funciona em todas.
        try (Cursor q = c.getContentResolver().query(u.build(), COLUNAS, null, null, Instances.ALL_DAY + " DESC, " + Instances.BEGIN + " ASC")) {
            if (q == null) return null;
            while (q.moveToNext()) {
                if (q.getLong(3) > ultimo || q.getLong(4) < primeiro) continue;
                // Agenda escondida, evento cancelado ou convite recusado.
                if (q.getInt(6) == 0 || !q.isNull(7) && q.getInt(7) == Instances.STATUS_CANCELED || q.getInt(8) == Attendees.ATTENDEE_STATUS_DECLINED) continue;
                if (total++ == MAX) break;
                long dia = Math.max(q.getLong(3), primeiro);
                String titulo = q.getString(0);
                String local = q.getString(5);
                String quando = q.getInt(2) == 1 ? "dia inteiro" : q.getLong(3) < primeiro ? "já começou" : hora.format(Instant.ofEpochMilli(q.getLong(1)).atZone(z));
                porDia.computeIfAbsent(dia, k -> new StringBuilder()).append("\n• ").append(quando).append(": ")
                        .append(titulo == null || titulo.trim().isEmpty() ? "(sem título)" : curto(titulo)).append(local == null || local.trim().isEmpty() ? "" : ", em " + curto(local));
            }
        } catch (RuntimeException e) {
            return null;
        }
        if (porDia.isEmpty()) return "";
        StringBuilder s = new StringBuilder();
        DateTimeFormatter dia = DateTimeFormatter.ofPattern("EEEE, dd/MM", new Locale("pt", "BR"));
        for (Map.Entry<Long, StringBuilder> e : porDia.entrySet()) {
            s.append(s.length() == 0 ? "" : "\n\n").append(dia.format(LocalDate.ofEpochDay(e.getKey() - JULIANO))).append(e.getValue());
        }
        return s + (total > MAX ? "\n\nHá mais. Mostrei os primeiros " + MAX + "." : "");
    }

    private static String curto(String t) {
        String s = t.replaceAll("[\\s\\p{Cntrl}]+", " ").trim();
        return s.length() > 120 ? s.substring(0, 120) + "…" : s;
    }
}
