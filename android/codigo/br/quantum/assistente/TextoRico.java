package br.quantum.assistente;

import android.graphics.Typeface;
import android.text.SpannableStringBuilder;
import android.text.Spanned;
import android.text.style.StyleSpan;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** A IA marca o texto com asteriscos e cerquilhas. Aqui eles viram negrito e marcadores, só para mostrar. */
final class TextoRico {
    private TextoRico() {}

    private static final Pattern TITULO = Pattern.compile("(?m)^[ \\t]*#{1,6}[ \\t]+(.+)$");
    private static final Pattern ITEM = Pattern.compile("(?m)^([ \\t]*)[*-][ \\t]+");
    private static final Pattern NEGRITO = Pattern.compile("\\*\\*(?=\\S)([^\\n]+?)(?<=\\S)\\*\\*");

    static CharSequence montar(String t) {
        String s = ITEM.matcher(TITULO.matcher(t).replaceAll("**$1**").replace("****", "**")).replaceAll("$1• ");
        SpannableStringBuilder b = new SpannableStringBuilder();
        Matcher m = NEGRITO.matcher(s);
        int fim = 0;
        while (m.find()) {
            b.append(s, fim, m.start());
            int inicio = b.length();
            b.append(m.group(1)).setSpan(new StyleSpan(Typeface.BOLD), inicio, b.length(), Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
            fim = m.end();
        }
        return b.append(s, fim, s.length());
    }
}
