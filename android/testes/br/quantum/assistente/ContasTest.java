package br.quantum.assistente;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNull;

import java.time.LocalDate;
import org.junit.Test;

public class ContasTest {
    private static final LocalDate HOJE = LocalDate.of(2026, 12, 24);

    private static void da(String frase, String esperado) { assertEquals(frase, esperado, Contas.responder(frase, HOJE)); }

    @Test public void contas() {
        da("quanto é 15 por cento de 200", "15% de 200 = 30");
        da("Quanto é 15% de 200?", "15% de 200 = 30");
        da("25 vezes 4", "25 × 4 = 100");
        da("quanto é 10 mais 5 vezes 2", "10 + 5 × 2 = 20");
        da("quanto é (10+5)*2", "(10 + 5) × 2 = 30");
        da("quanto dá 1.234,50 mais 0,5", "1.234,50 + 0,5 = 1.235");
        da("quanto é 10 dividido por 4", "10 ÷ 4 = 2,5");
        da("quanto é 10 dividido por 3", "10 ÷ 3 ≈ 3,3333333333");
        da("quanto é 1/3 vezes 3", "1 ÷ 3 × 3 ≈ 1");
        da("raiz quadrada de 144", "√144 = 12");
        da("raiz quadrada de 2", "√2 ≈ 1,4142135624");
        da("12 ao quadrado", "12² = 144");
        da("quanto é 2 elevado a 10", "2^10 = 1.024");
        da("quanto é dois mais dois", "2 + 2 = 4");
        da("quanto é 3x4", "3 × 4 = 12");
        da("quanto é 7 menos 10", "7 - 10 = -3");
        da("200 mais 10%", "200 + 10% = 220");
        da("20% de desconto em 150", "150 - 20% de 150 = 120");
        da("Quantum, quanto é 0,1 mais 0,2?", "0,1 + 0,2 = 0,3");
        da("quanto é 5 dividido por 0", "Não dá para dividir por zero.");
        da("quanto é 99 elevado a 60", "Essa conta fica grande demais para eu fazer aqui.");
    }

    @Test public void oQueNaoEConta() {
        for (String x : new String[] {"3234-5678", "24/12", "11 91234-5678", "quanto é o dólar", "quanto é 200 reais em dólar", "mais uma vez", "quanto custa 2 mais 1 pizza", "quanto é", "15", "quanto é 15",
                "o que é x", "me explica 2 mais 2", "quanto é 2 mais", "123.456.789-09", "por que 2 vezes 3 é 6", "+55 11 91234-5678", "menos 5", "quanto é 10 + + "}) assertNull(x + " -> " + Contas.responder(x, HOJE), Contas.responder(x, HOJE));
    }

    @Test public void datas() {
        da("quantos dias faltam para o Natal?", "Falta 1 dia para sexta-feira, 25 de dezembro de 2026.");
        da("quantos dias faltam para 24 de dezembro", "É hoje, quinta-feira, 24 de dezembro de 2026.");
        da("falta quanto tempo para o ano novo", "Faltam 8 dias para sexta-feira, 1º de janeiro de 2027.");
        da("quantos dias faltam pra 10 de março de 2027", "Faltam 76 dias para quarta-feira, 10 de março de 2027.");
        da("quantos dias faltam para 10 de março de 2020", "Esse dia já passou: foi terça-feira, 10 de março de 2020.");
        da("que dia da semana cai 25 de janeiro", "Segunda-feira, 25 de janeiro de 2027.");
        da("que dia é amanhã", "Sexta-feira, 25 de dezembro de 2026.");
        da("que dia foi ontem?", "Quarta-feira, 23 de dezembro de 2026.");
        da("que dia cai 29 de fevereiro", "Terça-feira, 29 de fevereiro de 2028.");
        da("que dia cai dia 5", "Terça-feira, 5 de janeiro de 2027.");
        da("que dia vai ser daqui a 30 dias", "Sábado, 23 de janeiro de 2027.");
        da("que dia cai 31 de fevereiro", "Essa data não existe.");
        for (String x : new String[] {"que dia é hoje", "que dia é o aniversário da Ana", "quanto tempo falta para a prova", "que dia cai 5 de brumário", "quantos dias tem um ano"}) assertNull(x, Contas.responder(x, HOJE));
    }
}
