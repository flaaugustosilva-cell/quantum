package br.quantum.assistente;

import java.util.regex.Pattern;

/** Barra o envio à IA de texto com dado pessoal evidente. É uma rede de proteção, não uma garantia. */
public final class Privacidade {
    private Privacidade() {}

    private static final Pattern EMAIL = Pattern.compile("[\\w.+-]+@[\\w-]+\\.[\\w.]+");
    private static final Pattern CPF = Pattern.compile("(?<!\\d)\\d{3}[. ]?\\d{3}[. ]?\\d{3}[- ]?\\d{2}(?!\\d)");
    private static final Pattern FONE = Pattern.compile("(?<!\\d)(?:\\+?55 ?)?\\(?\\d{2}\\)? ?9?\\d{4}[- ]?\\d{4}(?!\\d)");
    private static final Pattern CARTAO = Pattern.compile("(?<!\\d)(?:\\d[ -]?){13,19}(?!\\d)");
    private static final Pattern SEGREDO = Pattern.compile(
            "(?iu)\\b(?:senha|token|pin|c[oó]digo de (?:seguran[cç]a|verifica[cç][aã]o)|api[ _-]?key)\\b(?:\\s+(?:é|eh)\\s+|\\s*[:=]\\s*)\\S+"
            + "|\\b(?:sk|gsk|ghp|tvly)[-_][A-Za-z0-9_-]{8,}");

    /** Motivo para não enviar, ou null se pode seguir para a confirmação. */
    public static String motivoBloqueio(String t) {
        if (EMAIL.matcher(t).find()) return "um e-mail";
        if (SEGREDO.matcher(t).find()) return "uma senha ou código";
        if (CPF.matcher(t).find()) return "um número que parece CPF ou telefone";
        if (CARTAO.matcher(t).find()) return "um número que parece cartão ou documento";
        if (FONE.matcher(t).find()) return "um número que parece telefone";
        return null;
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
        String r = t;
        for (Pattern p : new Pattern[] {EMAIL, SEGREDO, CARTAO, CPF, FONE}) r = p.matcher(r).replaceAll("[removido]");
        return r;
    }
}
