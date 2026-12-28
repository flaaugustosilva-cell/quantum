package br.quantum.assistente;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNull;

import java.time.LocalDate;

import org.junit.Test;

public class MedidasTest {
    private static final LocalDate HOJE = LocalDate.of(2026, 12, 24);

    private static void da(String frase, String esperado) { assertEquals(frase, esperado, Contas.responder(frase, HOJE)); }

    @Test public void converte() {
        da("quanto é 5 milhas em km?", "5 milhas = 8,04672 quilômetros");
        da("10 km em milhas", "10 quilômetros ≈ 6,21 milhas");
        da("Quantum, converta 10 libras para quilos", "10 libras ≈ 4,54 quilos");
        da("quantos metros tem um quilômetro", "1 quilômetro = 1.000 metros");
        da("quantos metros tem 1.500 cm", "1.500 centímetros = 15 metros");
        da("1,75 m em pés", "1,75 metro ≈ 5,74 pés");
        da("quantas horas são 90 minutos?", "90 minutos = 1,5 hora");
        da("quantos minutos tem em 2 horas e meia", "2,5 horas = 150 minutos");
        da("meio quilo em gramas", "0,5 quilo = 500 gramas");
        da("quantos gramas tem dois quilos e meio", "2,5 quilos = 2.500 gramas");
        da("quantos ml tem uma xícara", "1 xícara = 240 mililitros (xícara de 240 ml)");
        da("quantas colheres de sopa tem uma xícara", "1 xícara = 16 colheres de sopa (xícara de 240 ml, colher de 15 ml)");
        da("100 km/h em m/s", "100 km/h ≈ 27,78 m/s");
        da("3 hectares em metros quadrados", "3 hectares = 30.000 metros quadrados");
        da("1 mm em km", "1 milímetro = 0,000001 quilômetro");
        da("1 mg em toneladas", "1 miligrama ≈ 0,000000001 tonelada");
    }

    @Test public void temperatura() {
        da("100°F em °C", "100 °F ≈ 37,78 °C");
        da("quanto é 180 graus celsius em fahrenheit", "180 °C = 356 °F");
        da("quantos graus celsius são 32 fahrenheit", "32 °F = 0 °C");
        da("menos 40 graus em fahrenheit", "-40 °C = -40 °F");
        da("25 graus em kelvin", "25 °C = 298,15 K");
        da("0 kelvin em fahrenheit", "0 K = -459,67 °F");
        da("-300 graus em kelvin", "Essa temperatura não existe: fica abaixo do zero absoluto.");
    }

    @Test public void oQueNaoEMedida() {
        for (String x : new String[] {"10 libras em reais", "200 reais em dólar", "5 km em 30 minutos", "quantos gramas tem uma xícara", "quantos gramas tem uma xícara de farinha", "quantas pessoas tem em 2 metros quadrados",
                "correr 5 km em horas", "me lembre em 90 minutos", "timer de 10 minutos", "2 horas em horas", "menos 3 metros em km", "quantos dias tem um ano", "quantos quilos eu perdi", "que horas são em Lisboa",
                "alarme em 2 horas", "quantos metros tem a torre", "vou para casa em minutos"}) assertNull(x + " -> " + Contas.responder(x, HOJE), Contas.responder(x, HOJE));
    }

    /** O pedido chega como conta, sem cartão; alarme, timer e lembrete continuam sendo eles mesmos. */
    @Test public void naoTomaOLugarDosOutros() {
        assertEquals(Pedido.Tipo.CONTA, Interprete.entender("quantos ml tem 2 litros").tipo);
        assertEquals(Pedido.Tipo.TIMER, Interprete.entender("timer de 90 minutos").tipo);
    }
}
