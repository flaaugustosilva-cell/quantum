package br.quantum.assistente;

import java.util.List;

/** Texto lido da tela, já limpo e com dados pessoais evidentes trocados. Vive só na memória e é entregue uma vez. */
final class TextoDaTela {
    /** Limite do trecho aceito pela ponte. */
    static final int MAX = 3000;

    final String app;
    final String texto;
    final boolean cortado;

    private static TextoDaTela ultimo;

    private TextoDaTela(String app, String texto, boolean cortado) {
        this.app = app;
        this.texto = texto;
        this.cortado = cortado;
    }

    /** Null se não sobrou nada para ler. */
    static TextoDaTela montar(String app, List<String> partes) {
        StringBuilder s = new StringBuilder();
        String anterior = "";
        for (String p : partes) {
            if (s.length() > 2 * MAX) break;
            if (p.length() > 2 * MAX) p = p.substring(0, 2 * MAX);
            String t = p.replaceAll("[\\s\\p{Cntrl}]+", " ").trim();
            if (t.isEmpty() || t.equals(anterior)) continue;
            s.append(s.length() == 0 ? "" : "\n").append(t);
            anterior = t;
        }
        return s.length() == 0 ? null : limitar(app, s.toString());
    }

    static TextoDaTela limitar(String app, String t) {
        boolean cortado = t.length() > 2 * MAX;
        // Corta antes de procurar dados pessoais, senão um texto gigante trava a tela. Tira também os caracteres
        // invisíveis: o cartão precisa mostrar tudo o que vai ser enviado.
        String limpo = (cortado ? t.substring(0, 2 * MAX) : t).replaceAll("[\\p{Cf}\\p{Co}\\p{Cs}]+", "");
        // Um telefone cortado ao meio escaparia da busca: a última palavra incompleta sai.
        if (cortado) limpo = limpo.replaceFirst("\\S{0,100}$", "");
        limpo = Privacidade.mascarar(limpo);
        cortado = cortado || limpo.length() > MAX;
        return new TextoDaTela(app, limpo.length() > MAX ? limpo.substring(0, MAX) : limpo, cortado);
    }

    static synchronized void deixar(TextoDaTela t) { ultimo = t; }

    static synchronized void esquecer() { ultimo = null; }

    static synchronized TextoDaTela pegar() {
        TextoDaTela t = ultimo;
        ultimo = null;
        return t;
    }
}
