package br.quantum.assistente;

import br.quantum.assistente.Pedido.Tipo;
import java.text.Normalizer;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Transforma a frase num pedido, por regras fixas, sem internet e sem modelo de IA.
 * O que não casar com nenhuma regra vira PERGUNTA, que só sai do aparelho depois do "Fazer".
 */
public final class Interprete {
    private Interprete() {}

    private static final Map<String, Integer> NUMEROS = Map.ofEntries(
            Map.entry("um", 1), Map.entry("uma", 1), Map.entry("dois", 2), Map.entry("duas", 2), Map.entry("tres", 3),
            Map.entry("quatro", 4), Map.entry("cinco", 5), Map.entry("seis", 6), Map.entry("sete", 7), Map.entry("oito", 8),
            Map.entry("nove", 9), Map.entry("dez", 10), Map.entry("onze", 11), Map.entry("doze", 12), Map.entry("quinze", 15),
            Map.entry("vinte", 20), Map.entry("trinta", 30), Map.entry("quarenta", 40), Map.entry("cinquenta", 50));
    private static final String NUM = "(\\d{1,4}|(?:vinte|trinta|quarenta|cinquenta) e (?:uma?|dois|duas|tres|quatro|cinco|seis|sete|oito|nove)|"
            + String.join("|", NUMEROS.keySet()) + ")";

    private static final String CORTESIA = "^(?:(?:ei|oi|ola|ok|por favor|quantum|voce pode|pode|poderia|quero que voce)[ ,]+)+";
    private static final Pattern DURACAO = Pattern.compile("\\b" + NUM + " ?(horas?|h|minutos?|min|segundos?|s)\\b( e meia)?");
    private static final Pattern HORA = Pattern.compile(
            "\\b(?:(?:as|para as|pras|a) )?(meio dia|meia noite|(?:(?:as|a|pras) )" + NUM + "|\\d{1,2}(?=(?: ?h|:| e meia| horas| da (?:manha|tarde|noite))))"
            + "(?: ?(?:h|:|horas?)(?: ?(?:e )?(\\d{2}|meia))?\\b| e (meia|" + NUM.substring(1) + ")?(?: (?:minutos )?(?:da|de) (manha|tarde|noite|madrugada))?");

    private static final Pattern AVISOS = Pattern.compile(
            "^(?:(ver|veja|mostr(?:ar?|e)|list(?:ar?|e)|ler?|leia|quais(?: sao)?|resum(?:ir|e|a)|abr(?:ir|e|a)|limp(?:ar?|e)|apag(?:ar?|ue)|remov(?:er?|a)|tir(?:ar?|e)) )?"
            + "(?:(?:todas )?(?:as |a |minhas |minha |as minhas |a minha )?(ultimas? )?)?notificac(?:oes|ao)(?: novas?)?(?: (?:do|da|de) (.+))?$");

    private static final String RESPONDA = "(?iu)^(?:(?:ei|oi|olá|ola|ok|por favor|quantum|você pode|voce pode|pode|poderia|quero que você|quero que voce)[\\s,]+)*"
            + "respond(?:er?|a)\\s+(?:à|ao|a|o|para|pra|pro|na|no)\\s+(?:(?:a|o)\\s+)?(?:(?:mensagem|conversa|notificação|notificacao)\\s+(?:da|do|de)\\s+)?(grupo\\s+(?:da\\s+|do\\s+|de\\s+)?)?";
    /** O nome vai até o primeiro sinal de que o recado começou; o recado fica exatamente como foi dito. */
    private static final Pattern RESPOSTA = Pattern.compile(RESPONDA
            + "(.+?)(?:\\s*:\\s*|\\s*,\\s*(?:(?:dizendo|falando)(?:\\s+que(?!\\s+(?:horas?|dia)))?[\\s:]+)?|\\s+(?:dizendo|falando)(?:\\s+que(?!\\s+(?:horas?|dia)))?[\\s:]+|\\s+que(?!\\s+(?:horas?|dia))\\s+)(.+)$", Pattern.DOTALL);
    private static final Pattern RESPOSTA_VAZIA = Pattern.compile(RESPONDA + "[^?]{1,60}$");
    private static final int MAX_RESPOSTA = 1000;

    /** Tira acentos e pontuação solta, passa para minúsculas. Mantém ":" (horas). */
    static String normalizar(String t) {
        String s = Normalizer.normalize(t, Normalizer.Form.NFD).replaceAll("\\p{M}+", "").toLowerCase(Locale.ROOT);
        return s.replaceAll("[^a-z0-9:+ ]", " ").replaceAll("\\s+", " ").trim();
    }

    private static int numero(String s) {
        int e = s.indexOf(" e ");
        if (e > 0) return NUMEROS.get(s.substring(0, e)) + NUMEROS.get(s.substring(e + 3));
        Integer n = NUMEROS.get(s);
        return n != null ? n : Integer.parseInt(s);
    }

    public static Pedido entender(String original) {
        String bruto = original == null ? "" : original.trim();
        String n = normalizar(bruto).replaceFirst(CORTESIA, "");
        if (n.isEmpty()) return Pedido.de(Tipo.AJUDA);

        if (n.matches("ajuda|o que voce (?:faz|pode fazer|sabe fazer)|comandos")) return Pedido.de(Tipo.AJUDA);
        if (n.matches("(?:que horas sao|horas|que dia e hoje|qual (?:e )?a data(?: de hoje)?)(?: agora)?")) return Pedido.de(Tipo.HORA);
        if (n.matches("(?:como esta |quanto (?:tem|tenho) de |qual (?:e )?(?:o nivel d)?)?a? ?bateria(?: do celular)?(?: agora)?")) return Pedido.de(Tipo.BATERIA);
        if (n.matches("(?:quanto )?(?:tenho de )?(?:espaco|armazenamento)(?: livre)?(?: (?:tenho|tem|no celular|do celular|sobrou))*")) return Pedido.de(Tipo.ESPACO);

        Matcher m = Pattern.compile("^(ligar?|ligue|acender?|acenda|desligar?|desligue|apagar?|apague) (?:a )?lanterna$").matcher(n);
        if (m.find()) return Pedido.de(Tipo.LANTERNA, m.group(1).startsWith("desl") || m.group(1).startsWith("apag") ? 0 : 1, 0);

        m = Pattern.compile("^(aumentar?|aumente|subir?|suba|abaixar?|abaixe|baixar?|baixe|diminuir?|diminua) (?:o )?(?:volume|som)$").matcher(n);
        if (m.find()) return Pedido.de(Tipo.VOLUME, m.group(1).matches("aument.*|sub.*") ? 1 : -1, 0);

        if (n.matches("^(?:cri[ae]r?|coloc(?:ar?|que)|p(?:oe|or|onha)|inici(?:ar?|e)|marc(?:ar?|que)|ativ(?:ar?|e))? ?(?:um |o )?(?:timer|temporizador|cronometro)\\b.*|^cronometr(?:ar?|e)\\b.*")) return timer(n);
        if (n.matches("^(?:cri[ae]r?|coloc(?:ar?|que)|p(?:oe|or|onha)|marc(?:ar?|que)|ativ(?:ar?|e)|program(?:ar?|e))? ?(?:um |o )?(?:alarme|despertador)\\b.*|^me (?:acord(?:ar?|e)|despert(?:ar?|e))\\b.*")) {
            if (n.matches(".*\\b(?:amanha|segunda|terca|quarta|quinta|sexta|sabado|domingo|todo dia|todos os dias|dia \\d+)\\b.*")) {
                int[] h = hora(n);
                // O alarme do Android toca na próxima vez que der essa hora: "amanhã" só pode ser conferido na tela do Relógio.
                if (h != null) return new Pedido(Tipo.ALARME, "confira o dia", h[0], h[1], 0);
            }
            int[] h = hora(n);
            return h == null ? falta("Para que horas é o alarme? Por exemplo: alarme às 7h30.") : Pedido.de(Tipo.ALARME, h[0], h[1]);
        }

        if (n.matches("(?:(?:quero|vou|vamos|bora) )?(?:estudar|continuar (?:os |meus |os meus )?estudos|continuar estudando)(?: agora| hoje)?"
                + "|(?:(?:abr(?:ir|e|a)|ir (?:para|pra)|entrar na) )?(?:o |a |na |minha |meu )?(?:app (?:da )?)?(?:universidade(?: pessoal)?|meus estudos|trilha(?: de aprendizagem)?)")) return Pedido.de(Tipo.ESTUDAR);

        m = AVISOS.matcher(n);
        if (m.find()) {
            String verbo = m.group(1) == null ? "" : m.group(1);
            Tipo t = verbo.matches("resum.*") ? Tipo.AVISOS_RESUMIR
                    : verbo.matches("abr.*") ? Tipo.AVISOS_ABRIR
                    : verbo.matches("(?:limp|apag|remov|tir).*") ? Tipo.AVISOS_LIMPAR : Tipo.AVISOS_VER;
            String app = m.group(3) == null || m.group(3).matches("(?:hoje|agora|celular|telefone|aparelho|meu celular)") ? "" : m.group(3);
            return new Pedido(t, app, m.group(2) == null ? 0 : 1, 0, 0);
        }
        if (n.matches("(?:o que chegou|chegou (?:alguma coisa|algo)|tem (?:alguma )?(?:novidade|notificacao)(?: nova)?)(?: (?:pra|para) mim)?")) return Pedido.de(Tipo.AVISOS_VER);

        m = Pattern.compile("^(?:ligar?|ligue|ativar?|ative|desligar?|desligue|desativar?|desative) (?:o |a )?(wi ?fi|bluetooth|internet)$").matcher(n);
        // O Android não deixa um app comum ligar ou desligar isso sozinho: abrimos a tela certa.
        if (m.find()) return Pedido.de(Tipo.AJUSTES, m.group(1).equals("bluetooth") ? "bluetooth" : "internet");

        m = Pattern.compile("^(?:ligar?|ligue|telefonar?|telefone|fazer? uma ligacao) (?:para|pra|pro|ao)(?: (?:o|a))? (.+)$").matcher(n);
        if (m.find()) {
            String fone = m.group(1).replaceAll("[ :]", "");
            // Número digitado vai para o discador; nome abre a lista de contatos, sem o app ler a agenda.
            return Pedido.de(Tipo.LIGAR, fone.matches("\\+?\\d{3,15}") ? fone : "");
        }

        if (n.matches("^(?:mand(?:ar?|e)|envi(?:ar?|e)|escrev(?:er?|a)) (?:uma? )?(?:mensagem|sms|whatsapp|zap)\\b.*")) {
            Matcher t = Pattern.compile("(?iu)(?:\\bdizendo(?:\\s+que)?\\b|\\bfalando(?:\\s+que)?\\b|:)\\s*(.+)$", Pattern.DOTALL).matcher(bruto);
            return t.find() ? Pedido.de(Tipo.MENSAGEM, t.group(1).trim()) : falta("O que devo escrever? Por exemplo: mandar mensagem dizendo chego em 10 minutos.");
        }

        m = RESPOSTA.matcher(bruto);
        boolean comTexto = m.find();
        // "Responda a pergunta: ..." é para a IA, não para uma conversa.
        if (!n.matches("respond(?:er?|a) (?:(?:a|o|as|os|ao|aos|para|pra|estas?|essas?|minhas?|umas?) )*(?:perguntas?|questao|questoes|duvidas?|seguintes?|exercicios?|mim|isto|isso|que)\\b.*")) {
            if (comTexto) {
                String t = m.group(3).trim();
                // "Ana, João e Pedro: oi": sem isto, iria só para a Ana e com os outros nomes dentro do recado.
                if (t.matches("(?s)[^:]{0,60}\\be\\s+[^:\\s]+\\s*:\\s.*")) return falta("Respondo uma conversa por vez. Por exemplo: responder a Ana: já chego.");
                return t.length() > MAX_RESPOSTA ? falta("A resposta ficou longa demais para enviar por aqui (até " + MAX_RESPOSTA + " letras).")
                        : Pedido.responder(m.group(2).trim(), m.group(1) != null, t);
            }
            if (RESPOSTA_VAZIA.matcher(bruto).find()) return falta("O que devo responder? Por exemplo: responder a Ana no WhatsApp: chego em 10 minutos.");
        }

        String resto = depois(bruto, "(?:como chegar|rota|caminho|naveg(?:ar?|ue)|me lev(?:ar?|e))\\s+(?:até|ate|para|pra|pro|em|ao|à|a|no|na)(?:\\s+(?:o|a|ao|à))?");
        if (resto != null) return Pedido.de(Tipo.ROTA, resto);

        resto = depois(bruto, "(?:pesquis(?:ar?|e)|busc(?:ar?|que)|procur(?:ar?|e))(?:\\s+(?:na\\s+internet|no\\s+google))?(?:\\s+(?:por|sobre))?");
        if (resto != null) return Pedido.de(Tipo.PESQUISA, resto);

        resto = depois(bruto, "(?:agend(?:ar?|e)|marc(?:ar?|que)|cri(?:ar?|e)\\s+(?:um\\s+)?(?:evento|compromisso)|(?:p[oô]r|coloc(?:ar?|que))\\s+na\\s+agenda)");
        if (resto != null) return agenda(resto);

        resto = depois(bruto, "(?:abr(?:ir?|e|a)|inici(?:ar?|e))(?:\\s+(?:o|a|os|as))?(?:\\s+(?:app|aplicativo)(?:\\s+(?:do|da|de))?)?");
        if (resto != null) {
            String alvo = normalizar(resto);
            if (alvo.matches("configuracoes|ajustes")) return Pedido.de(Tipo.AJUSTES, "geral");
            if (alvo.matches("(?:(?:configuracoes|ajustes) (?:de|do|da) )?(?:wi ?fi|internet|rede)")) return Pedido.de(Tipo.AJUSTES, "internet");
            if (alvo.matches("(?:(?:configuracoes|ajustes) (?:de|do|da) )?bluetooth")) return Pedido.de(Tipo.AJUSTES, "bluetooth");
            return Pedido.de(Tipo.ABRIR_APP, resto);
        }
        return Pedido.de(Tipo.PERGUNTA, bruto);
    }

    private static Pedido falta(String t) { return Pedido.de(Tipo.FALTA, t); }

    /** Devolve o texto original (com acentos) que vem depois do verbo, ou null se a frase não começa por ele. */
    private static String depois(String bruto, String verbo) {
        Matcher m = Pattern.compile("(?iu)^(?:(?:ei|oi|olá|ola|ok|por favor|quantum|você pode|voce pode|pode|poderia)[\\s,]+)*" + verbo + "\\s+(.+)$", Pattern.DOTALL)
                .matcher(bruto);
        if (!m.find()) return null;
        String r = m.group(1).replaceAll("[.!?\\s]+$", "").trim();
        return r.isEmpty() ? null : r;
    }

    private static Pedido timer(String n) {
        Matcher m = DURACAO.matcher(n);
        long total = 0;
        while (m.find()) {
            char u = m.group(2).charAt(0);
            int fator = u == 'h' ? 3600 : u == 'm' ? 60 : 1;
            total += (long) numero(m.group(1)) * fator + (m.group(3) != null ? fator / 2 : 0);
        }
        if (n.contains("meia hora")) total += 1800;
        if (total < 1 || total > 86400) return falta("De quanto tempo é o timer? Por exemplo: timer de 10 minutos (até 24 horas).");
        return Pedido.de(Tipo.TIMER, (int) total, 0);
    }

    /** {hora, minuto} ou null. */
    static int[] hora(String n) {
        Matcher m = HORA.matcher(n);
        while (m.find()) {
            String g = m.group(1);
            int h;
            if (g.equals("meio dia")) h = 12;
            else if (g.equals("meia noite")) h = 0;
            else {
                h = numero(g.replaceFirst("^(?:as|a|pras) ", ""));
            }
            String min = m.group(3) != null ? m.group(3) : m.group(4);
            int mi = min == null ? 0 : min.equals("meia") ? 30 : numero(min);
            String periodo = m.group(5);
            if (periodo != null) {
                if ((periodo.equals("tarde") || periodo.equals("noite")) && h >= 1 && h < 12) h += 12;
                else if (periodo.equals("noite") && h == 12) h = 0;
                else if (periodo.equals("madrugada") && h == 12) h = 0;
            }
            if (h >= 0 && h <= 23 && mi <= 59) return new int[] {h, mi};
        }
        return null;
    }

    private static Pedido agenda(String resto) {
        String n = normalizar(resto);
        int dias = n.contains("depois de amanha") ? 2 : n.matches(".*\\bamanha\\b.*") ? 1 : 0;
        int[] h = hora(n);
        // O título vai inteiro para o formulário da agenda; quem confere e salva é o Flavio.
        return new Pedido(Tipo.AGENDA, resto, h == null ? -1 : h[0], h == null ? 0 : h[1], dias);
    }

    /** Índice do app cujo nome mais combina com o pedido, ou -1. Exato vence começo, que vence parte do nome. */
    static int melhorApp(String pedido, List<String> nomes) {
        String p = normalizar(pedido);
        if (p.isEmpty()) return -1;
        int melhor = -1;
        int nota = 0;
        for (int i = 0; i < nomes.size(); i++) {
            String nome = normalizar(nomes.get(i));
            int v = nome.equals(p) ? 4
                    : nome.replace(" ", "").equals(p.replace(" ", "")) ? 3
                    : nome.startsWith(p) ? 2
                    : p.length() >= 3 && (" " + nome + " ").contains(" " + p + " ") ? 1 : 0;
            if (v > nota || (v == nota && v > 0 && nomes.get(i).length() < nomes.get(melhor).length())) {
                nota = v;
                melhor = i;
            }
        }
        return melhor;
    }
}
