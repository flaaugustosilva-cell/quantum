package br.quantum.assistente;

import android.content.Context;
import android.content.SharedPreferences;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * O que o Flavio mandou guardar, na área privada do app. Só entra com o "Fazer", só aparece quando ele pergunta e nunca vai
 * para a IA: nenhum outro arquivo do app monta envio com o que está aqui.
 */
final class Memoria {
    private Memoria() {}

    static final int MAX = 200;
    private static final Set<String> VAZIAS = Set.of("qual", "quais", "quando", "onde", "quem", "quanto", "quantos", "quanta", "quantas", "como", "esta", "este", "esse", "essa", "isso", "isto", "para",
            "pra", "pelo", "pela", "meu", "minha", "meus", "minhas", "que", "uma", "dos", "das", "nos", "nas", "com", "por", "foi", "sao", "era", "tem", "tenho", "sobre", "mesmo", "agora", "hoje", "mim",
            "voce", "sabe", "lembra", "guardei", "anotei", "fica", "ficou", "deixei", "coloquei", "botei", "guardou", "anotou", "faz", "fazem", "fez", "estao", "estava", "posso", "sou", "devo", "de", "do", "da", "em", "no", "na", "ao",
            "um", "os", "as", "eu", "me", "se", "ou", "ele", "ela", "eles", "elas", "ser", "seu", "sua");
    /** Só decidem a busca quando não há outra palavra: "o nome da Ana" procura a Ana, mas "meu nome" procura o nome. */
    private static final Set<String> FRACAS = Set.of("numero", "nome", "chama", "mora", "moro", "moram");

    static final class Nota {
        final int id;
        final String texto;

        Nota(int id, String texto) {
            this.id = id;
            this.texto = texto;
        }

        @Override public String toString() { return "• " + texto; }
    }

    private static SharedPreferences gaveta(Context c) { return c.getSharedPreferences("memoria", Context.MODE_PRIVATE); }

    /** Na ordem em que foram guardadas. */
    static synchronized List<Nota> todas(Context c) {
        List<Nota> r = new ArrayList<>();
        for (Map.Entry<String, ?> e : gaveta(c).getAll().entrySet()) {
            if (!e.getKey().equals("proximo")) r.add(new Nota(Integer.parseInt(e.getKey()), String.valueOf(e.getValue())));
        }
        r.sort((x, y) -> Integer.compare(x.id, y.id));
        return r;
    }

    static synchronized boolean guardar(Context c, String texto) {
        if (todas(c).size() >= MAX) return false;
        int id = gaveta(c).getInt("proximo", 1);
        return gaveta(c).edit().putInt("proximo", id + 1).putString(String.valueOf(id), texto).commit();
    }

    static synchronized boolean esquecer(Context c, List<Nota> notas) {
        SharedPreferences.Editor e = gaveta(c).edit();
        for (Nota n : notas) e.remove(String.valueOf(n.id));
        return e.commit();
    }

    /** As palavras que contam numa pergunta, sem o "s" do plural. */
    private static List<String> palavras(String t) {
        List<String> r = new ArrayList<>();
        for (String p : Interprete.normalizar(t).split("[ :]+")) if (p.length() >= 2 && !VAZIAS.contains(p)) r.add(p.length() > 4 && p.endsWith("s") ? p.substring(0, p.length() - 1) : p);
        return r;
    }

    /** As notas em que aparecem todas as palavras que contam no pedido. */
    static List<Nota> sobre(Context c, String pedido) {
        String n = " " + Interprete.normalizar(pedido) + " ";
        boolean dele = n.matches(".* (?:meu|minha|meus|minhas|me|eu) .*");
        if (n.matches(".* (?:(?:eu )?me chamo|quem (?:eu )?sou(?: eu)?) .*")) {
            pedido = "meu nome";
            dele = true;
        }
        List<String> procura = palavras(pedido);
        boolean soFracas = FRACAS.containsAll(procura);
        if (!soFracas) procura.removeAll(FRACAS);
        List<Nota> r = achar(c, procura);
        if (!soFracas || !dele) return r;
        // "Qual é meu nome?" quer a nota "meu nome é...", e não "o nome do cachorro é...".
        List<Nota> suas = new ArrayList<>();
        for (Nota x : r) if ((" " + Interprete.normalizar(x.texto) + " ").matches(".* (?:(?:meu|minha) (?:" + String.join("|", procura) + ")|moro) .*")) suas.add(x);
        return suas.isEmpty() ? r : suas;
    }

    private static List<Nota> achar(Context c, List<String> procura) {
        List<Nota> r = new ArrayList<>();
        if (procura.isEmpty()) return r;
        for (Nota n : todas(c)) {
            List<String> tem = Arrays.asList(Interprete.normalizar(n.texto).split("[ :]+"));
            boolean todasAs = true;
            for (String p : procura) todasAs &= tem.stream().anyMatch(x -> x.equals(p) || x.equals(p + "s"));
            if (todasAs) r.add(n);
        }
        return r;
    }

    static String lista(List<Nota> notas) {
        StringBuilder s = new StringBuilder();
        for (Nota n : notas) s.append(s.length() == 0 ? "" : "\n").append(n);
        return s.toString();
    }
}
