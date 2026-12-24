package br.quantum.assistente;

import java.util.ArrayList;
import java.util.List;

/** Perguntas e respostas da IA nesta abertura do app. Vive só na memória e respeita os limites da ponte. */
final class Conversa {
    static final int MAX_TEXTO = 2000;
    static final int MAX_MENSAGENS = 11;
    static final int MAX_TOTAL = 8000;

    static final class Mensagem {
        final boolean minha;
        final String texto;
        Mensagem(boolean minha, String texto) {
            this.minha = minha;
            this.texto = texto;
        }
    }

    private final List<Mensagem> trocas = new ArrayList<>();

    void guardar(String pergunta, String resposta) {
        trocas.add(new Mensagem(true, cortar(pergunta)));
        trocas.add(new Mensagem(false, cortar(resposta)));
    }

    void limpar() { trocas.clear(); }

    int anteriores() { return trocas.size() / 2; }

    /** As trocas mais recentes que cabem no limite, terminando na pergunta nova. */
    List<Mensagem> para(String pergunta) {
        String p = cortar(pergunta);
        int total = p.length();
        int inicio = trocas.size();
        while (inicio >= 2 && trocas.size() - inicio + 3 <= MAX_MENSAGENS) {
            int mais = trocas.get(inicio - 1).texto.length() + trocas.get(inicio - 2).texto.length();
            if (total + mais > MAX_TOTAL) break;
            total += mais;
            inicio -= 2;
        }
        List<Mensagem> r = new ArrayList<>(trocas.subList(inicio, trocas.size()));
        r.add(new Mensagem(true, p));
        return r;
    }

    private static String cortar(String t) { return t.length() <= MAX_TEXTO ? t : t.substring(0, MAX_TEXTO); }
}
