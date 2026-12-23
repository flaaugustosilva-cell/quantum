package br.quantum.assistente;

import java.util.List;

/** Texto lido da tela, já limpo e com dados pessoais evidentes trocados. Vive só na memória e é entregue uma vez. */
final class TextoDaTela {
    /** Limite do trecho aceito pela ponte. */
    static final int MAX = 3000;

    /** De onde veio, para o cartão: "da tela (app)", "das notificações" ou vazio. */
    final String origem;
    final String texto;
    final boolean cortado;
    /** Tela de banco, pagamento ou senhas: nada foi lido. */
    boolean reservada;

    private static TextoDaTela ultimo;

    private TextoDaTela(String origem, String texto, boolean cortado) {
        this.origem = origem;
        this.texto = texto;
        this.cortado = cortado;
    }

    static TextoDaTela reservada() {
        TextoDaTela t = new TextoDaTela("", "", false);
        t.reservada = true;
        return t;
    }

    /** Null se não sobrou nada para ler. */
    static TextoDaTela montar(String origem, List<String> partes) {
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
        return s.length() == 0 ? null : limitar(origem, s.toString());
    }

    static TextoDaTela limitar(String origem, String t) {
        boolean cortado = t.length() > 2 * MAX;
        // Corta antes de procurar dados pessoais, senão um texto gigante trava a tela. Tira também os caracteres
        // invisíveis: o cartão precisa mostrar tudo o que vai ser enviado.
        String limpo = (cortado ? t.substring(0, 2 * MAX) : t).replaceAll("[\\p{Cf}\\p{Co}\\p{Cs}]+", "");
        // Um telefone cortado ao meio escaparia da busca: a última palavra incompleta sai.
        if (cortado) limpo = limpo.replaceFirst("\\S{0,100}$", "");
        limpo = Privacidade.mascarar(limpo);
        cortado = cortado || limpo.length() > MAX;
        return new TextoDaTela(origem, limpo.length() > MAX ? limpo.substring(0, MAX) : limpo, cortado);
    }

    static synchronized void deixar(TextoDaTela t) { ultimo = t; }

    static synchronized void esquecer() { ultimo = null; }

    static synchronized TextoDaTela pegar() {
        TextoDaTela t = ultimo;
        ultimo = null;
        return t;
    }
}
