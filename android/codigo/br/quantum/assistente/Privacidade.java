package br.quantum.assistente;

import java.text.Normalizer;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Barra o envio à IA de texto com dado pessoal evidente. É uma rede de proteção, não uma garantia. */
public final class Privacidade {
    private Privacidade() {}

    private static final String TRACO = "\\-\u2010-\u2015\u2212";
    private static final String SEP = "[ ." + TRACO + "]";
    private static final String OCTETO = "(?:25[0-5]|2[0-4]\\d|1?\\d?\\d)";
    private static final Pattern EMAIL = Pattern.compile("[\\w.+-]+@[\\w-]+\\.[\\w.]+");
    /** Um endereço IP, como 192.168.100.20, não é CPF. */
    private static final Pattern CPF = Pattern.compile("(?<!\\d)(?!" + OCTETO + "(?:\\." + OCTETO + "){3}(?!\\d))\\d{3}" + SEP + "?\\d{3}" + SEP + "?\\d{3}" + SEP + "{0,3}\\d{2}(?!\\d)");
    /** Ponto logo depois do DDD só vale com outro corte no meio: "-23.55052000" é latitude. */
    private static final Pattern FONE = Pattern.compile("(?<!\\d)(?:(?:\\+?55" + SEP + "?)?(?:\\(0?\\d{2}\\)" + SEP + "?|0?\\d{2}(?:[ " + TRACO + "]|\\.(?=9?\\d{4}" + SEP + "\\d{4}))?)"
            + "(?:9" + SEP + "?)?\\d{4}" + SEP + "?\\d{4}|9\\d{4}[" + TRACO + "]\\d{4})(?!\\d)");
    /** Número com ponto a cada três casas, como 1.000.000.000.000, não é cartão. */
    private static final Pattern CARTAO = Pattern.compile("(?<!\\d)(?!\\d{1,3}(?:\\.\\d{3})+(?!\\d))\\d(?:" + SEP + "{0,2}\\d){12,18}(?!\\d)");
    private static final String ENTRE = "(?:\\s+[^\\s\\d:=]{1,14}){0,4}";
    private static final String EH = "(?:\\s*[:=]\\s*|\\s+(?:é|eh)\\s+)";
    private static final String NUMEROS = "(?:[A-Z]{1,3}-)?\\d(?:[ -]?\\d){3,7}(?!\\d)";
    private static final Pattern SEGREDO = Pattern.compile(
            "(?iu)\\b(?:senha|password|token|pin|c[oó]digo de (?:seguran[cç]a|verifica[cç][aã]o)|api[ _-]?key)\\b" + EH + "(?:" + NUMEROS + "|\\S+)"
            // Com palavras no meio, "senha do banco é 4321", só vale com número ou símbolo no valor.
            + "|\\b(?:senha|password|token|pin)\\b" + ENTRE + EH + "(?=\\S*[\\d@#\\$%\\&\\*_])\\S{4,}"
            + "|\\b(?:senha|password)\\s+(?:d[eoa]s?\\s+\\S{1,14}\\s+)?(?=\\S*\\d)\\S{4,}"
            + "|\\b(?:token|pin)\\s+(?=\\S*\\d{4})\\S+"
            + "|\\b(?:sk|gsk|ghp|tvly)[-_][A-Za-z0-9_-]{8,}");
    /** Código dito na frase. Não vale para a memória: "o código do cliente é 884213" pode ser guardado. */
    private static final Pattern CODIGO_DITO = Pattern.compile("(?iu)\\bc[oó]digo\\b" + ENTRE + EH + NUMEROS
            + "|\\bc[oó]digo de (?:seguran[cç]a|verifica[cç][aã]o|confirma[cç][aã]o|acesso)\\s+" + NUMEROS);
    /** Palavras que, perto de um número, dizem que ele é um código. "Código Penal de 1940" não conta. */
    private static final Pattern PERTO_DE_CODIGO = Pattern.compile("(?iu)\\bc[oó]digos?\\b(?!\\s+(?:penal|civil|gen[eé]tico|postal|aberto|fonte|eleitoral|florestal|tribut[aá]rio|de (?:barras|defesa|tr[aâ]nsito|[eé]tica|processo)))"
            + "|\\b(?:code|tokens?|senhas?|password|pin|otp|login|verifica[cç][aã]o|verify|verification|autentica[cç][aã]o|confirma[cç][aã]o|compartilhe|de acesso|para (?:entrar|confirmar|acessar))\\b");
    private static final Pattern JA_ESCONDIDO = Pattern.compile("\\[código[^\\]]*\\]?");
    /** Código em caixinhas: a tela entrega um dígito por linha. */
    private static final Pattern UM_POR_LINHA = Pattern.compile("(?<![^\\n])\\d(?:\\n\\d){3,}(?![^\\n])");
    /** Apps de banco, pagamento, senhas e autenticação: a tela deles não é lida. */
    private static final Pattern APP_RESERVADO = Pattern.compile("(?i)bank|banco|bradesco|itau|santander|\\.(?:nu|bb|c6|xp)\\.|caixa|sicoob|sicredi|\\.btg|intermedium|bancointer|picpay|mercadopago|paypal"
            + "|pagseguro|\\.uol\\.ps|\\.spay|\\.neon|authy|wallet|authenticator|bitwarden|1password|onepassword|lastpass|keepass|dashlane");

    private static final String ALGARISMO = "(?:zero|uma?|dois|duas|tr[eê]s|quatro|cinco|seis|meia|sete|oito|nove|\\d)";
    private static final String SECRETO = "(?:senhas?|password|pin|token|otp|cvv2?|cvc2?|c[oó]digos?(?: (?:de (?:seguran[cç]a|verifica[cç][aã]o|confirma[cç][aã]o|acesso)|d[eo] (?:meu |seu )?cart[aã]o|(?:que fica )?atr[aá]s))?)";
    /** O código do cartão. O 188 fica de fora: é o telefone do CVV, Centro de Valorização da Vida, e essa pergunta não pode ser barrada. */
    private static final Pattern CVV = Pattern.compile("(?iu)\\b(?:cvv2?|cvc2?|c[oó]digo (?:de seguran[cç]a|d[eo] (?:meu |seu )?cart[aã]o|(?:que fica )?atr[aá]s))\\b.{0,40}?(?<!\\d)(?!188(?!\\d))\\d(?:[ .,-]?\\d){2,3}(?!\\d)"
            + "|(?<!\\d)(?!188(?!\\d))\\d(?:[ .,-]?\\d){2,3}(?!\\d).{0,30}?\\b(?:cvv2?|cvc2?)\\b"
            + "|\\b(?:cvv2?|cvc2?)\\b.{0,20}?\\b(?!cento e oitenta e oito\\b)(?:cem|cento|duzentos|trezentos|quatrocentos|quinhentos|seiscentos|setecentos|oitocentos|novecentos)\\b");
    /** Algarismos ditos um a um e "884213 é a minha senha", em qualquer ordem. */
    private static final Pattern SEGREDO_FALADO = Pattern.compile("(?iu)\\b" + SECRETO + "\\b.{0,30}?(?<![\\p{L}\\d])" + ALGARISMO + "(?:[ ,.-]+" + ALGARISMO + "){2,15}(?![\\p{L}\\d])"
            + "|(?<![\\p{L}\\d])" + ALGARISMO + "(?:[ ,.-]+" + ALGARISMO + "){2,15}\\s+(?:é|eh|foi|como)\\s.{0,20}?\\b" + SECRETO + "\\b"
            + "|(?<!\\d)\\d(?:[ -]?\\d){3,7}\\s+(?:é|eh)\\s+(?:[ao]\\s+)?(?:(?:minha|meu|sua|seu)\\s+)?" + SECRETO + "\\b"
            + "|(?<!\\d)\\d(?:[ -]?\\d){3,7}\\s+(?:é|eh)\\s+(?:[ao]\\s+)?(?:minha|meu|sua|seu)\\s+(?:confirma[cç][aã]o|verifica[cç][aã]o|autentica[cç][aã]o)\\b");
    private static final Pattern PERTO_FORTE = Pattern.compile("(?iu)\\b(?:verifica[cç][aã]o|verification|autentica[cç][aã]o|confirma[cç][aã]o|otp|compartilhe)\\b");

    /** Número com cara de código perto de uma palavra de código. Com quatro algarismos, só perto das palavras mais certas, e ano não conta. */
    private static boolean codigoPerto(String t) {
        Matcher m = Aviso.CODIGO.matcher(t);
        while (m.find()) {
            String perto = t.substring(Math.max(0, m.start() - 60), m.start()) + " | " + t.substring(m.end(), Math.min(t.length(), m.end() + 40));
            boolean curto = m.group().matches("\\d{4}|(?=.*[A-Z])[A-Z\\d]+");
            if (curto && m.group().matches("(?:1[5-9]|20)\\d\\d")) continue;
            if ((curto ? PERTO_FORTE : PERTO_DE_CODIGO).matcher(perto).find()) return true;
        }
        return false;
    }

    static boolean appReservado(String pacote) { return APP_RESERVADO.matcher(pacote).find(); }

    /** Esconde números curtos que estão perto de uma palavra como "código", inclusive na linha de cima ou de baixo. */
    private static String semCodigoPerto(String t) {
        Matcher m = Aviso.CODIGO.matcher(t);
        StringBuffer s = new StringBuffer();
        while (m.find()) {
            String perto = t.substring(Math.max(0, m.start() - 60), m.start()) + " | " + t.substring(m.end(), Math.min(t.length(), m.end() + 40));
            m.appendReplacement(s, PERTO_DE_CODIGO.matcher(JA_ESCONDIDO.matcher(perto).replaceAll("")).find() ? "[código escondido]" : Matcher.quoteReplacement(m.group()));
        }
        return m.appendTail(s).toString();
    }

    /** Motivo para não enviar, ou null se pode seguir para a confirmação. */
    public static String motivoBloqueio(String bruto) {
        String t = Normalizer.normalize(bruto, Normalizer.Form.NFKC);
        if (EMAIL.matcher(t).find()) return "um e-mail";
        if (SEGREDO.matcher(t).find() || CODIGO_DITO.matcher(t).find() || CVV.matcher(t).find() || SEGREDO_FALADO.matcher(t).find()) return "uma senha ou código";
        if (CPF.matcher(t).find()) return "um número que parece CPF ou telefone";
        if (CARTAO.matcher(t).find()) return "um número que parece cartão ou documento";
        if (FONE.matcher(t).find()) return "um número que parece telefone";
        return codigoPerto(t) ? "uma senha ou código" : null;
    }

    private static final Pattern FALA_DE_SENHA = Pattern.compile("(?iu)\\b(?:senhas?|passwords?|cvv|cvc|pin|token|c[oó]digo d[eoa]s? (?:seguran[cç]a|acesso|cofre|alarme|port[aã]o|porta|cart[aã]o|celular))\\b");
    /** Telefone escrito como telefone: DDD separado e um corte no meio. */
    private static final Pattern FONE_CLARO = Pattern.compile("(?<![\\d.])(?:\\+?55 ?)?\\(?\\d{2}\\)? ?9?\\d{4}[- ]\\d{4}(?!\\d|[ .-]\\d)");
    private static final Pattern NUMERO_LONGO = Pattern.compile("\\d(?:[\\s./-]{0,3}\\d){10,}");

    /** Motivo para não gravar no celular, ou null. E-mail e telefone podem: quem manda guardar é o Flavio. */
    static String motivoParaNaoGuardar(String t) {
        if (FALA_DE_SENHA.matcher(t).find() || SEGREDO.matcher(t).find()) return "fala de senha ou código secreto";
        if (NUMERO_LONGO.matcher(FONE_CLARO.matcher(t).replaceAll(" fone ")).find()) {
            return "tem um número que parece CPF, cartão ou documento. Se for telefone, escreva assim: 11 91234-5678";
        }
        return null;
    }

    /** Troca os mesmos dados por um aviso. Usado no texto da tela, onde e-mail e telefone aparecem a toda hora. */
    static String mascarar(String t) {
        // Só dígitos e espaços de outras escritas viram os comuns: assim "10²" e "½" chegam à IA como estavam.
        StringBuilder igual = new StringBuilder(t.length());
        t.codePoints().forEach(c -> {
            if (Character.isDigit(c)) igual.append(Character.digit(c, 10));
            else if (Character.isSpaceChar(c)) igual.append(' ');
            else igual.appendCodePoint(c);
        });
        // A palavra "senha" fica no aviso: ela ajuda a esconder um código que venha logo depois.
        String r = CVV.matcher(CODIGO_DITO.matcher(SEGREDO.matcher(igual).replaceAll("[senha removida]")).replaceAll("[código escondido]")).replaceAll("[código escondido]");
        for (Pattern p : new Pattern[] {EMAIL, CARTAO, CPF, FONE}) r = p.matcher(r).replaceAll("[removido]");
        return semCodigoPerto(UM_POR_LINHA.matcher(r).replaceAll("[código escondido]"));
    }
}
