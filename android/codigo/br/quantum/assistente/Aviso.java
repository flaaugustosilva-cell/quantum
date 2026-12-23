package br.quantum.assistente;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.regex.Pattern;

/** Uma notificação aberta no celular, só com o que aparece na tela. Vive só na memória, enquanto a resposta é montada. */
final class Aviso {
    private static final int MAX_LINHA = 300;
    private static final int MAX_AVISOS = 40;
    private static final Pattern FALA_DE_CODIGO = Pattern.compile("(?iu)c[oó]d(?:igo|e)|token|senha|\\bpin\\b|\\botp\\b|verifica|autentica|entrar|acess[oa]|login|compartilhe|confirma");
    private static final Pattern CODIGO = Pattern.compile("(?<![\\p{L}\\d])(?:(?:[A-Z]{1,3}-)?\\d(?:[ -]?\\d){3,7}|(?=[A-Z]*\\d)(?=\\d*[A-Z])[A-Z\\d]{5,10})(?![\\p{L}\\d])");

    final String chave;
    final String app;
    final String titulo;
    final String texto;
    final boolean limpavel;
    /** Hora da última mudança: diz se a notificação ainda é a mesma que apareceu no cartão. */
    final long quando;

    Aviso(String chave, String app, String titulo, String texto, boolean limpavel, long quando) {
        this.chave = chave;
        this.app = limpo(app);
        this.titulo = limpo(titulo);
        this.texto = limpo(texto);
        this.limpavel = limpavel;
        this.quando = quando;
    }

    private static String limpo(String t) {
        if (t == null) return "";
        // Corta antes de limpar: o texto vem de outro app e pode ser enorme.
        String s = t.length() > 2 * MAX_LINHA ? t.substring(0, 2 * MAX_LINHA) : t;
        s = s.replaceAll("[\\p{Cf}\\p{Co}\\p{Cs}]+", "").replaceAll("[\\s\\p{Cntrl}]+", " ").trim();
        return s.length() > MAX_LINHA ? s.substring(0, MAX_LINHA) + "…" : s;
    }

    private String linha() {
        String s = titulo.isEmpty() ? texto : texto.isEmpty() || texto.equals(titulo) ? titulo : titulo + ": " + texto;
        return FALA_DE_CODIGO.matcher(app).find() ? CODIGO.matcher(s).replaceAll("[código escondido]") : semCodigo(s);
    }

    /** Código de confirmação nunca aparece aqui nem vai para a IA. */
    static String semCodigo(String s) {
        return FALA_DE_CODIGO.matcher(s).find() ? CODIGO.matcher(s).replaceAll("[código escondido]") : s;
    }

    /** Para o cartão de limpar e abrir: mostra cada notificação, inclusive repetidas e sem texto. */
    static String todas(List<Aviso> avisos) {
        StringBuilder s = new StringBuilder();
        for (Aviso a : avisos) {
            String l = a.linha();
            s.append(s.length() == 0 ? "" : "\n").append("• ").append(a.app).append(": ").append(l.isEmpty() ? "(sem texto)" : l);
        }
        return s.toString();
    }

    static Aviso maisRecente(List<Aviso> avisos) {
        Aviso r = avisos.get(0);
        for (Aviso a : avisos) if (a.quando > r.quando) r = a;
        return r;
    }

    /** Lista agrupada por app, na ordem em que o Android mostra. */
    static String lista(List<Aviso> avisos) {
        Map<String, List<String>> porApp = new LinkedHashMap<>();
        int mostrados = 0;
        for (Aviso a : avisos) {
            String l = a.linha();
            if (l.isEmpty()) continue;
            if (mostrados == MAX_AVISOS) break;
            List<String> linhas = porApp.computeIfAbsent(a.app, k -> new ArrayList<>());
            if (linhas.contains(l)) continue;
            linhas.add(l);
            mostrados++;
        }
        StringBuilder s = new StringBuilder();
        for (Map.Entry<String, List<String>> e : porApp.entrySet()) {
            if (s.length() > 0) s.append("\n\n");
            s.append(e.getKey());
            for (String l : e.getValue()) s.append("\n• ").append(l);
        }
        if (mostrados == MAX_AVISOS && avisos.size() > MAX_AVISOS) s.append("\n\nHá mais. Mostrei as primeiras ").append(MAX_AVISOS).append('.');
        return s.toString();
    }

    /** Só os avisos do app pedido; todos, se o pedido não diz um app. */
    static List<Aviso> doApp(List<Aviso> avisos, String pedido) {
        if (pedido.isEmpty()) return avisos;
        List<String> nomes = new ArrayList<>();
        for (Aviso a : avisos) nomes.add(a.app);
        int i = Interprete.melhorApp(pedido, nomes);
        List<Aviso> r = new ArrayList<>();
        if (i >= 0) for (Aviso a : avisos) if (a.app.equals(nomes.get(i))) r.add(a);
        return r;
    }
}
