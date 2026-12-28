package br.quantum.assistente;

import java.math.BigDecimal;
import java.math.MathContext;
import java.math.RoundingMode;
import java.text.DecimalFormat;
import java.text.DecimalFormatSymbols;
import java.text.Normalizer;
import java.time.DateTimeException;
import java.time.LocalDate;
import java.time.format.TextStyle;
import java.time.temporal.ChronoUnit;
import java.util.List;
import java.util.Locale;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Contas e datas feitas aqui mesmo, sem internet e sem IA. O que não for uma conta inteira devolve null e segue o caminho normal. */
final class Contas {
    private static final MathContext PRECISAO = MathContext.DECIMAL64;
    private static final Locale BR = new Locale("pt", "BR");
    private static final List<String> MESES = List.of("janeiro", "fevereiro", "marco", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro");
    private static final String INICIO = "^(?:(?:ei|oi|ola|ok|por favor|quantum|voce pode|me diz|me diga|e) )*(?:quanto (?:e|da|sao|fica|vale|deu)|quantos sao|calcul(?:ar?|e)|(?:qual (?:e )?)?o (?:resultado|valor) de|faz(?:er)? a conta(?: de)?|faca a conta(?: de)?) ";
    private static final String CONTA_SO = "[0-9.,+\\-*/^%()r ]+";

    /** Número com ponto de milhar e vírgula decimal, como se escreve no Brasil; "3.5" também vale. */
    private static final Pattern NUMERO = Pattern.compile("\\d{1,3}(?:\\.\\d{3})+(?:,\\d+)?(?![\\d.])|\\d+(?:[.,]\\d+)?");

    private final String s;
    private int i;

    private Contas(String s) { this.s = s; }

    static String responder(String frase, LocalDate hoje) {
        if (frase.length() > 120) return null;
        String t = Normalizer.normalize(frase.toLowerCase(Locale.ROOT), Normalizer.Form.NFD).replaceAll("\\p{M}+", "").replaceAll("[?!;]|[.,]+(?=\\s|$)", "").replaceAll("\\s+", " ").trim();
        String d = data(t.replace(",", ""), hoje);
        if (d != null) return d;
        String c = conta(t);
        return c != null ? c : Medidas.responder(t);
    }

    // ---------------------------------------------------------------- contas

    private static String conta(String t) {
        String semInicio = t.replaceFirst(INICIO, "");
        boolean pediu = !semInicio.equals(t);
        String e = " " + semInicio.replaceAll(" (?:por favor|quantum)$", "") + " ";
        e = e.replaceAll("(?<=\\d)(?=[x×÷])|(?<=[x×÷])(?=\\d)", " ").replace("r$", " ");
        // "20% de desconto em 150" é 150 menos 20%.
        e = e.replaceAll(" (\\S+) ?(?:%|por cento) de desconto (?:em|de|sobre|num valor de) (\\S+) ", " $2 menos $1% de $2 ");
        boolean falada = e.matches(".* (?:mais|vezes|x|×|÷|dividido|multiplicado|elevado|ao quadrado|ao cubo|raiz|por cento) .*") || e.matches(".*[%+*].*");
        for (String[] x : new String[][] {{"raiz quadrada(?: de)?", "r"}, {"multiplicado por|vezes|x|×", "*"}, {"dividido por|dividido|÷", "/"}, {"ao quadrado", "^ 2"}, {"ao cubo", "^ 3"}, {"elevado (?:a|ao)", "^"},
                {"mais", "+"}, {"menos", "-"}, {"por cento", "%"}}) e = e.replaceAll("(?<= )(?:" + x[0] + ")(?: |$)", x[1] + " ");
        // Porcentagem de um valor; "de" sozinho não é conta.
        e = e.replaceAll("% d[eoa] ", "% * ");
        StringBuilder b = new StringBuilder();
        for (String p : e.trim().split(" ")) {
            Integer n = Interprete.numeroFalado(p);
            b.append(b.length() == 0 ? "" : " ").append(n == null ? p : String.valueOf(n));
        }
        e = b.toString();
        // Sem "quanto é", um telefone (3234-5678) ou uma data (24/12) não podem virar conta.
        if (!e.matches(CONTA_SO) || !e.matches(".*\\d.*") || !e.matches(".*[+\\-*/^%r].*") || !pediu && !falada) return null;
        try {
            Contas c = new Contas(e.replace(" ", ""));
            BigDecimal r = c.soma();
            if (c.i < c.s.length()) return null;
            BigDecimal curto = r.setScale(Math.max(0, Math.min(10, 14 - r.precision() + r.scale())), RoundingMode.HALF_UP);
            return bonito(c.s) + (curto.compareTo(r) == 0 && !c.quebrou ? " = " : " ≈ ") + escrever(curto);
        } catch (Zero z) {
            return "Não dá para dividir por zero.";
        } catch (Grande g) {
            return "Essa conta fica grande demais para eu fazer aqui.";
        } catch (RuntimeException x) {
            return null;
        }
    }

    private static final class Zero extends ArithmeticException { }

    private static final class Grande extends ArithmeticException { }

    /** O resultado foi arredondado em algum passo. */
    private boolean quebrou;

    private boolean tem(char c) {
        if (i < s.length() && s.charAt(i) == c) {
            i++;
            return true;
        }
        return false;
    }

    private BigDecimal cabe(BigDecimal v) {
        if (v.signum() != 0 && v.precision() - v.scale() > 15) throw new Grande();
        BigDecimal r = v.round(PRECISAO);
        quebrou |= r.compareTo(v) != 0;
        return r;
    }

    private BigDecimal soma() {
        BigDecimal v = produto();
        while (true) {
            boolean mais = tem('+');
            if (!mais && !tem('-')) return v;
            int antes = i;
            BigDecimal d = produto();
            // "200 mais 10%" quer dizer 10% de 200, como na calculadora.
            if (s.substring(antes, i).matches("[\\d.,]+%")) d = d.multiply(v);
            v = cabe(mais ? v.add(d) : v.subtract(d));
        }
    }

    private BigDecimal produto() {
        BigDecimal v = potencia();
        while (true) {
            if (tem('*')) v = cabe(v.multiply(potencia()));
            else if (tem('/')) {
                BigDecimal d = potencia();
                if (d.signum() == 0) throw new Zero();
                BigDecimal q = v.divide(d, PRECISAO);
                quebrou |= q.multiply(d).compareTo(v) != 0;
                v = cabe(q);
            } else return v;
        }
    }

    private BigDecimal potencia() {
        if (tem('-')) return potencia().negate();
        BigDecimal v = parte();
        while (tem('^')) {
            int n = parte().intValueExact();
            if (n < 0 || n > 60) throw new Grande();
            BigDecimal r = BigDecimal.ONE;
            for (int k = 0; k < n; k++) r = cabe(r.multiply(v));
            v = r;
        }
        return v;
    }

    private BigDecimal parte() {
        BigDecimal v;
        if (tem('r')) {
            v = parte();
            if (v.signum() < 0) throw new IllegalArgumentException();
            BigDecimal q = BigDecimal.valueOf(Math.sqrt(v.doubleValue()));
            quebrou |= q.multiply(q).compareTo(v) != 0;
            return q;
        }
        if (tem('(')) {
            v = soma();
            if (!tem(')')) throw new IllegalArgumentException();
        } else {
            Matcher m = NUMERO.matcher(s);
            if (!m.find(i) || m.start() != i) throw new IllegalArgumentException();
            i = m.end();
            String n = m.group();
            v = cabe(new BigDecimal(n.matches("\\d{1,3}(?:\\.\\d{3})+(?:,\\d+)?") ? n.replace(".", "").replace(',', '.') : n.replace(',', '.')));
        }
        return tem('%') ? v.movePointLeft(2) : v;
    }

    /** A conta como foi entendida, para ele conferir. */
    private static String bonito(String s) {
        return s.replace("%*", "% de ").replaceAll("(?<=[\\d)%])([+\\-*/])", " $1 ").replace("*", "×").replace("/", "÷").replace("r", "√").replace("^2", "²").replace("^3", "³");
    }

    private static String escrever(BigDecimal v) {
        DecimalFormat f = new DecimalFormat("#,##0.##########", DecimalFormatSymbols.getInstance(BR));
        return f.format(v);
    }

    // ---------------------------------------------------------------- datas

    private static final String DIA = "(?:o |a |dia )*(hoje|amanha|depois de amanha|ontem|natal|ano novo|(?:primeiro|\\d{1,2})(?: de [a-z]+)?(?: de \\d{4})?|\\d{1,2}/\\d{1,2}(?:/\\d{4})?)";
    private static final Pattern FALTAM = Pattern.compile("^(?:quantos dias )?falt(?:am?|a) (?:quantos dias |quanto(?: tempo)? )?(?:para|pra|pro|ate) " + DIA + "$|^quant(?:os dias|o tempo) falt(?:am?|a) (?:para|pra|pro|ate) " + DIA + "$");
    private static final Pattern SEMANA = Pattern.compile("^(?:em )?(?:que|qual) dia(?: da semana)? (?:e|cai|vai cair|vai ser|sera|foi|caiu) (?:em |no |na )?" + DIA + "$");
    private static final Pattern DAQUI = Pattern.compile("^(?:que|qual) (?:dia|data) (?:e|vai ser|sera|cai) (?:daqui a |em )(\\d{1,4}) (dias?|semanas?|mes(?:es)?)$");

    private static String data(String t, LocalDate hoje) {
        t = t.replaceFirst("^(?:(?:ei|oi|ola|ok|por favor|quantum|me diz|me diga) )*", "").replaceAll(" (?:por favor|quantum)$", "");
        try {
            Matcher m = FALTAM.matcher(t);
            if (m.matches()) {
                LocalDate d = dia(m.group(1) != null ? m.group(1) : m.group(2), hoje);
                if (d == null) return null;
                long n = ChronoUnit.DAYS.between(hoje, d);
                return n < 0 ? "Esse dia já passou: foi " + extenso(d) + "." : n == 0 ? "É hoje, " + extenso(d) + "." : (n == 1 ? "Falta 1 dia" : "Faltam " + n + " dias") + " para " + extenso(d) + ".";
            }
            m = SEMANA.matcher(t);
            if (m.matches() && !m.group(1).equals("hoje")) {
                LocalDate d = dia(m.group(1), hoje);
                return d == null ? null : maiuscula(extenso(d)) + ".";
            }
            m = DAQUI.matcher(t);
            if (m.matches()) {
                int n = Integer.parseInt(m.group(1));
                char u = m.group(2).charAt(0);
                return maiuscula(extenso(u == 'd' ? hoje.plusDays(n) : u == 's' ? hoje.plusWeeks(n) : hoje.plusMonths(n))) + ".";
            }
        } catch (DateTimeException e) {
            return "Essa data não existe.";
        }
        return null;
    }

    /** Sem ano, vale a próxima vez que o dia chegar. */
    private static LocalDate dia(String q, LocalDate hoje) {
        switch (q) {
            case "hoje": return hoje;
            case "amanha": return hoje.plusDays(1);
            case "depois de amanha": return hoje.plusDays(2);
            case "ontem": return hoje.minusDays(1);
            case "natal": q = "25 de dezembro"; break;
            case "ano novo": q = "1 de janeiro"; break;
            default:
        }
        Matcher m = Pattern.compile("^(primeiro|\\d{1,2})(?:(?: de |/)([a-z]+|\\d{1,2}))?(?:(?: de |/)(\\d{4}))?$").matcher(q);
        if (!m.matches()) return null;
        int d = m.group(1).equals("primeiro") ? 1 : Integer.parseInt(m.group(1));
        if (m.group(2) == null) {
            if (m.group(3) != null) return null;
            if (d < 1 || d > 31) throw new DateTimeException("dia");
            for (LocalDate mes = hoje.withDayOfMonth(1); ; mes = mes.plusMonths(1)) {
                if (d <= mes.lengthOfMonth() && !mes.withDayOfMonth(d).isBefore(hoje)) return mes.withDayOfMonth(d);
            }
        }
        int mes = m.group(2).matches("\\d+") ? Integer.parseInt(m.group(2)) : MESES.indexOf(m.group(2)) + 1;
        if (mes == 0 && !m.group(2).matches("\\d+")) return null;
        if (m.group(3) != null) return LocalDate.of(Integer.parseInt(m.group(3)), mes, d);
        // 2024 foi bissexto: confere o dia sem recusar 29 de fevereiro.
        LocalDate.of(2024, mes, d);
        for (int ano = hoje.getYear(); ; ano++) {
            if (d == 29 && mes == 2 && !java.time.Year.isLeap(ano)) continue;
            LocalDate x = LocalDate.of(ano, mes, d);
            if (!x.isBefore(hoje)) return x;
        }
    }

    private static String extenso(LocalDate d) {
        return d.getDayOfWeek().getDisplayName(TextStyle.FULL, BR) + ", " + (d.getDayOfMonth() == 1 ? "1º" : String.valueOf(d.getDayOfMonth())) + " de " + d.getMonth().getDisplayName(TextStyle.FULL, BR) + " de " + d.getYear();
    }

    private static String maiuscula(String t) { return t.substring(0, 1).toUpperCase(BR) + t.substring(1); }
}
