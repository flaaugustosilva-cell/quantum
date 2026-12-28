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
 * O que não casar com nenhuma regra vira PERGUNTA, que só sai do aparelho depois do "Fazer" ou, se falada na conversa por voz, sem parecer recado.
 */
public final class Interprete {
    private Interprete() {}

    private static final Map<String, Integer> NUMEROS = Map.ofEntries(
            Map.entry("um", 1), Map.entry("uma", 1), Map.entry("dois", 2), Map.entry("duas", 2), Map.entry("tres", 3),
            Map.entry("quatro", 4), Map.entry("cinco", 5), Map.entry("seis", 6), Map.entry("sete", 7), Map.entry("oito", 8),
            Map.entry("nove", 9), Map.entry("dez", 10), Map.entry("onze", 11), Map.entry("doze", 12), Map.entry("treze", 13), Map.entry("quatorze", 14), Map.entry("catorze", 14), Map.entry("quinze", 15),
            Map.entry("dezesseis", 16), Map.entry("dezessete", 17), Map.entry("dezoito", 18), Map.entry("dezenove", 19),
            Map.entry("vinte", 20), Map.entry("trinta", 30), Map.entry("quarenta", 40), Map.entry("cinquenta", 50));
    private static final String NUM = "(\\d{1,4}|(?:(?:vinte|trinta|quarenta|cinquenta) e (?:uma?|dois|duas|tres|quatro|cinco|seis|sete|oito|nove)|"
            + String.join("|", NUMEROS.keySet()) + ")\\b)";

    private static final String CORTESIA = "^(?:(?:agora|entao|ei|oi|ola|ok|por favor|quantum|voce pode|pode|poderia|quero que voce)[ ,]+)+";
    static final String GENTILEZA = "(?:(?:agora|ent[aã]o|ei|oi|olá|ola|ok|por favor|quantum|você pode|voce pode|pode|poderia|quero que você|quero que voce)[\\s,]+)*";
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
    static final int MAX_RESPOSTA = 1000;

    /** Somado ao dia da semana (1 = segunda) em {@link Pedido#dias}. */
    static final int DIA_DA_SEMANA = 100;
    private static final List<String> SEMANA = List.of("segunda", "terca", "quarta", "quinta", "sexta", "sabado", "domingo");
    private static final Pattern DAQUI = Pattern.compile("\\b(?:em|daqui a|daqui) (?:(meia hora)\\b|" + NUM + " ?(?:(horas?|h)(?: ?(?:e )?(?:(meia)|(\\d{1,2})(?: ?(?:minutos?|min))?|"
            + NUM + " (?:minutos?|min)))?|(minutos?|min)|(dias?))\\b)");
    /** Hora no meio de texto livre. Grupos: 1 "às", 2 número, 3 "h", 4 e 5 minutos, 6 período. */
    private static final Pattern RELOGIO = Pattern.compile("\\b(?:(as|pras|a) )?(meio dia|meia noite|" + NUM.substring(1, NUM.length() - 1) + ")(?: ?(horas?\\b|h(?![a-z])|:))?"
            + "(?:(?<=[h:]) ?(\\d{2})\\b| (?:e )?(meia\\b(?! noite)|\\d{2}\\b(?= minutos|$| d[ae] )|" + String.join("\\b|", NUMEROS.keySet()) + "\\b(?= minutos|$| d[ae] )))?"
            + "(?: minutos)?(?: (?:da|de|a) (manha|tarde|noite|madrugada)\\b)?");
    /** O que eu não sei marcar: datas, repetição e tempos longos. Não pode virar outra hora em silêncio. */
    private static final Pattern NAO_SEI = Pattern.compile("\\b(?:dia (?:primeiro|" + NUM + ")|(?:semana|mes|ano) que vem|proxim[oa]s?|tod[oa]s? (?:o |a |os |as )?(?:dias?|semanas?|mes(?:es)?|manhas?|tardes?|noites?|segundas?|tercas?|quartas?|quintas?|sextas?|sabados?|domingos?)"
            + "|cada|diariamente|semanalmente|mensalmente|\\d+ em \\d+|(?:em|daqui a|daqui) " + NUM + " (?:segundos?|semanas?|mes|meses|anos?)"
            + "|janeiro|fevereiro|marco|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro)\\b");
    /** "Segunda via" e "quinta parcela" não são dia da semana. */
    private static final Pattern DIA = Pattern.compile("\\b(?:(sabado|domingo)|(segunda|terca|quarta|quinta|sexta)(?: feira\\b|(?=$| as | a | pras | ao | de manha| \\d|,)))");
    static final int MAX_MEMORIA = 300;
    static final int MAX_LEMBRETE = 200;

    /** Tira acentos e pontuação solta, passa para minúsculas. Mantém ":" (horas). */
    static String normalizar(String t) {
        String s = Normalizer.normalize(t, Normalizer.Form.NFD).replaceAll("\\p{M}+", "").toLowerCase(Locale.ROOT);
        return s.replaceAll("[^a-z0-9:+ ]", " ").replaceAll("\\s+", " ").trim();
    }

    /** O valor de um número dito por extenso numa palavra só, ou null. */
    static Integer numeroFalado(String p) { return NUMEROS.get(p); }

    private static int numero(String s) {
        int e = s.indexOf(" e ");
        if (e > 0) return NUMEROS.get(s.substring(0, e)) + NUMEROS.get(s.substring(e + 3));
        Integer n = NUMEROS.get(s);
        return n != null ? n : Integer.parseInt(s);
    }

    public static Pedido entender(String original) {
        String bruto = original == null ? "" : original.trim();
        String n = semCortesia(bruto);
        if (n.isEmpty()) return Pedido.de(Tipo.AJUDA);

        if (n.matches("ajuda|o que voce (?:faz|pode fazer|sabe fazer)|comandos")) return Pedido.de(Tipo.AJUDA);
        String[] mexer = Mexer.entender(bruto);
        if (mexer != null) return Pedido.mexer(mexer[0], mexer[1]);
        String duvida = Mexer.duvida(bruto);
        if (duvida != null) return falta("Isso parece um pedido para eu mexer em \"" + duvida + "\". Se for, repita sem a interrogação. Se for uma pergunta para a IA, comece com \"o que\" ou \"como\". Nada foi enviado.");
        if (n.matches("(?:(?:ver|veja|mostr(?:ar?|e)|list(?:ar?|e)|quais(?: sao)?) )?(?:os )?(?:apps|aplicativos) (?:liberados|que voce pode mexer)|(?:em )?quais (?:apps|aplicativos) (?:voce pode mexer|estao liberados)")) return Pedido.liberar("", -1);
        Matcher lib = Pattern.compile("^(?:(?:liber(?:ar?|e)|autoriz(?:ar?|e)) (?:(?:o |a )?(?:app|aplicativo) (?:d[oae] )?(.+?)(?: (?:para|pra) (?:voce|o quantum)?(?: ?mexer)?)?|(?:o |a )?(.+?) (?:para|pra) (?:(?:voce|o quantum) )?mexer)"
                + "|(bloque(?:ar?|ie)|tir(?:ar?|e)|remov(?:er?|a)) (?:o |a )?(?:(?:app|aplicativo) (?:d[oae] )?(.+?)(?: da lista)?|(.+?) da lista)(?: de apps(?: liberados)?)?)$").matcher(n);
        if (lib.find()) {
            for (int g : new int[] {1, 2, 4, 5}) if (lib.group(g) != null) return Pedido.liberar(lib.group(g), lib.group(3) == null ? 1 : 0);
        }
        if (n.matches("(?:que horas sao|horas|que dia e hoje|qual (?:e )?a data(?: de hoje)?)(?: agora)?")) return Pedido.de(Tipo.HORA);
        if (n.matches("(?:como (?:esta|ta) |quanto (?:tem|tenho|resta|falta) d[ea] |quanto de |qual (?:e )?(?:o nivel d)?)?a? ?bateria(?: do celular)?(?: (?:eu )?(?:tenho|tem|resta))?(?: agora)?")) return Pedido.de(Tipo.BATERIA);
        if (n.matches("(?:quanto )?(?:tenho de )?(?:espaco|armazenamento)(?: livre)?(?: (?:eu tenho|ainda tenho|tenho|tem|no celular|do celular|sobrou))*")) return Pedido.de(Tipo.ESPACO);

        String conta = Contas.responder(bruto, java.time.LocalDate.now());
        if (conta != null) return Pedido.de(Tipo.CONTA, conta);

        String musica = " (?:a |o |de |minha |essa |esta )*(?:musica|som|audio|podcast|video)";
        if (n.matches("(?:paus(?:ar?|e)|par(?:ar?|e)|interromp(?:er?|a))" + musica)) return Pedido.de(Tipo.MUSICA, android.view.KeyEvent.KEYCODE_MEDIA_PAUSE, 0);
        if (n.matches("(?:continu(?:ar?|e)|volt(?:ar?|e)|despaus(?:ar?|e)|to(?:car?|que)|toque|solt(?:ar?|e))(?: a tocar)?(?: uma)?" + musica)) return Pedido.de(Tipo.MUSICA, android.view.KeyEvent.KEYCODE_MEDIA_PLAY, 0);
        if (n.matches("(?:(?:to(?:car?|que)|toque|ir para|vai para|pass(?:ar?|e)(?: para)?) )?(?:a )?proxima(?: musica| faixa)|(?:pul(?:ar?|e)|tro(?:car?|que)|mud(?:ar?|e))" + musica)) return Pedido.de(Tipo.MUSICA, android.view.KeyEvent.KEYCODE_MEDIA_NEXT, 0);
        if (n.matches("(?:(?:to(?:car?|que)|toque|volt(?:ar?|e)(?: para)?) )?(?:a )?(?:musica|faixa) anterior")) return Pedido.de(Tipo.MUSICA, android.view.KeyEvent.KEYCODE_MEDIA_PREVIOUS, 0);
        // "Tocar violão é difícil?" é pergunta; o pedido vem como "toca" ou "toque".
        String tocar = bruto.endsWith("?") ? null : depois(bruto, "(?:toca|toque|coloca\\s+para\\s+tocar)(?:\\s+(?:a|as|uma|um|o)\\b)?(?:\\s+m[uú]sicas?\\b)?(?:\\s+(?:de|do|da)\\b)?(?!\\s+(?:no|na|em|nesse|neste)\\s)");
        if (tocar != null) return Pedido.de(Tipo.TOCAR, tocar);
        if (n.matches("(?:abr(?:ir|e|a) (?:a )?camera|(?:tir(?:ar?|e)|bat(?:er?|a)) (?:uma )?(?:foto|selfie))")) return Pedido.de(Tipo.CAMERA, 0, 0);
        if (n.matches("(?:grav(?:ar?|e)|faz(?:er)?|faca) (?:um )?video|film(?:ar?|e)")) return Pedido.de(Tipo.CAMERA, 1, 0);

        Matcher m = Pattern.compile("^(ligar?|ligue|acender?|acenda|desligar?|desligue|apagar?|apague) (?:a )?lanterna$").matcher(n);
        if (m.find()) return Pedido.de(Tipo.LANTERNA, m.group(1).startsWith("desl") || m.group(1).startsWith("apag") ? 0 : 1, 0);

        m = Pattern.compile("^(aumentar?|aumente|subir?|suba|abaixar?|abaixe|baixar?|baixe|diminuir?|diminua) (?:o )?(?:volume|som)$").matcher(n);
        if (m.find()) return Pedido.de(Tipo.VOLUME, m.group(1).matches("aument.*|sub.*") ? 1 : -1, 0);

        if (n.matches("^(?:cri[ae]r?|colo(?:car?|que)|p(?:oe|or|onha)|inici(?:ar?|e)|mar(?:car?|que)|ativ(?:ar?|e))? ?(?:um |o )?(?:timer|temporizador|cronometro)\\b.*|^cronometr(?:ar?|e)\\b.*")) return timer(n);
        if (n.matches("^(?:cri[ae]r?|colo(?:car?|que)|p(?:oe|or|onha)|mar(?:car?|que)|ativ(?:ar?|e)|program(?:ar?|e))? ?(?:um |o )?(?:alarme|despertador)\\b.*|^(?:me (?:acord(?:ar?|e)|despert(?:ar?|e))|acord(?:ar?|e) eu)\\b.*")) {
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

        String onde = "(?:\\s+(?:a[ií]|na\\s+(?:sua\\s+)?mem[oó]ria))?", que = "(?:\\s*:|\\s+(?:de\\s+)?que\\b)";
        // Com "que" ou dois-pontos o pedido é claro, mesmo falado como pergunta: "você pode guardar que...?".
        String guardar = depois(bruto, "(?:guard(?:ar?|e)|anot(?:ar?|e)|memoriz(?:ar?|e)|lembre-se|n[aã]o\\s+(?:se\\s+)?esque[cç]a|salv(?:ar?|e))" + onde + que);
        // Sem isso, "guardar dinheiro" e "guarda-roupa barato" continuam sendo pergunta.
        if (guardar == null && !bruto.endsWith("?")) {
            guardar = depois(bruto, "(?:guarde|anot(?:ar?|e)|memoriz(?:ar?|e)|guard(?:ar?)(?=\\s+(?:a[ií]|na\\s+mem[oó]ria|[oa]s?|meus?|minhas?)\\s))(?!\\s+na\\s+agenda)" + onde);
        }
        if (guardar != null) {
            return guardar.length() > MAX_MEMORIA ? falta("Ficou longo demais para guardar (até " + MAX_MEMORIA + " letras).") : Pedido.de(Tipo.GUARDAR, guardar);
        }
        if (n.matches("(?:o que (?:voce )?(?:sabe|lembra|guardou|tem guardado)(?: (?:sobre|de) mim)?|o que (?:eu )?(?:guardei|anotei|mandei guardar)|(?:(?:ver|veja|mostr(?:ar?|e)|list(?:ar?|e)) )?(?:a |sua |a sua |as |minhas |as minhas )?(?:memoria|anotacoes))")) {
            return Pedido.lembrar("", bruto);
        }
        m = Pattern.compile("(?iu)^" + GENTILEZA + "(?:o que (?:voc[eê] |eu )?(?:sabe|lembra|guardou|guardei|anotei) (?:sobre|d[eoa])|(?:procur(?:ar?|e)|bus(?:car?|que)) na (?:sua |minha )?mem[oó]ria(?: por| sobre)?)\\s+(.+?)[?.!\\s]*$").matcher(bruto);
        if (m.find()) return Pedido.lembrar(m.group(1), bruto);
        if (n.matches("(?:esquec(?:er?|a) tudo|(?:apag(?:ar?|ue)|limp(?:ar?|e)) (?:toda )?(?:a |sua |a sua |minha |a minha )?memoria(?: toda| inteira)?|(?:apag(?:ar?|ue)|limp(?:ar?|e)) (?:todas )?(?:as )?(?:minhas )?anotacoes)")) return Pedido.de(Tipo.ESQUECER);
        String esquecer = depois(bruto, "(?:esque[cç](?:er?|a)|(?:apag(?:ar?|ue)|tir(?:ar?|e))\\s+(?:da\\s+mem[oó]ria|(?:a\\s+)?anota[cç][aã]o))(?:\\s+(?:sobre|que|de|do|da|o|a)\\b)?");
        if (esquecer != null) return Pedido.de(Tipo.ESQUECER, esquecer);

        if (n.matches("(?:como (?:esta|ta|e|vai ser|sera|fica) (?:o )?meu dia|(?:(?:ver|veja|mostr(?:ar?|e)|me (?:de|da)|faz(?:er)?|faca) )?(?:o |um )?resumo (?:do (?:meu )?|de meu )dia|(?:resum(?:ir|a|e)|(?:ver|veja|mostr(?:ar?|e))) (?:o )?meu dia|meu dia)(?: (?:de )?hoje)?")) return Pedido.de(Tipo.DIA);
        if (n.matches("(?:(?:ver|veja|mostr(?:ar?|e)|list(?:ar?|e)|quais(?: sao)?) )?(?:os |meus |os meus )?lembretes")) return Pedido.de(Tipo.LEMBRETES_VER);
        m = Pattern.compile("^(?:apag(?:ar?|ue)|cancel(?:ar?|e)|remov(?:er?|a)|tir(?:ar?|e)|exclu(?:ir?|a)) ((?:todos )?(?:os )?(?:meus )?lembretes|(?:o |meu |o meu )?lembrete(?:(?: (?:de|do|da|para|pra))? (.+))?)$").matcher(n);
        if (m.find()) return m.group(2) == null && !m.group(1).endsWith("s") ? falta("Qual lembrete? Diga uma palavra dele, por exemplo: apagar o lembrete do remédio.") : Pedido.de(Tipo.LEMBRETES_APAGAR, m.group(2) == null ? "" : m.group(2));
        String lembrar = depois(bruto, "(?:me\\s+(?:lembr(?:ar?|e)|avis(?:ar?|e))|lembr(?:ar?|e)(?:-me|-se)?|n[aã]o\\s+(?:se\\s+)?esque[cç]a|(?:cri(?:ar?|e)\\s+)?(?:um\\s+)?lembrete)(?:\\s*:|(?:\\s+(?:de|do|da|que|para|pra)\\b)?)");
        if (lembrar != null) {
            Pedido p = lembrete(lembrar);
            // "Lembra da nossa conversa?" é pergunta; só "me lembre de..." sem hora merece o "para quando?".
            if (p.tipo != Tipo.FALTA || !(bruto.endsWith("?") || n.startsWith("lembra "))) return p;
        }

        m = Pattern.compile("^(?:(?:o que|que) (?:eu )?(?:tenho|tem)(?: (?:marcado|agendado|para fazer|pra fazer))?(?: (?:na|em) (?:minha )?agenda)?|(?:(?:ver|veja|mostr(?:ar?|e)|ler?|leia|qual(?: e)?|como esta) )?(?:a |minha |a minha |os |meus |os meus )?(?:agenda|compromissos))"
                + "(?: (?:de|da|do|para|pra|nesta|na))?(?: (hoje|amanha|depois de amanha|(?:esta |essa |minha )?semana|(?:proximos )?7 dias))?(?: na (?:minha )?agenda)?$").matcher(n);
        if (m.find() && (m.group(1) != null || n.contains("agenda") || n.contains("compromisso") || n.contains("marcado"))) {
            String d = m.group(1) == null ? "hoje" : m.group(1);
            return Pedido.de(Tipo.AGENDA_VER, d.equals("amanha") ? 1 : d.startsWith("depois") ? 2 : 0, d.contains("semana") || d.contains("dias") ? 7 : 1);
        }

        m = AVISOS.matcher(n);
        if (m.find()) {
            String verbo = m.group(1) == null ? "" : m.group(1);
            Tipo t = verbo.matches("resum.*") ? Tipo.AVISOS_RESUMIR
                    : verbo.matches("abr.*") ? Tipo.AVISOS_ABRIR
                    : verbo.matches("(?:limp|apag|remov|tir).*") ? Tipo.AVISOS_LIMPAR : Tipo.AVISOS_VER;
            String app = m.group(3) == null || m.group(3).matches("(?:hoje|agora|celular|telefone|aparelho|meu celular)") ? "" : m.group(3);
            return new Pedido(t, app, m.group(2) == null ? 0 : 1, 0, 0);
        }
        if (n.matches("(?:o que chegou|chegou (?:alguma coisa|algo)|(?:eu )?(?:tem|tenho) (?:alguma |algum )?(?:novidade|notificacao|notificacoes|mensagem|mensagens|aviso)(?: novas?| novo)?|quantas notificacoes (?:eu )?(?:tenho|tem))(?: (?:pra|para) mim)?")) return Pedido.de(Tipo.AVISOS_VER);

        m = Pattern.compile("^(?:ligar?|ligue|ativar?|ative|desligar?|desligue|desativar?|desative) (?:o |a )?(wi ?fi|bluetooth|internet)$").matcher(n);
        // O Android não deixa um app comum ligar ou desligar isso sozinho: abrimos a tela certa.
        if (m.find()) return Pedido.de(Tipo.AJUSTES, m.group(1).equals("bluetooth") ? "bluetooth" : "internet");

        m = Pattern.compile("^(?:(?:(?:ligar?|ligue|ativar?|ative|desligar?|desligue|desativar?|desative|mud(?:ar?|e)|aument(?:ar?|e)|diminu(?:ir?|a)|abr(?:ir|e|a)) )?(?:o |a |as |os )?(?:(?:ajustes?|configurac(?:ao|oes)) (?:de |do |da |dos |das )?)?)"
                + "(modo aviao|brilho|tela|modo escuro|localizacao|gps|economia de bateria|bateria|modo silencioso|nao perturbe|som|toque|armazenamento|acessibilidade|data e hora|idioma|aplicativos|apps|senha|seguranca)(?: do celular| da tela)?$").matcher(n);
        // Só com um verbo ou "ajustes": "tela" ou "bateria" sozinhos não pedem para abrir nada.
        if (m.find() && !m.group(1).equals(n)) return Pedido.de(Tipo.AJUSTES, m.group(1));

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
                if (t.matches("(?s)[^:]{0,60}\\be\\s+[^:\\s]+\\s*:\\s.*")) return falta("Respondo uma conversa por vez. Por exemplo: responder a Ana dizendo já chego.");
                return t.length() > MAX_RESPOSTA ? falta("A resposta ficou longa demais para enviar por aqui (até " + MAX_RESPOSTA + " letras).")
                        : Pedido.responder(m.group(2).trim(), m.group(1) != null, t);
            }
            if (RESPOSTA_VAZIA.matcher(bruto).find()) return falta("O que devo responder? Por exemplo: responder a Ana no WhatsApp dizendo chego em 10 minutos.");
        }

        String resto = depois(bruto, "(?:como chegar|rota|caminho|naveg(?:ar?|ue)|me lev(?:ar?|e))\\s+(?:até|ate|para|pra|pro|em|ao|à|a|no|na)(?:\\s+(?:o|a|ao|à))?");
        if (resto != null) return Pedido.de(Tipo.ROTA, resto);

        resto = depois(bruto, "(?:pesquis(?:ar?|e)|bus(?:car?|que)|procur(?:ar?|e))(?:\\s+(?:na\\s+internet|no\\s+google))?(?:\\s+(?:por|sobre))?");
        if (resto != null) return Pedido.de(Tipo.PESQUISA, resto);

        resto = depois(bruto, "(?:agend(?:ar?|e)|anot(?:ar?|e)\\s+na\\s+(?:minha\\s+)?agenda|mar(?:car?|que)|cri(?:ar?|e)\\s+(?:um\\s+)?(?:evento|compromisso)|(?:p[oô]r|colo(?:car?|que))\\s+na\\s+agenda)");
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

    /** "Preciso avisar a Ana" e "me ajuda a responder" são o mesmo pedido que "avisa" e "responde". */
    private static final String VONTADE = "(?:(?:eu|voce|quero|queria|preciso|precisava|vou|vamos|bora|gostaria(?: de)?|tenho que|tenho de|tem que|tem como|da para|da pra|daria para|daria pra|consegue|conseguiria|podia|pode|poderia"
            + "|que voce|sera que|nao posso|nao quero|nao deixa eu|deixa eu|me ajud(?:ar?|e) a|me ajud(?:ar?|e)|me faz|faz|um favor|por favor|por gentileza|bom dia|boa tarde|boa noite|olha|escuta|ei|oi|ola|ok|quantum|e|ai|ja|agora|entao|depois|tambem) )*";
    private static final Pattern RECADO = Pattern.compile("^" + VONTADE + "(?:(?:respond|convid|adicion|acrescent|cancel|deposit|compartilh|encomend|mand|envi|avis|encaminh|guard|anot|memoriz|salv|lembr|esque|nao (?:se )?esque|apag|agend|marc|compr|notifi[cq]|telefon)\\w*|(?:digit(?:ar?|e)|clique|clica|aperte|aperta)\\b"
            + "|(?:inform(?:ar?|e|asse)|comuni(?:car?|que)|cham(?:ar?|e)|deix(?:ar?|e)(?! (?:mais|menos)\\b)|post(?:ar?|e)|publi(?:car?|que)|grav(?:ar?|e)|registr(?:ar?|e)|colo(?:car?|que)|inclu(?:ir?|a)|desmar(?:car?|que)|remar(?:car?|que)|reserv(?:ar?|e)|transf(?:ere|erir?|ira)|confirm(?:ar?|e)|pag(?:ar?|ue)"
            + "|(?:diz|diga)(?! (?:(?:para|pra) mim |ai )?(?:qual|quais|o que|quem|como|quanto|quando|onde|por que|uma?)\\b(?!.*\\b(?:para|pra|pro|ao|com) (?!mim|eu)))|dizer|dissesse|avisei|lig(?:ar?|ue)|procur\\w*|busc\\w*|busque)\\b(?! (?:de|do|da) )"
            + "|(?:faz |faca |fazer )?(?:uma? |[oa] )?(?:pix|pagamento|deposito|transferencia|pedido|post) (?:para|pra|pro|de \\d+|no|na|ao)\\b|fal(?:ar?|e) que\\b|expli(?:car?|que)\\b.*\\b(?:para|pra|pro|pros|pras|ao)\\b(?! (?:mim|eu|gente|crianca|que)\\b)"
            + "|(?:fal(?:ar?|e)(?! (?:sobre|de|do|da|mais)\\b)|cont(?:ar?|e)(?! (?:sobre|um|a historia)\\b)|pec\\w*|ped(?:ir?|e)|pass(?:ar?|e)|escrev\\w*|pergunt\\w*)\\b.*\\b(?:para|pra|pro|pros|pras|ao|a|com)\\b(?! (?:mim|eu|gente|crianca)\\b)).*");
    /** Recado no meio da frase: "minha mãe pediu para falar pra Ana que...". Pergunta sobre como fazer não conta. */
    private static final Pattern RECADO_NO_MEIO = Pattern.compile("^(?!(?:como|por que|porque|o que|qual|quais|quem|quando|onde|quanto|me) ).*\\b(?:(?:(?:avis|lembr)\\w*|inform(?:ar?|e|asse)) |(?:diz|diga|fal|cont|expli|mand|ped|pec|respond)\\w* (?:para|pra|pro|ao|a) )(?!mim|eu )(?:\\w+ ){1,4}que\\b.*");

    /** "Escreva no WhatsApp você já chegou", "no zap, manda oi": verbo de mandar e app de mensagem na mesma frase. */
    private static final Pattern MENSAGEIRO = Pattern.compile("^(?!(?:como|por que|porque|o que|qual|quais|quem|quando|onde|quanto|da para|e possivel|posso) )(?=.*\\b(?:whats ?app|zap|telegram|messenger|instagram|sms)\\b).*\\b(?:escrev(?:a|e|er)|digit(?:ar?|e)|mand(?:ar?|e)|envi(?:ar?|e)|diga|diz|fala|fale|pergunt(?:ar?|e))\\b.*");

    /** Uma frase que não casou com nenhuma regra, mas parece recado, anotação ou ação. Na voz, ela não vai direto para a IA. */
    static boolean pareceAcao(String t) {
        String n = semCortesia(t);
        return MENSAGEIRO.matcher(n).matches() || Mexer.mandaEscrever(t.trim()) || RECADO.matcher(n).matches() || RECADO_NO_MEIO.matcher(n).matches();
    }

    /** A frase normalizada, sem "quantum", "por favor" e parecidos nas pontas. */
    static boolean desligarChamada(String t) {
        return semCortesia(t).matches("(?:deslig(?:ar?|ue)|desativ(?:ar?|e)|pare de esperar) (?:o modo de |a |as )?chamadas? (?:por|de) voz");
    }

    static boolean todosOsApps(String t) {
        return semCortesia(t).matches("(?:liber(?:ar?|e)|permit(?:a|ir)) (?:o )?(?:acesso (?:a|para) )?todos (?:os )?(?:apps|aplicativos)");
    }

    static String semCortesia(String t) { return normalizar(t).replaceFirst(CORTESIA, "").replaceFirst(" (?:por favor|(?<! d[oae] )quantum|obrigad[oa])$", ""); }

    private static Pedido falta(String t) { return Pedido.de(Tipo.FALTA, t); }

    /** Devolve o texto original (com acentos) que vem depois do verbo, ou null se a frase não começa por ele. */
    private static String depois(String bruto, String verbo) {
        Matcher m = Pattern.compile("(?iu)^" + GENTILEZA + verbo + "\\s+(.+)$", Pattern.DOTALL)
                .matcher(bruto);
        if (!m.find()) return null;
        String r = m.group(1).replaceAll("[.!?\\s]+$", "").trim();
        return r.isEmpty() ? null : r;
    }

    private static Pedido lembrete(String texto) {
        String n = normalizar(texto);
        if (texto.length() > MAX_LEMBRETE) return falta("O lembrete ficou longo demais (até " + MAX_LEMBRETE + " letras).");
        if (NAO_SEI.matcher(n).find() || texto.matches("(?s).*\\d/\\d.*")) {
            return falta("Só sei marcar para hoje, amanhã, depois de amanhã, um dia da semana ou daqui a um tempo, e uma vez só. Para outra data, use: agendar dentista.");
        }
        Matcher m = DAQUI.matcher(n);
        if (m.find()) {
            int[] h = relogio(m.replaceFirst(" "));
            if (m.find()) return duvida();
            m.reset();
            m.find();
            if (m.group(8) != null && h != null) {
                int dias = numero(m.group(2));
                return h.length == 0 || dias >= DIA_DA_SEMANA ? duvida() : new Pedido(Tipo.LEMBRAR, texto, h[0], h[1], dias);
            }
            if (h != null) return duvida();
            long s = 1800;
            if (m.group(1) == null) {
                int v = numero(m.group(2));
                String min = m.group(5) != null ? m.group(5) : m.group(6);
                s = m.group(3) != null ? v * 3600L + (m.group(4) != null ? 1800 : min == null ? 0 : numero(min) * 60L) : v * (m.group(7) != null ? 60L : 86400L);
            }
            return s < 60 || s > 366L * 86400 ? falta("Diga um tempo entre 1 minuto e 1 ano.") : new Pedido(Tipo.LEMBRAR, texto, -1, (int) s, 0);
        }
        int[] h = n.contains("daqui") ? null : relogio(n);
        if (h == null) return falta("Para quando? Por exemplo: me lembre de tomar o remédio às 15h, ou: em 20 minutos.");
        if (h.length == 0) return duvida();
        int dias = -1;
        m = DIA.matcher(n);
        while (m.find()) {
            int d = DIA_DA_SEMANA + 1 + SEMANA.indexOf(m.group(1) != null ? m.group(1) : m.group(2));
            if (dias >= 0 && dias != d) return falta("Marco um dia por vez. Por exemplo: me lembre de sair sexta às 8h.");
            dias = d;
        }
        if (n.contains("depois de amanha")) dias = 2;
        else if (n.matches(".*\\bamanha\\b.*")) dias = 1;
        else if (n.matches(".*\\bhoje\\b.*")) dias = 0;
        return new Pedido(Tipo.LEMBRAR, texto, h[0], h[1], dias);
    }

    private static Pedido duvida() { return falta("Achei mais de uma hora nessa frase. Diga só a hora do lembrete, por exemplo: me lembre da reunião às 15h."); }

    /** A hora dita num texto livre: {hora, minuto}, null se não há, vazio se há mais de uma. "As 3 contas" não é hora. */
    private static int[] relogio(String n) {
        int[] certa = null;
        int[] fraca = null;
        Matcher m = RELOGIO.matcher(n);
        while (m.find()) {
            String g = m.group(2);
            String min = m.group(4) != null ? m.group(4) : m.group(5);
            boolean nome = g.startsWith("mei");
            boolean clara = nome || m.group(3) != null && (!m.group(3).equals(":") || min != null) || m.group(6) != null || m.group(1) != null && "meia".equals(min);
            if (!clara && (m.group(1) == null || !n.substring(m.end()).matches("(?:$| (?:de|para|pra|que|hoje|amanha|depois|e meia|segunda|terca|quarta|quinta|sexta|sabado|domingo)\\b).*"))) continue;
            int h = g.equals("meio dia") ? 12 : g.equals("meia noite") ? 0 : numero(g);
            int mi = min == null ? 0 : min.equals("meia") ? 30 : numero(min);
            String p = m.group(6);
            if (p != null && (p.equals("tarde") || p.equals("noite")) && h >= 1 && h < 12) h += 12;
            else if (p != null && (p.equals("noite") || p.equals("madrugada")) && h == 12) h = 0;
            if (h > 23 || mi > 59) continue;
            int[] x = {h, mi};
            if (clara) {
                if (certa != null && !java.util.Arrays.equals(certa, x)) return new int[0];
                certa = x;
            } else if (fraca != null && !java.util.Arrays.equals(fraca, x)) fraca = new int[0];
            else fraca = x;
        }
        return certa != null ? certa : fraca;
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
