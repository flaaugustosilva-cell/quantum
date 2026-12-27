package br.quantum.assistente;

import java.math.BigDecimal;
import java.math.MathContext;
import java.math.RoundingMode;
import java.text.DecimalFormat;
import java.text.DecimalFormatSymbols;
import java.util.Locale;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Converte medidas aqui mesmo, sem internet e sem IA. O que não for um pedido inteiro de conversão devolve null. */
final class Medidas {
    /** Grandeza, valor na unidade de base, como se diz (já sem acento), singular, plural e observação. */
    private static final String[][] UNIDADES = {
            {"comprimento", "0.001", "mm|milimetros?", "milímetro", "milímetros", ""},
            {"comprimento", "0.01", "cm|centimetros?", "centímetro", "centímetros", ""},
            {"comprimento", "1", "m|metros?", "metro", "metros", ""},
            {"comprimento", "1000", "km|quilometros?", "quilômetro", "quilômetros", ""},
            {"comprimento", "0.0254", "pol|polegadas?", "polegada", "polegadas", ""},
            {"comprimento", "0.3048", "pes?", "pé", "pés", ""},
            {"comprimento", "0.9144", "jardas?", "jarda", "jardas", ""},
            {"comprimento", "1609.344", "milhas?", "milha", "milhas", ""},
            {"peso", "0.001", "mg|miligramas?", "miligrama", "miligramas", ""},
            {"peso", "1", "g|gramas?", "grama", "gramas", ""},
            {"peso", "1000", "kg|kgs|quilos?|kilos?|quilogramas?", "quilo", "quilos", ""},
            {"peso", "1000000", "toneladas?", "tonelada", "toneladas", ""},
            {"peso", "15000", "arrobas?", "arroba", "arrobas", "arroba de 15 kg"},
            {"peso", "453.59237", "lbs?|libras?", "libra", "libras", ""},
            {"peso", "28.349523125", "oz|oncas?", "onça", "onças", ""},
            {"volume", "1", "ml|mililitros?", "mililitro", "mililitros", ""},
            {"volume", "1000", "l|litros?", "litro", "litros", ""},
            {"volume", "1000000", "m3|m³|metros? cubicos?", "metro cúbico", "metros cúbicos", ""},
            {"volume", "3785.411784", "galao|galoes", "galão", "galões", "galão americano"},
            {"volume", "240", "xicaras?", "xícara", "xícaras", "xícara de 240 ml"},
            {"volume", "15", "colher(?:es)? de sopa", "colher de sopa", "colheres de sopa", "colher de 15 ml"},
            {"volume", "5", "colher(?:es)? de cha", "colher de chá", "colheres de chá", "colher de 5 ml"},
            {"area", "1", "m2|m²|metros? quadrados?", "metro quadrado", "metros quadrados", ""},
            {"area", "1000000", "km2|km²|quilometros? quadrados?", "quilômetro quadrado", "quilômetros quadrados", ""},
            {"area", "10000", "ha|hectares?", "hectare", "hectares", ""},
            {"velocidade", "1", "km/h|quilometros? por hora", "km/h", "km/h", ""},
            {"velocidade", "3.6", "m/s|metros? por segundo", "m/s", "m/s", ""},
            {"velocidade", "1.609344", "mph|milhas? por hora", "milha por hora", "milhas por hora", ""},
            {"velocidade", "1.852", "nos?", "nó", "nós", ""},
            {"tempo", "1", "s|segundos?", "segundo", "segundos", ""},
            {"tempo", "60", "min|minutos?", "minuto", "minutos", ""},
            {"tempo", "3600", "h|horas?", "hora", "horas", ""},
            {"tempo", "86400", "dias?", "dia", "dias", ""},
            {"tempo", "604800", "semanas?", "semana", "semanas", ""},
            {"temperatura", "C", "°c|ºc|(?:graus? )?celsius|graus? centigrados?|graus?|°|º", "°C", "°C", ""},
            {"temperatura", "F", "°f|ºf|(?:graus? )?fahrenheit", "°F", "°F", ""},
            {"temperatura", "K", "k|(?:graus? )?kelvin", "K", "K", ""},
    };

    private static final String VALOR = "((?:-|menos )?(?:\\d{1,3}(?:\\.\\d{3})+(?:,\\d+)?(?![\\d.])|\\d+(?:[.,]\\d+)?|[a-z]+(?: e [a-z]+)*)) ?";
    private static final String UNIDADE = "([a-z°º][a-z0-9/°º²³ ]*?)";
    private static final Pattern PARA = Pattern.compile("^(?:(?:quanto|quantos|quantas) (?:e|da|dao|sao|fica|vale) |(?:converte(?:r)?|converta|transform(?:e|a|ar)|passe|passa(?:r)?) (?:de )?)?" + VALOR + UNIDADE + "( e mei[oa])? (?:em|para|pra) " + UNIDADE + "$");
    private static final Pattern QUANTOS = Pattern.compile("^quant[oa]s " + UNIDADE + " (?:tem|ha|sao|da|dao|cabem|equivalem? a|correspondem? a|em)(?: em)? " + VALOR + UNIDADE + "( e mei[oa])?$");

    private Medidas() { }

    /** Recebe a frase em minúsculas, sem acento e sem pontuação no fim. */
    static String responder(String t) {
        t = t.replaceFirst("^(?:(?:ei|oi|ola|ok|por favor|quantum|voce pode|me diz|me diga|e) )*", "").replaceAll(" (?:por favor|quantum)$", "");
        Matcher m = PARA.matcher(t);
        if (m.matches()) return converter(m.group(1), m.group(2), m.group(3) != null, m.group(4));
        m = QUANTOS.matcher(t);
        return m.matches() ? converter(m.group(2), m.group(3), m.group(4) != null, m.group(1)) : null;
    }

    private static String converter(String valor, String de, boolean eMeio, String para) {
        BigDecimal v = numero(valor);
        String[] a = unidade(de), b = unidade(para);
        if (v == null || a == null || b == null || a == b || !a[0].equals(b[0]) || v.precision() - v.scale() > 12 || v.scale() > 9) return null;
        if (eMeio) {
            if (v.signum() < 0) return null;
            v = v.add(new BigDecimal("0.5"));
        }
        BigDecimal r;
        if (a[0].equals("temperatura")) {
            r = temperatura(v, a[1], b[1]);
            if (r == null) return "Essa temperatura não existe: fica abaixo do zero absoluto.";
        } else {
            if (v.signum() < 0) return null;
            r = v.multiply(new BigDecimal(a[1])).divide(new BigDecimal(b[1]), MathContext.DECIMAL64);
        }
        BigDecimal curto = r.setScale(6, RoundingMode.HALF_UP);
        boolean exato = curto.compareTo(r) == 0;
        // Aproximado: duas casas, ou três algarismos quando o número é pequeno.
        if (!exato) curto = r.setScale(Math.max(2, Math.min(12, 3 - r.precision() + r.scale())), RoundingMode.HALF_UP);
        String nota = !a[5].isEmpty() ? a[5] : b[5];
        if (!a[5].isEmpty() && !b[5].isEmpty()) nota += ", " + b[5];
        return escrever(v, a) + (exato ? " = " : " ≈ ") + escrever(curto, b) + (nota.isEmpty() ? "" : " (" + nota + ")");
    }

    private static BigDecimal temperatura(BigDecimal v, String de, String para) {
        BigDecimal zero = new BigDecimal("273.15"), nove = new BigDecimal("1.8"), trinta = new BigDecimal(32);
        BigDecimal k = de.equals("K") ? v : (de.equals("C") ? v : v.subtract(trinta).divide(nove, MathContext.DECIMAL64)).add(zero);
        // A folga é só para o arredondamento de -459,67 °F.
        if (k.compareTo(new BigDecimal("-0.000001")) < 0) return null;
        if (para.equals("K")) return k;
        BigDecimal c = k.subtract(zero);
        return para.equals("C") ? c : c.multiply(nove).add(trinta).round(new MathContext(13));
    }

    private static BigDecimal numero(String n) {
        boolean menos = n.startsWith("-") || n.startsWith("menos ");
        n = n.replaceFirst("^(?:-|menos )", "");
        BigDecimal v;
        if (n.matches("\\d.*")) v = new BigDecimal(n.matches("\\d{1,3}(?:\\.\\d{3})+(?:,\\d+)?") ? n.replace(".", "").replace(',', '.') : n.replace(',', '.'));
        else if (n.matches("mei[oa]")) v = new BigDecimal("0.5");
        else {
            Integer i = Interprete.numeroFalado(n);
            if (i == null) return null;
            v = BigDecimal.valueOf(i);
        }
        return menos ? v.negate() : v;
    }

    private static String[] unidade(String u) {
        for (String[] x : UNIDADES) if (u.matches(x[2])) return x;
        return null;
    }

    private static String escrever(BigDecimal v, String[] u) {
        String n = new DecimalFormat("#,##0.############", DecimalFormatSymbols.getInstance(new Locale("pt", "BR"))).format(v);
        return n + " " + (v.abs().compareTo(new BigDecimal(2)) < 0 ? u[3] : u[4]);
    }
}
