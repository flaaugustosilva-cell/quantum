package br.quantum.assistente;

import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;
import android.net.Uri;
import android.os.Build;
import android.os.SystemClock;
import android.provider.Settings;
import android.text.InputType;
import android.view.accessibility.AccessibilityNodeInfo;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;
import java.util.TreeSet;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * As regras para o QUANTUM tocar e digitar em outros apps: o que o Flavio pediu, em quais apps pode e o que nunca pode.
 * Aqui nada é tocado; quem age, depois da autorização dele, é {@link Mao}.
 */
final class Mexer {
    private Mexer() {}

    enum Verbo { TOCAR, DIGITAR, CONFIRMAR, DESCER, SUBIR, VOLTAR }

    static final class Passo {
        final Verbo verbo;
        /** Nome do botão ou do campo; vazio no DIGITAR quer dizer o campo em uso. */
        final String alvo;
        final String texto;
        /** O passo anterior abriu o campo: vale o que ficou em uso, mesmo com outro nome. */
        final boolean aberto;
        /** Não veio do pedido: é o botão que faz o campo aparecer. */
        final boolean inserido;

        Passo(Verbo verbo, String alvo, String texto) { this(verbo, alvo, texto, false); }

        Passo(Verbo verbo, String alvo, String texto, boolean aberto) { this(verbo, alvo, texto, aberto, false); }

        private Passo(Verbo verbo, String alvo, String texto, boolean aberto, boolean inserido) {
            this.inserido = inserido;
            this.verbo = verbo;
            this.alvo = alvo;
            this.texto = texto;
            this.aberto = aberto;
        }

        @Override public String toString() {
            switch (verbo) {
                case TOCAR: return "Tocar em «" + alvo + "»";
                case DIGITAR: return "Escrever «" + texto + "»" + (alvo.isEmpty() ? "" : " no campo «" + alvo + "»");
                case CONFIRMAR: return "Apertar a tecla de confirmar do teclado";
                case DESCER: return "Rolar para baixo";
                case SUBIR: return "Rolar para cima";
                default: return "Voltar uma tela";
            }
        }
    }

    // ---------------------------------------------------------------- o pedido

    static final int MAX_PASSOS = 6;
    private static final int MAX_TEXTO = 500;
    private static final String TOQUE = "(?:(?:toque|tocar|toca)(?=\\s+(?:em|no|na|nos|nas)\\s)|clique|clicar|clica|aperte|apertar|aperta)";
    private static final String INICIO = "(?:" + TOQUE + "|digite|digitar|digita|escreva|escrever|escreve|confirme|confirmar|confirma|d[eê]\\s+enter|dar\\s+enter|role|rolar|rola|des[cç]a|descer|suba|subir|volte|voltar|volta)(?=\\s|$)";
    /** "No YouTube, pesquise física quântica": abre a pesquisa, escreve e confirma. Só vale no começo do pedido. */
    private static final String PESQUISE = "(?:pesquise|pesquisar|pesquisa|procure|procurar|procura|busque|buscar|busca)(?=\\s)";
    private static final Pattern PESQUISAR = Pattern.compile("(?iu)^" + PESQUISE + "\\s+(?:(?:por|sobre)\\s+)?(.+)$", Pattern.DOTALL);
    /** Como os apps chamam o lugar de pesquisar. */
    private static final List<String> BUSCAS = List.of("pesquisar", "pesquisa", "buscar", "busca", "procurar", "search");
    private static final String APP = "(?:(?:o\\s+|a\\s+)?(?:app|aplicativo)\\s+(?:d[oea]\\s+)?|o\\s+|a\\s+)?";
    private static final Pattern NO_APP = Pattern.compile("(?iu)^" + Interprete.GENTILEZA + "(?:(?:no|na|dentro\\s+d[oa])\\s+(?:(?:app|aplicativo)\\s+(?:d[oea]\\s+)?)?(\\S.{0,40}?)(?:\\s*[,:]\\s*|\\s+)"
            + "|(?:abra|abrir|abre|entre|entrar|entra|v[aá]|vai|ir)\\s+(?:(?:em|no|na|ao|(?:para|pra)\\s+[oa]|pro)\\s+)?" + APP + "(\\S.{0,40}?)(?:\\s*,\\s*(?:e\\s+)?|\\s+e\\s+|\\s+(?=(?:pesquise|procure|busque|digite|escreva)\\s))(?:(?:depois|a[ií]|l[aá])\\s+)?)((?:" + INICIO + "|" + PESQUISE + ").*)$", Pattern.DOTALL);
    private static final Pattern TOQUE_NO_APP = Pattern.compile("(?iu)^" + Interprete.GENTILEZA + "(" + TOQUE + "\\s+.+?)\\s+(?:no|na|dentro\\s+d[oa])\\s+(?:(?:app|aplicativo)\\s+(?:d[oea]\\s+)?)?([^\\s,]+(?:\\s[^\\s,]+){0,2})$");
    private static final String CONHECIDOS = "(?:youtube(?:\\s+music)?|spotify|deezer|netflix|prime\\s+video|disney\\+?|instagram|facebook|messenger|tik\\s?tok|pinterest|twitter|reddit|discord|linkedin|telegram|whats\\s?app(?:\\s+business)?|zap|gmail|google\\s+(?:maps|fotos|keep))";
    /** "Pesquise física quântica no YouTube". Só com apps conhecidos: "hotéis na Bahia" continua sendo pesquisa na internet. */
    private static final Pattern PESQUISE_NO_APP = Pattern.compile("(?iu)^" + Interprete.GENTILEZA + "((?:" + PESQUISE + "|(?:digite|digitar|digita|escreva|escrever|escreve)(?=\\s))\\s*.+?)\\s+(?:no|na)\\s+(?:(?:app|aplicativo)\\s+(?:d[oea]\\s+)?)?"
            + "(" + CONHECIDOS + ")$");
    private static final Pattern ENTRE = Pattern.compile("(?iu)(?:\\s*[,;]\\s*(?:e\\s+)?(?:(?:depois|em\\s+seguida|ent[aã]o)\\s+)?|\\s+e\\s+(?:(?:depois|em\\s+seguida|ent[aã]o)\\s+)?|\\s+(?:depois|em\\s+seguida)\\s+)(?=" + INICIO + ")");
    private static final Pattern ASPAS = Pattern.compile("[\"“”]([^\"“”]+)[\"“”]");
    private static final Pattern TOCAR = Pattern.compile("(?iu)^" + TOQUE + "\\s+(?:(?:em|no|na|nos|nas|o|a)\\s+)?(?:(?:o|a)\\s+)?(?:(?:bot[aã]o|aba|op[cç][aã]o|item)\\s+(?:d[eoa]\\s+)?)?(.+)$");
    private static final Pattern DIGITAR = Pattern.compile("(?iu)^(?:digite|digitar|digita|escreva|escrever|escreve)\\s+(.+?)(?:\\s+(?:no|na)\\s+(?:campo|caixa)\\s+(?:d[eoa]\\s+)?(.+)|\\s+(?:em|no|na)\\s+(?:o\\s+|a\\s+)?(pesquisar|pesquisa|buscar|busca|procurar|search|mensagem)[.!\\s]*)?$", Pattern.DOTALL);
    /** Marca, dentro da frase, o lugar de um trecho entre aspas. */
    private static final char MARCA = '\uE000';

    private static final Pattern ESCREVA = Pattern.compile("(?iu)(?:^|\\s)(?:digite|digita|escreva|escreve)\\s");

    /** {app, passos} ou null se a frase não é um pedido para mexer num app. A interrogação só faz parte do pedido quando é do texto a escrever. */
    static String[] entender(String bruto) {
        String[] r = forma(bruto);
        return r == null || bruto.endsWith("?") && !(ESCREVA.matcher(r[1]).find() && conhecido(r[0])) ? null : r;
    }

    /** O app, se a frase tem a forma de um pedido para mexer nele mas termina em pergunta: não dá para saber qual dos dois é. */
    static String duvida(String bruto) {
        String[] r = bruto.endsWith("?") ? forma(bruto) : null;
        // "Na Bahia, volta a chover amanhã?" tem a mesma forma: só com app conhecido há dúvida.
        return r == null || !conhecido(r[0]) ? null : r[0];
    }

    private static boolean conhecido(String app) { return app.trim().matches("(?iu)" + CONHECIDOS); }

    /** Manda escrever num app, conhecido ou não. Na voz, uma frase assim não vai direto para a IA nem para o treino. */
    static boolean mandaEscrever(String bruto) {
        String[] r = forma(bruto);
        return r != null && ESCREVA.matcher(r[1]).find();
    }

    private static String[] forma(String bruto) {
        Matcher m = NO_APP.matcher(bruto);
        if (m.find()) return new String[] {m.group(1) != null ? m.group(1) : m.group(2), m.group(3)};
        String semFim = bruto.replaceAll("[.!?\\s]+$", "");
        m = PESQUISE_NO_APP.matcher(semFim);
        // "Digite você já chegou no WhatsApp?": a interrogação volta para o recado.
        if (m.find()) return new String[] {m.group(2), m.group(1) + (bruto.endsWith("?") ? "?" : "")};
        m = TOQUE_NO_APP.matcher(semFim);
        return m.find() ? new String[] {m.group(2), m.group(1)} : null;
    }

    /** Null se algum passo não ficou claro: na dúvida, nenhum é feito. */
    static List<Passo> passos(String frase) {
        List<String> literais = new ArrayList<>();
        Matcher a = ASPAS.matcher(frase.replace(MARCA, ' '));
        StringBuffer s = new StringBuffer();
        while (a.find()) {
            literais.add(a.group(1));
            a.appendReplacement(s, MARCA + "" + (char) (MARCA + literais.size()));
        }
        a.appendTail(s);
        List<Passo> r = new ArrayList<>();
        for (String parte : ENTRE.split(s.toString().trim())) {
            Matcher b = PESQUISAR.matcher(parte.trim());
            if (r.isEmpty() && b.find()) {
                String texto = semPonto(repor(b.group(1), literais));
                if (texto.isEmpty() || texto.length() > MAX_TEXTO || texto.indexOf('\n') >= 0) return null;
                r.add(new Passo(Verbo.DIGITAR, "Pesquisar", texto));
                r.add(new Passo(Verbo.CONFIRMAR, "", ""));
                continue;
            }
            Passo p = passo(parte.trim(), literais);
            if (p == null || r.size() == MAX_PASSOS) return null;
            r.add(p);
        }
        return r.isEmpty() ? null : r;
    }

    private static Passo passo(String t, List<String> literais) {
        String n = Interprete.normalizar(t);
        if (n.matches("(?:confirme|confirmar?|(?:de|dar) enter|(?:aperte|apertar?) (?:o |a )?(?:tecla )?(?:enter|confirmar))")) return new Passo(Verbo.CONFIRMAR, "", "");
        if (n.matches("(?:role|rolar?)(?: (?:a )?(?:tela|pagina))?(?: (?:para|pra) baixo)?|(?:desca|descer?)(?: (?:a )?(?:tela|pagina))?")) return new Passo(Verbo.DESCER, "", "");
        if (n.matches("(?:role|rolar?)(?: (?:a )?(?:tela|pagina))? (?:para|pra) cima|(?:suba|subir?)(?: (?:a )?(?:tela|pagina))?")) return new Passo(Verbo.SUBIR, "", "");
        if (n.matches("(?:volte|voltar?)(?: (?:uma )?(?:tela|pagina)| (?:para|pra) tras)?")) return new Passo(Verbo.VOLTAR, "", "");
        Matcher m = DIGITAR.matcher(t);
        if (m.find()) {
            String texto = repor(m.group(1), literais);
            return texto.isEmpty() || texto.length() > MAX_TEXTO || texto.indexOf('\n') >= 0 ? null : new Passo(Verbo.DIGITAR, m.group(2) != null ? semPonto(repor(m.group(2), literais)) : m.group(3) != null ? m.group(3) : "", texto);
        }
        m = TOCAR.matcher(t);
        if (!m.find()) return null;
        String alvo = semPonto(repor(m.group(1), literais));
        return Interprete.normalizar(alvo).isEmpty() || alvo.length() > 80 ? null : new Passo(Verbo.TOCAR, alvo, "");
    }

    private static String semPonto(String t) { return t.replaceAll("[.!\\s]+$", ""); }

    private static String repor(String t, List<String> literais) {
        StringBuilder s = new StringBuilder();
        for (int i = 0; i < t.length(); i++) {
            if (t.charAt(i) == MARCA && i + 1 < t.length()) s.append(literais.get(t.charAt(++i) - MARCA - 1));
            else s.append(t.charAt(i));
        }
        return s.toString().trim();
    }

    // ---------------------------------------------------------------- o que nunca pode

    /** As mesmas palavras do "agir" do PC, mais as de loja no celular. Basta uma, inteira, para recusar. */
    private static final List<String> PALAVRAS = List.of(
            "senha", "senhas", "password", "passwd", "passcode", "pin", "token", "codigo de verificacao", "codigo de seguranca", "2fa", "autenticacao",
            "banco", "bank", "bancario", "internet banking", "itau", "bradesco", "santander", "nubank", "caixa economica",
            "banco do brasil", "sicoob", "sicredi", "btg", "pix", "boleto", "transferencia", "transferir", "ted", "doc bancario",
            "cartao", "card", "credito", "debito", "cvv", "paypal", "mercado pago", "picpay", "pagamento", "pagamentos", "pagar", "pague", "pay", "payment",
            "checkout", "carrinho", "sacola", "cart", "comprar", "compre", "compra", "compras", "buy", "purchase", "pedido de compra", "finalizar pedido", "fazer pedido",
            "assinatura", "assinar", "assine", "subscribe", "carteira", "wallet", "cripto", "bitcoin", "emprestimo", "investir");
    /** Sinais de que a tela aberta é de pagamento ou de senha, em qualquer app. */
    private static final Pattern TELA_PROIBIDA = Pattern.compile("\\b(?:cvv|cvc|numero do cartao|dados do cartao|card number|chave pix|pix copia e cola|codigo pix|(?:pagar|pague) com|(?:forma|formas|metodo|metodos|meio|meios) de pagamento|total a pagar|comprar agora|place order|adicionar (?:um )?cartao"
            + "|(?:confirmar|finalizar|concluir|revisar|fazer) (?:o |a |sua |seu )?(?:pagamento|compra|transferencia|pedido|assinatura)"
            + "|(?:digite|informe|insira|confirme|crie|esqueci|esqueceu|redefinir|alterar|trocar) (?:a |sua |a sua |uma |minha |a minha )?(?:nova )?senha|(?:enter|forgot|create|new) (?:your |a )?(?:password|passcode|pin)|(?:digite|informe|insira) (?:o |seu |o seu )?(?:pin|codigo)|codigo (?:de (?:verificacao|seguranca|confirmacao|acesso)|que enviamos|enviado)|verification code)\\b");
    /** Nome curto de campo ou botão. Numa mensagem comprida, a mesma palavra não diz que a tela é de senha. */
    private static final Pattern RUBRICA_PROIBIDA = Pattern.compile("^(?:(?:nova|sua|confirmar|repetir) )?(?:senha|password|pin)(?: \\w+)?$|\\b(?:cartao de (?:credito|debito)|(?:credit|debit) card)\\b");
    private static final Pattern CAIXA = Pattern.compile("^(?:total|subtotal|frete|pagar|pague|comprar|compre|finalizar|assinar|assine|valor)\\b");
    private static final Pattern PACOTE_PROIBIDO = Pattern.compile("(?i)^android$|settings|securitycenter|safecenter|systemmanager|devicesecurity|packageinstaller|permissioncontroller|systemui|launcher|keychain|certinstaller|\\.gms$|vending|store|market|shop|loja|samsungapps|\\.dialer|\\.telecom|\\.incallui|\\.phone$"
            + "|mercadoli|amazon|aliexpress|shein|temu|magalu|magazineluiza|casasbahia|americanas|olx|enjoei|ifood|rappi|ubercab|\\.eats|\\.taxis$|taxis99|booking|airbnb|decolar|binance|coin|invest|corretora|rico\\.|clear\\.|serasa|govbr|\\.gov\\.|cartao|credit|\\.pay|pay(?:\\.|$)|money|transferwise|revolut|infinitepay|protonpass|nordpass|enpass|samsungpass|roboform|aegis|twofas|otp|passwordmanager|\\.vault");

    /** Título de tela de pagamento: sozinho, já basta. */
    private static final Pattern TITULO_DE_PAGAMENTO = Pattern.compile("(?:(?:o |seu |novo |fazer |tela de )?pagamentos?|payments?|check ?out|pagar(?: agora| conta| contas| boleto)?|pay now|area pix|(?:meu |seu )?carrinho(?: de compras)?|(?:finalizar|concluir|revisar) (?:compra|pedido))");
    /** Num rótulo curto, cada uma destas é um sinal: com preço ou botão de seguir, uma basta; sem isso, valem duas diferentes, se uma for o rótulo inteiro. */
    private static final Pattern SINAL_DE_PAGAMENTO = Pattern.compile("\\b(pagamento|payment|pix|boleto|fatura|credito|debito|cartao|cartoes|transferencia|transferir|parcela|saldo|comprar)s?\\b");
    private static final Pattern ROTULO_DE_PAGAMENTO = Pattern.compile("pix|boletos?|faturas?|cartao|cartoes|(?:cartao |cartoes )?(?:de )?(?:credito|debito)|transferencias?|transferir|parcelas?|saldo|comprar");
    private static final Pattern SEGUIR = Pattern.compile("(?:confirmar?|confirme|continuar|concluir|finalizar|autorizar|avancar|proximo|prosseguir|ok|sim|next|confirm|continue|submit)");

    /** Por que este app fica sempre fora, ou null. */
    static String motivoDoApp(Context c, String pacote, String nome) {
        PackageManager pm = c.getPackageManager();
        if (pacote.equals(c.getPackageName())) return "é o próprio QUANTUM";
        if (Privacidade.appReservado(pacote) || PACOTE_PROIBIDO.matcher(pacote).find() || palavraProibida(nome) != null
                || (" " + Interprete.normalizar(nome) + " ").matches(".* (?:loja|lojas|store|shop|shopping|configuracoes|ajustes|settings|pay|delivery|wise|revolut|pass|2fas|aegis|authenticator|autenticador|seguranca|navegador|browser) .*")) {
            return "banco, pagamento, loja, senha e configurações ficam sempre fora";
        }
        // Num navegador pode haver um banco aberto, e daqui não dá para saber.
        for (ResolveInfo r : pm.queryIntentActivities(new Intent(Intent.ACTION_VIEW, Uri.parse("https://example.com/")).addCategory(Intent.CATEGORY_BROWSABLE), PackageManager.MATCH_ALL)) {
            if (r.activityInfo.packageName.equals(pacote)) return "navegadores ficam fora, porque neles pode haver um banco ou uma loja aberta";
        }
        for (Intent i : new Intent[] {new Intent(Settings.ACTION_SETTINGS), new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_HOME)}) {
            for (ResolveInfo r : pm.queryIntentActivities(i, 0)) if (r.activityInfo.packageName.equals(pacote)) return "as telas do próprio Android ficam sempre fora";
        }
        return null;
    }

    /** A palavra proibida que aparece nos textos, ou null. */
    static String palavraProibida(String... textos) {
        StringBuilder b = new StringBuilder(" ");
        for (String t : textos) b.append(Interprete.normalizar(t)).append(' ');
        String junto = b.toString();
        for (String p : PALAVRAS) if (junto.contains(" " + p + " ")) return p;
        // Contornos simples: "s3nha", "senha123", "s e n h a". Só no começo da palavra: "resenha" e "desenhar" não são senha.
        String troca = junto.replaceAll("(?<= [a-z0-9]) (?=[a-z0-9] )", "").replace('3', 'e').replace('4', 'a').replace('0', 'o').replace('1', 'i');
        for (String p : List.of("senha", "password", "cartao", "pagamento", "checkout", "boleto")) if (troca.contains(" " + p)) return p;
        return null;
    }

    /** O motivo para recusar o pedido antes mesmo de abrir o app, ou null. */
    static String motivoDosPassos(List<Passo> passos) {
        for (Passo p : passos) {
            String palavra = palavraProibida(p.alvo, p.texto);
            if (palavra != null) return "o pedido fala de «" + palavra + "». Senha, banco, pagamento e compra ficam com você";
            String dado = p.texto.isEmpty() ? null : Privacidade.motivoParaNaoGuardar(p.texto);
            if (dado != null) return "o texto " + dado;
            if (p.verbo == Verbo.CONFIRMAR && Build.VERSION.SDK_INT < 30) return "neste Android não consigo apertar a tecla de confirmar";
        }
        return null;
    }

    // ---------------------------------------------------------------- apps liberados

    private static SharedPreferences memoria(Context c) { return c.getSharedPreferences("mexer", Context.MODE_PRIVATE); }

    /** Pacotes que o Flavio liberou. Começa vazia. */
    static Set<String> liberados(Context c) { return new TreeSet<>(memoria(c).getStringSet("apps", Set.of())); }

    static boolean liberado(Context c, String pacote) { return liberados(c).contains(pacote); }

    static boolean liberar(Context c, String pacote, boolean sim) {
        Set<String> l = new HashSet<>(liberados(c));
        if (sim) l.add(pacote);
        else l.remove(pacote);
        return memoria(c).edit().putStringSet("apps", l).commit();
    }

    // ---------------------------------------------------------------- uma autorização para todos os passos

    /** Ele pode voltar a tocar em Fazer em cada passo. */
    static boolean cadaPasso(Context c) { return memoria(c).getBoolean("cada", false); }

    static boolean pedirCadaPasso(Context c, boolean sim) { return memoria(c).edit().putBoolean("cada", sim).commit(); }

    /** Abas e lugares que só mostram outra parte do app. */
    private static final Set<String> SO_MOSTRAM = Set.of("inicio", "home", "biblioteca", "library", "explorar", "explore", "videos", "shorts", "playlists", "albuns", "albums", "artistas", "artists", "musicas", "fotos", "conversas", "canais", "filmes", "series", "historico", "downloads");
    /** Num item de lista, palavras de quem manda, publica, apaga, chama, aceita ou muda algo: o toque é sempre dele. */
    private static final Pattern SEM_VOLTA = Pattern.compile("\\b(?:re|des|dis|un|video|tele)?(?:envi|mand|send|public|publiq|post|tweet|compartilh|share|encaminh|forward|apag|exclu|delet|remov|limp|clear|esvazi|descart|discard|lig(?:ar|ue|ac)|chama|cham(?:ar|e)|call|fon|aceit|accept|recus|rejeit|reject|confirm|conclu|finaliz|salv|save|permit|allow|autoriz|sair|saia|logout|sign|entrar|bloque|block|denunci|report|instal|cancel|segui|follow|inscrev|subscrib|curt|like|favorit|coment|comment|respond|reply|reag|react"
            + "|particip|interess|join|doar|doe|donat|assin|alug|rent|reserv|agend|marcar|convid|invit|adicion|add|cri(?:ar|e)|creat|arquiv|archiv|silenci|mute|restaur|reset|defin|format|transmit|ao vivo|live|grava|record|vot|faz|undo|troc|mud(?:ar|e)|edit|atualiz|updat|ativ|conect|connect|encerr|ok|sim|yes|pronto|done|continu|avanc|proximo|next|prosseg|concord|agree|submit|go)\\w*");
    /** Telas em que tocar num nome já é escolher para quem algo vai. */
    private static final Pattern ESCOLHE_DESTINO = Pattern.compile("\\b(?:envi|send|encaminh|forward|compartilh|share|convid|invit|adicion|add|cham(?:ar|e)|call|ligar|ligac|transmit|participantes)\\w*");
    /** O que a comparação de nomes não enxerga, como um emoji, pode ser a diferença entre dois lugares. */
    private static final Pattern NOME_COMUM = Pattern.compile("[\\p{IsLatin}\\p{M}\\p{N}\\s.,:;!?'\"()&/+\\-–—·|#@%ºª]*");

    /**
     * O passo pode seguir com a autorização dada no começo, porque o que está na tela é exatamente o que ele leu no cartão.
     * Falso quando o toque pode ter efeito sem volta ou quando a tela mostra algo que o cartão não dizia: aí o Fazer aparece.
     */
    static boolean cobertoPeloSim(Passo p, Achado a) {
        String nome = Interprete.normalizar(a.nome);
        switch (p.verbo) {
            case DESCER: case SUBIR: return true;
            case TOCAR:
                if (!nome.equals(Interprete.normalizar(p.alvo)) || !NOME_COMUM.matcher(a.nome).matches() || a.no.isCheckable()) return false;
                if (BUSCAS.contains(nome)) return a.inclui.isEmpty();
                if (p.inserido) return false;
                if (SO_MOSTRAM.contains(nome) && a.inclui.isEmpty()) return true;
                return itemDeLista(a.no) && !SEM_VOLTA.matcher(nome + " " + Interprete.normalizar(a.conteudo)).find() && !ESCOLHE_DESTINO.matcher(Interprete.normalizar(a.topo)).find();
            // Só em campo vazio de pesquisa: num campo de mensagem, a conversa aberta pode não ser a que ele quis.
            case DIGITAR: return dePesquisa(nome) && (a.no.getText() == null || a.no.getText().length() == 0 || a.no.isShowingHintText());
            case CONFIRMAR: return dePesquisa(nome);
            // Voltar pode jogar fora um rascunho.
            default: return false;
        }
    }

    /** Uma linha de uma lista que rola, como uma conversa, uma música ou um vídeo. Botão dentro da linha não conta. */
    private static boolean itemDeLista(AccessibilityNodeInfo n) {
        if (n.getClassName() != null && n.getClassName().toString().endsWith("Button")) return false;
        AccessibilityNodeInfo p = n.getParent();
        for (int i = 0; p != null && i < 8; i++, p = p.getParent()) if (p.isScrollable()) return true;
        return false;
    }

    private static boolean dePesquisa(String nome) {
        if (nome.matches(".*\\b(?:mensagem|message|comentario|comment|escreva|resposta|legenda)\\b.*")) return false;
        for (String b : BUSCAS) if ((" " + nome + " ").contains(" " + b + " ")) return true;
        return false;
    }

    // ---------------------------------------------------------------- achar o botão na tela

    private static final int MAX_NOS = 4000;
    private static final long PRAZO_MS = 2_500;

    /** Uma varredura da janela. Se não deu para ver tudo, "completa" é false e nada pode ser tocado. */
    static final class Leitura {
        final AccessibilityNodeInfo raiz;
        final List<AccessibilityNodeInfo> visiveis = new ArrayList<>();
        boolean completa = true;
        /** Também conta o campo que está fora da área visível. */
        private boolean senha;
        private boolean pagina;

        Leitura(AccessibilityNodeInfo raiz) {
            this.raiz = raiz;
            long prazo = SystemClock.elapsedRealtime() + PRAZO_MS;
            java.util.ArrayDeque<AccessibilityNodeInfo> fila = new java.util.ArrayDeque<>();
            java.util.ArrayDeque<Boolean> visto = new java.util.ArrayDeque<>();
            fila.push(raiz);
            visto.push(true);
            for (int n = 0; !fila.isEmpty(); n++) {
                if (n >= MAX_NOS || SystemClock.elapsedRealtime() > prazo) {
                    completa = false;
                    return;
                }
                AccessibilityNodeInfo no = fila.pop();
                boolean v = visto.pop() && no.isVisibleToUser();
                if (v) visiveis.add(no);
                senha |= deSenha(no);
                pagina |= v && "android.webkit.WebView".contentEquals(no.getClassName() == null ? "" : no.getClassName());
                for (int i = no.getChildCount() - 1; i >= 0; i--) {
                    AccessibilityNodeInfo f = no.getChild(i);
                    if (f == null) completa = false;
                    else {
                        fila.push(f);
                        visto.push(v);
                    }
                }
            }
        }
    }

    /** Com o "olho" ligado, o campo de senha deixa de mostrar bolinhas, mas o tipo dele e o nome continuam dizendo o que é. */
    private static boolean deSenha(AccessibilityNodeInfo n) {
        if (n.isPassword()) return true;
        if (!n.isEditable()) return false;
        int classe = n.getInputType() & InputType.TYPE_MASK_CLASS, tipo = n.getInputType() & InputType.TYPE_MASK_VARIATION;
        if (classe == InputType.TYPE_CLASS_TEXT && (tipo == InputType.TYPE_TEXT_VARIATION_PASSWORD || tipo == InputType.TYPE_TEXT_VARIATION_WEB_PASSWORD || tipo == InputType.TYPE_TEXT_VARIATION_VISIBLE_PASSWORD)
                || classe == InputType.TYPE_CLASS_NUMBER && tipo == InputType.TYPE_NUMBER_VARIATION_PASSWORD) return true;
        return palavraProibida(nomeDoCampo(n)) != null;
    }

    private static String nomeDoCampo(AccessibilityNodeInfo n) {
        AccessibilityNodeInfo l = n.getLabeledBy();
        String id = n.getViewIdResourceName() == null ? "" : n.getViewIdResourceName().replaceFirst("^.*/", "").replaceAll("([a-z])([A-Z])", "$1 $2").replace('_', ' ');
        return texto(n.getHintText()) + " " + texto(n.getContentDescription()) + " " + id + (l == null ? "" : " " + tudo(l));
    }

    /** O que o passo vai usar na tela, ou o motivo de não dar. */
    static final class Achado {
        AccessibilityNodeInfo no;
        String nome = "";
        /** O resto do que está escrito dentro do que vai receber o toque. */
        String inclui = "";
        /** O mesmo, sem cortar, e o que está escrito no alto da tela. */
        String conteudo = "", topo = "";
        /** Tudo o que identifica o alvo e a tela: se mudar entre o cartão e o "Fazer", nada é feito. */
        String marca = "";
        /** A mesma identificação sem o lugar na tela: abrir o teclado empurra o campo, mas não troca a conversa. */
        String quem = "";
        /** O que está escrito no alto da tela, para o cartão dizer onde o texto vai entrar. */
        String onde = "";
        String erro;
        /** Esperar a tela carregar não resolve este erro. */
        boolean certo;
    }

    /** O motivo para não agir nesta tela, ou null. Vale para qualquer app, mesmo liberado. */
    static String motivoDaTela(Leitura l) { return motivoDaTela(List.of(l)); }

    /** Todas as janelas do app juntas: o botão pode estar num diálogo e o sinal de pagamento, na tela de trás. */
    static String motivoDaTela(List<Leitura> janelas) {
        List<AccessibilityNodeInfo> visiveis = new ArrayList<>();
        for (Leitura l : janelas) {
            if (l.senha) return "há um campo de senha, código ou pagamento nesta tela";
            if (l.pagina) return "há uma página da internet aberta dentro do app, e nela pode haver um banco ou uma loja";
            visiveis.addAll(l.visiveis);
        }
        boolean preco = false, caixa = false, seguir = false, enviar = false, rotulo = false;
        Set<String> sinais = new TreeSet<>();
        for (AccessibilityNodeInfo n : visiveis) {
            String bruto = tudo(n), t = Interprete.normalizar(bruto);
            if (TELA_PROIBIDA.matcher(t).find() || t.length() <= 45 && RUBRICA_PROIBIDA.matcher(t).find()) return "esta tela parece ser de pagamento, compra, senha ou código";
            preco |= bruto.contains("R$");
            caixa |= CAIXA.matcher(t).find();
            // O título, a opção e o botão costumam vir em pedaços separados: a conta é da tela inteira.
            for (String x : new String[] {Interprete.normalizar(texto(n.getText())), Interprete.normalizar(texto(n.getContentDescription()))}) {
                if (TITULO_DE_PAGAMENTO.matcher(x).matches()) return "esta tela parece ser de pagamento ou compra";
                seguir |= SEGUIR.matcher(x).matches();
                // Numa conversa sempre há "Enviar", e alguém pode ter escrito "manda o pix".
                enviar |= x.equals("enviar");
                rotulo |= ROTULO_DE_PAGAMENTO.matcher(x).matches();
                Matcher m = SINAL_DE_PAGAMENTO.matcher(x);
                if (x.length() <= 30) while (m.find()) sinais.add(m.group(1));
            }
        }
        return preco && caixa || rotulo && (sinais.size() > 1 || enviar) || !sinais.isEmpty() && (preco || seguir) ? "esta tela parece ser de pagamento ou compra" : null;
    }

    private static String texto(CharSequence t) { return t == null ? "" : t.toString().trim(); }

    static String rotulo(AccessibilityNodeInfo n) {
        String t = n.isEditable() ? "" : texto(n.getText());
        if (t.isEmpty()) t = texto(n.getContentDescription());
        return t.isEmpty() ? texto(n.getHintText()) : t;
    }

    /** Texto e descrição: um botão pode mostrar "OK" e se descrever como "Pagar agora". */
    private static String tudo(AccessibilityNodeInfo n) {
        String t = texto(n.getText()), d = texto(n.getContentDescription()), h = texto(n.getHintText());
        return (t + (d.isEmpty() || d.equals(t) ? "" : " " + d) + (h.isEmpty() || h.equals(t) ? "" : " " + h)).trim();
    }

    private static String curto(String t, int n) { return t.length() > n ? t.substring(0, n) + "…" : t; }

    /** Quem recebe o toque pode ser a caixa em volta do texto. Para na primeira, mesmo desativada: a de fora faria outra coisa. */
    private static AccessibilityNodeInfo clicavel(AccessibilityNodeInfo n) {
        for (int i = 0; n != null && i < 6; i++, n = n.getParent()) if (n.isClickable()) return n;
        return null;
    }

    /** O que está escrito dentro, ou null se não deu para ver tudo. */
    private static String dentro(AccessibilityNodeInfo n) {
        Leitura l = new Leitura(n);
        if (!l.completa) return null;
        StringBuilder s = new StringBuilder();
        for (AccessibilityNodeInfo f : l.visiveis) if (!tudo(f).isEmpty()) s.append(s.length() == 0 ? "" : " · ").append(tudo(f));
        return s.toString();
    }

    private static final String HORARIO = "\\d{1,2}:\\d{2}(?::\\d{2})?";
    private static final String DURACAO = "\\d+ ?(?:%|s|seg|min|h|segundos?|minutos?|horas?)(?:,? (?:e )?\\d+ ?(?:s|seg|min|segundos?|minutos?))*";
    private static final String TEMPO = "\\d+ ?(?:s|seg|min|h|segundos?|minutos?|horas?|dias?|semanas?|meses|m[eê]s|anos?)";
    private static final Pattern ANDA_SOZINHO = Pattern.compile("(?iu)-?" + HORARIO + "(?:\\s*(?:/|-|de)\\s*" + HORARIO + ")?|" + DURACAO + "(?:\\s+de\\s+" + DURACAO + ")?|(?:gravando|ao vivo|dura[cç][aã]o|visto por [uú]ltimo(?: [aàh]s| hoje [aàh]s)?):?\\s*" + HORARIO
            // "100 dias" sozinho pode ser o nome de um grupo.
            + "|h[aá] " + TEMPO + "|" + TEMPO + " atr[aá]s"
            + "|[\\d.,]+\\s?(?:mil|mi|k|m)?\\s?(?:de )?(?:visualiza[cç](?:[aã]o|[oõ]es)|curtidas?|coment[aá]rios?|seguidores|inscritos|(?:novas )?(?:mensage(?:m|ns)|notifica[cç](?:[aã]o|[oõ]es))(?: (?:novas?|n[aã]o lidas?))?|n[aã]o lidas?|online|pessoas online|views|likes)");

    /** Relógios e contadores andam sozinhos e não contam como mudança. Só vale para o texto que é inteiro um deles: o número de "Turma 1" diz qual é a conversa. */
    private static String semContador(String t) { return ANDA_SOZINHO.matcher(t.trim()).matches() ? "#" : t; }

    /** O texto em volta do alvo, menos o dele mesmo e o das listas que rolam: mensagem que chega não troca a conversa. Null se não deu para ver tudo. */
    private static String emVoltaDoCampo(AccessibilityNodeInfo volta, AccessibilityNodeInfo campo) {
        StringBuilder s = new StringBuilder();
        java.util.ArrayDeque<AccessibilityNodeInfo> fila = new java.util.ArrayDeque<>(List.of(volta));
        for (int n = 0; !fila.isEmpty(); n++) {
            if (n >= MAX_NOS) return null;
            AccessibilityNodeInfo no = fila.pop();
            if (!no.isVisibleToUser() || no.isScrollable() || no.equals(campo)) continue;
            if (!no.isEditable() && !tudo(no).isEmpty()) s.append(semContador(tudo(no))).append(" · ");
            for (int i = no.getChildCount() - 1; i >= 0; i--) {
                AccessibilityNodeInfo f = no.getChild(i);
                if (f == null) return null;
                fila.push(f);
            }
        }
        return s.toString();
    }

    /** O que está no alto da tela: em geral, o nome da conversa ou da página. */
    private static String topo(Leitura l) {
        android.graphics.Rect tela = new android.graphics.Rect(), b = new android.graphics.Rect();
        l.raiz.getBoundsInScreen(tela);
        StringBuilder s = new StringBuilder();
        for (AccessibilityNodeInfo n : l.visiveis) {
            n.getBoundsInScreen(b);
            // Inteiro, sem cortar: o fim do nome pode ser a única diferença entre duas conversas.
            if (b.centerY() <= tela.top + tela.height() / 5 && !n.isEditable()) s.append(semContador(tudo(n))).append('|');
        }
        return s.toString();
    }

    /** Os primeiros textos do alto da tela, para ele reconhecer a conversa no cartão. */
    private static String onde(String topo) {
        StringBuilder s = new StringBuilder();
        for (String t : topo.split("\\|")) if (!t.isEmpty() && !t.equals("#") && s.length() < 60) s.append(s.length() == 0 ? "" : " · ").append(curto(t, 60));
        return s.toString();
    }

    static Achado achar(Leitura l, Passo p) {
        Achado r = new Achado();
        if (p.verbo == Verbo.TOCAR) tocavel(l.visiveis, p.alvo, r);
        else if (p.verbo == Verbo.DESCER || p.verbo == Verbo.SUBIR) rolavel(l.visiveis, p.verbo == Verbo.DESCER, r);
        else if (p.verbo != Verbo.VOLTAR) campo(l.visiveis, p, r);
        if (r.erro != null) return r;
        String topo = topo(l), marca = l.raiz.getWindowId() + "|" + topo;
        boolean escreve = p.verbo == Verbo.DIGITAR || p.verbo == Verbo.CONFIRMAR;
        if (r.no != null) {
            android.graphics.Rect b = new android.graphics.Rect();
            r.no.getBoundsInScreen(b);
            String conteudo = p.verbo == Verbo.TOCAR ? dentro(r.no) : "";
            // A linha ou o cartão em volta: "Curtir" de um item não é o "Curtir" do outro.
            AccessibilityNodeInfo volta = r.no;
            for (int i = 0; i < 3 && volta.getParent() != null && !volta.getParent().equals(l.raiz) && !(escreve && volta.getParent().isScrollable()); i++) volta = volta.getParent();
            String emVolta = p.verbo == Verbo.TOCAR ? dentro(volta) : escreve ? emVoltaDoCampo(volta, r.no) : "";
            if (conteudo == null || emVolta == null) {
                r.no = null;
                r.erro = "a tela não parou de mudar";
                return r;
            }
            StringBuilder perto = new StringBuilder();
            for (String t : emVolta.split(" · ")) perto.append(semContador(t)).append('·');
            r.quem = marca + "|" + r.no.getClassName() + "|" + r.no.getViewIdResourceName() + "|" + r.nome + "|" + conteudo + "|" + perto + (escreve ? "|" + texto(r.no.getText()) : "");
            marca = r.quem + "|" + b.toShortString();
            r.conteudo = conteudo;
            r.topo = topo;
            if (escreve) r.onde = onde(topo);
            if (!Interprete.normalizar(conteudo).equals(Interprete.normalizar(r.nome))) r.inclui = curto(conteudo, 200);
            String palavra = p.verbo == Verbo.TOCAR ? palavraProibida(r.nome, conteudo) : escreve ? palavraProibida(r.nome, p.texto, nomeDoCampo(r.no)) : null;
            if (palavra != null) {
                r.no = null;
                r.certo = true;
                r.erro = "esse lugar fala de «" + palavra + "». Senha, banco, pagamento e compra ficam com você";
            }
        } else for (AccessibilityNodeInfo n : l.visiveis) marca = curto(marca + semContador(tudo(n)) + "|", 20_000);
        r.marca = marca;
        return r;
    }

    private static void tocavel(List<AccessibilityNodeInfo> nos, String alvo, Achado r) {
        String quero = Interprete.normalizar(alvo);
        Set<AccessibilityNodeInfo> iguais = new LinkedHashSet<>(), parecidos = new LinkedHashSet<>();
        Set<String> botoes = new LinkedHashSet<>();
        String nomeIgual = "", nomeParecido = "";
        for (AccessibilityNodeInfo n : nos) {
            String t = rotulo(n), tem = Interprete.normalizar(t);
            if (tem.isEmpty()) continue;
            AccessibilityNodeInfo c = clicavel(n);
            if (c == null) continue;
            if (tem.equals(quero)) {
                if (iguais.add(c)) nomeIgual = t;
            } else if (quero.length() >= 3 && (" " + tem + " ").contains(" " + quero + " ")) {
                if (parecidos.add(c)) nomeParecido = t;
            }
            if (t.length() <= 40 && botoes.size() < 12) botoes.add(t);
        }
        Set<AccessibilityNodeInfo> certos = iguais.isEmpty() ? parecidos : iguais;
        if (certos.size() == 1) {
            r.no = certos.iterator().next();
            r.nome = curto(iguais.isEmpty() ? nomeParecido : nomeIgual, 80);
            if (!r.no.isEnabled()) {
                r.no = null;
                r.erro = "«" + r.nome + "» está desativado agora";
            }
        } else if (certos.size() > 1) {
            r.certo = true;
            r.erro = "achei " + certos.size() + " lugares com o nome «" + alvo + "» e não escolho por você. Diga o nome inteiro";
        } else r.erro = "não achei «" + alvo + "» nesta tela" + (botoes.isEmpty() ? "" : ". O que dá para tocar aqui: " + String.join(", ", botoes));
    }

    /** O campo ainda não está na tela, mas há um botão com o nome dele, como a lupa do YouTube: o toque nele vira um passo à parte. */
    static Passo abrir(Leitura l, Passo p) {
        if (p.verbo != Verbo.DIGITAR || p.aberto) return null;
        boolean busca = p.alvo.isEmpty() || BUSCAS.contains(Interprete.normalizar(p.alvo));
        for (String nome : busca ? BUSCAS : List.of(p.alvo)) {
            Passo t = new Passo(Verbo.TOCAR, nome, "");
            Achado a = achar(l, t);
            if (a.erro == null) return new Passo(Verbo.TOCAR, a.nome, "", false, true);
        }
        return null;
    }

    private static boolean temNome(AccessibilityNodeInfo n, String quero) {
        String nome = " " + Interprete.normalizar(rotulo(n)) + " ";
        if (nome.contains(" " + quero + " ")) return true;
        if (BUSCAS.contains(quero)) for (String b : BUSCAS) if (nome.contains(" " + b + " ")) return true;
        return false;
    }

    private static void rolavel(List<AccessibilityNodeInfo> nos, boolean baixo, Achado r) {
        long maior = 0;
        android.graphics.Rect b = new android.graphics.Rect();
        for (AccessibilityNodeInfo n : nos) {
            if (!n.isScrollable() || !n.getActionList().contains(baixo ? AccessibilityNodeInfo.AccessibilityAction.ACTION_SCROLL_FORWARD : AccessibilityNodeInfo.AccessibilityAction.ACTION_SCROLL_BACKWARD)) continue;
            n.getBoundsInScreen(b);
            long area = 1L + (long) b.width() * b.height();
            if (area <= maior) continue;
            maior = area;
            r.no = n;
        }
        if (r.no == null) r.erro = "esta tela não rola mais para " + (baixo ? "baixo" : "cima");
    }

    private static void campo(List<AccessibilityNodeInfo> nos, Passo p, Achado r) {
        List<AccessibilityNodeInfo> campos = new ArrayList<>(), focados = new ArrayList<>(), comNome = new ArrayList<>();
        String quero = Interprete.normalizar(p.alvo);
        for (AccessibilityNodeInfo n : nos) {
            if (!n.isEditable() || !n.isEnabled()) continue;
            campos.add(n);
            if (n.isFocused()) focados.add(n);
            if (!quero.isEmpty() && temNome(n, quero)) comNome.add(n);
        }
        // Sem foco, o app aceitaria a tecla sem fazer nada, e eu diria "feito".
        List<AccessibilityNodeInfo> certos = p.verbo == Verbo.CONFIRMAR || p.aberto && comNome.isEmpty() ? focados : !quero.isEmpty() ? comNome : !focados.isEmpty() ? focados : campos;
        if (certos.size() == 1) {
            r.no = certos.get(0);
            r.nome = curto(rotulo(r.no), 80);
        } else {
            r.certo = certos.size() > 1;
            r.erro = r.certo ? "há mais de um campo para escrever. Diga qual, por exemplo: digite oi no campo Mensagem"
                    : p.verbo == Verbo.CONFIRMAR ? "nenhum campo está em uso para eu confirmar" : quero.isEmpty() ? "não achei um campo para escrever nesta tela. Diga onde, por exemplo: digite oi em Pesquisar" : "não achei o campo «" + p.alvo + "» nesta tela";
        }
    }
}
