package br.quantum.assistente;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Uma notificação aberta no celular, só com o que aparece na tela. Vive só na memória, enquanto a resposta é montada. */
final class Aviso {
    private static final int MAX_LINHA = 300;
    private static final int MAX_AVISOS = 40;
    private static final Pattern FALA_DE_CODIGO = Pattern.compile("(?iu)c[oó]d(?:igo|e)|token|senha|\\bpin\\b|\\botp\\b|verifica|autentica|entrar|acess[oa]|login|compartilhe|confirma");
    static final Pattern CODIGO = Pattern.compile("(?<![\\p{L}\\d])(?:(?:[A-Z]{1,3}-)?\\d(?:[ -]?\\d){3,7}|(?=[A-Z]*\\d)(?=\\d*[A-Z])[A-Z\\d]{5,10})(?![\\p{L}\\d])");

    private static final Pattern CONTADOR = Pattern.compile("(?iu)\\s*\\(\\d+ (?:novas )?(?:mensage(?:m|ns)|messages?)(?: novas?)?\\)(?:: .*)?$");
    private static final Pattern CONTADOR_NO_FIM = Pattern.compile("(?iu)\\s*\\(\\d+ (?:novas )?(?:mensage(?:m|ns)|messages?)(?: novas?)?\\)$");
    // Mesma ideia da lista do "agir" no PC: nestes, quem responde é o Flavio, no próprio app.
    private static final Pattern FORA = Pattern.compile("\\b(?:senha|token|banco|bank|bancario|itau|bradesco|santander|nubank|nu|caixa|sicoob|sicredi|btg|inter|c6|pix|boleto|cartao|credito|paypal|mercado pago|picpay|pagamento|pagbank|carteira|wallet)\\b");

    /** Só para o resumo: aqui sobra cuidado, porque o texto sairia do celular. */
    private static final Pattern FORA_DO_RESUMO = Pattern.compile("\\b(?:senhas|tokens|bancos|bancaria|cartoes|pagamentos|boletos|faturas?|compra (?:aprovada|negada|recusada|no valor))\\b");

    final String chave;
    final String app;
    final String titulo;
    final String texto;
    final boolean limpavel;
    /** Hora da última mudança: diz se a notificação ainda é a mesma que apareceu no cartão. */
    final long quando;
    /** Nome da conversa, sem o contador de mensagens nem quem escreveu por último. */
    final String conversa;
    final boolean grupo;
    /** O app oferece responder por aqui. */
    final boolean respondivel;
    /** O botão de responder que estava na notificação: o "Fazer" vale só para ele. */
    Notificacoes.Resposta resposta;

    Aviso(String chave, String app, String titulo, String texto, boolean limpavel, long quando) {
        this(chave, app, titulo, texto, limpavel, quando, "", false, false);
    }

    Aviso(String chave, String app, String titulo, String texto, boolean limpavel, long quando, String conversa, boolean grupo, boolean respondivel) {
        this.chave = chave;
        this.app = limpo(app);
        this.titulo = limpo(titulo);
        this.texto = limpo(texto);
        this.limpavel = limpavel;
        this.quando = quando;
        boolean temNome = conversa != null && !conversa.isEmpty();
        String nome = limpo(temNome ? conversa : titulo);
        Matcher m = (temNome ? CONTADOR_NO_FIM : CONTADOR).matcher(nome);
        // Grupo sem nome próprio: o título é de quem escreveu, e responder achando que é a pessoa iria para o grupo todo.
        this.conversa = grupo && !temNome && !nome.contains(": ") ? "" : m.find() && m.start() > 0 ? nome.substring(0, m.start()).trim() : nome;
        this.grupo = grupo;
        this.respondivel = respondivel;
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

    /** Quantas há de cada app, sem mostrar o que dizem: "WhatsApp (3), Gmail (1)". */
    static String contagem(List<Aviso> avisos) {
        Map<String, Integer> n = new LinkedHashMap<>();
        for (Aviso a : avisos) if (!a.linha().isEmpty()) n.merge(a.app, 1, Integer::sum);
        StringBuilder s = new StringBuilder();
        for (Map.Entry<String, Integer> e : n.entrySet()) s.append(s.length() == 0 ? "" : ", ").append(e.getKey()).append(" (").append(e.getValue()).append(')');
        return s.toString();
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

    /** Banco, pagamento ou senha, no app, na conversa ou no texto: não vai para a IA. */
    boolean reservado() {
        String t = Interprete.normalizar(app + " " + conversa + " " + titulo + " " + texto);
        // A chave do Android começa com "usuário|pacote|": o pacote reconhece um app cujo nome não diz que é de banco.
        String[] partes = chave == null ? new String[0] : chave.split("\\|", 3);
        return FORA.matcher(t).find() || FORA_DO_RESUMO.matcher(t).find() || (partes.length == 3 && Privacidade.appReservado(partes[1]));
    }

    /** Motivo para não responder por aqui, ou null. */
    String motivoNaoResponder() {
        if (FORA.matcher(Interprete.normalizar(app + " " + conversa)).find()) return "parece ser de banco, pagamento ou senha";
        if (!semCodigo(texto).equals(texto)) return "parece ter um código de confirmação";
        return respondivel ? null : "o app não oferece responder pela notificação";
    }

    /** Para o cartão de responder. */
    String ultimaMensagem() { return linha(); }

    /**
     * As conversas com esse nome. O nome igual vence; sem igual, valem as que têm todas as palavras juntas. "Ana no Telegram"
     * só é separado em nome e app quando nenhuma conversa tem o nome inteiro.
     */
    static List<Aviso> comQuem(List<Aviso> todos, String quem, boolean soGrupo) {
        List<Aviso> avisos = new ArrayList<>();
        // Quem disse "grupo" não quer cair numa pessoa com nome parecido.
        for (Aviso a : todos) if (!soGrupo || a.grupo || Interprete.normalizar(a.conversa).contains("grupo")) avisos.add(a);
        List<Aviso> r = peloNome(avisos, quem);
        if (!r.isEmpty()) return r;
        Matcher m = Pattern.compile("(?iu)^(.+)\\s+(?:no|na|do|da|pelo|pela|via)\\s+(.+?)$").matcher(quem);
        return m.find() ? peloNome(doApp(avisos, m.group(2)), m.group(1)) : r;
    }

    private static List<Aviso> peloNome(List<Aviso> avisos, String quem) {
        String q = Interprete.normalizar(quem);
        List<Aviso> iguais = new ArrayList<>();
        List<Aviso> parecidas = new ArrayList<>();
        if (q.isEmpty()) return iguais;
        for (Aviso a : avisos) {
            // "Grupo: Ana" é o grupo, não a Ana: só conta o que vem antes dos dois-pontos.
            String nome = Interprete.normalizar(a.conversa.split(": ", 2)[0]);
            if (nome.equals(q)) iguais.add(a);
            else if ((" " + nome + " ").contains(" " + q + " ")) parecidas.add(a);
        }
        return iguais.isEmpty() ? parecidas : iguais;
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
