package br.quantum.assistente;

import static org.junit.Assert.assertTrue;
import static org.junit.Assert.assertArrayEquals;
import static org.junit.Assert.assertEquals;

import br.quantum.assistente.Pedido.Tipo;
import java.util.List;
import org.junit.Test;

public class InterpreteTest {
    private static Pedido p(String t) { return Interprete.entender(t); }

    private static void tipo(Tipo esperado, String... frases) {
        for (String f : frases) assertEquals(f, esperado, p(f).tipo);
    }

    @Test public void memoria() {
        String[][] g = {{"guarde que meu sapato é 42", "meu sapato é 42"}, {"Anote: o wifi da Ana é Casa5", "o wifi da Ana é Casa5"}, {"lembre-se de que a Bia não come carne", "a Bia não come carne"},
                {"anota aí que a vaga é a 12.", "a vaga é a 12"}, {"guardar na memória que o carro é prata", "o carro é prata"}, {"Você pode guardar que meu sapato é 42?", "meu sapato é 42"}, {"quero que você guarde que a vaga é a 12", "a vaga é a 12"},
                {"não esqueça que a Bia não come carne", "a Bia não come carne"}, {"guardar o número da vaga, 12", "o número da vaga, 12"}};
        for (String[] x : g) {
            assertEquals(x[0], Tipo.GUARDAR, p(x[0]).tipo);
            assertEquals(x[0], x[1], p(x[0]).texto);
        }
        tipo(Tipo.MEMORIA_VER, "o que você sabe sobre mim?", "ver a memória", "minhas anotações", "o que eu guardei", "o que você sabe sobre o sapato?", "procurar na memória carro");
        assertEquals("o sapato", p("o que você sabe sobre o sapato?").texto);
        assertEquals("", p("o que você sabe sobre mim?").texto);
        tipo(Tipo.ESQUECER, "esqueça o sapato", "esquecer que a Bia não come carne", "apagar a memória", "esqueça tudo", "apagar a anotação do carro");
        assertEquals("", p("esqueça tudo").texto);
        assertEquals("sapato", p("esqueça o sapato").texto);
        tipo(Tipo.FALTA, "guarde que " + "a".repeat(301));
        tipo(Tipo.PERGUNTA, "como guardar dinheiro?", "guardar dinheiro vale a pena", "guarda compartilhada como funciona", "guarda roupa barato", "o que é memória RAM?");
        tipo(Tipo.LEMBRAR, "me lembre de guardar o carro às 8h", "lembre-se de tomar o remédio às 15h", "não esqueça de tomar o remédio às 15h");
        tipo(Tipo.AGENDA, "anote na agenda dentista amanhã às 15h");
        assertEquals("o sapato", p("Quantum, o que você sabe sobre o sapato?").texto);
    }

    @Test public void lembretesEAgenda() {
        Object[][] l = {{"me lembre de tomar o remédio às 15h", 15, 0, -1, "tomar o remédio às 15h"}, {"Me lembra que tenho reunião amanhã às 9h30", 9, 30, 1, "tenho reunião amanhã às 9h30"},
                {"lembrar de ligar para a Ana em 20 minutos", -1, 1200, 0, "ligar para a Ana em 20 minutos"}, {"lembrete: pagar a conta sexta às 8h", 8, 0, 105, "pagar a conta sexta às 8h"},
                {"me lembre daqui a meia hora de sair", -1, 1800, 0, "daqui a meia hora de sair"}, {"me avise às 7h da noite", 19, 0, -1, "às 7h da noite"}};
        for (Object[] x : l) {
            Pedido q = p((String) x[0]);
            assertEquals((String) x[0], Tipo.LEMBRAR, q.tipo);
            assertEquals((String) x[0], x[1], q.a);
            assertEquals((String) x[0], x[2], q.b);
            assertEquals((String) x[0], x[3], q.dias);
            assertEquals(x[4], q.texto);
        }
        Object[][] h = {{"daqui a 1 hora e 20 minutos de sair", -1, 4800, 0}, {"em 1h30 de sair", -1, 5400, 0}, {"em 2 horas e meia", -1, 9000, 0}, {"em uma hora", -1, 3600, 0}, {"daqui a 2 dias às 9h", 9, 0, 2},
                {"de ir a uma reunião às 15h", 15, 0, -1}, {"de buscar as duas crianças às 17h", 17, 0, -1}, {"de pagar as 3 contas às 15h", 15, 0, -1}, {"de sair às dezoito horas", 18, 0, -1},
                {"de sair às dezenove", 19, 0, -1}, {"amanhã às 8 à noite", 20, 0, 1}, {"de sair à uma e meia da tarde", 13, 30, -1}, {"de sair às 8", 8, 0, -1}, {"às 8 de ligar", 8, 0, -1},
                {"de pagar a segunda via do boleto às 15h", 15, 0, -1}, {"da reunião segunda-feira às 9:15", 9, 15, 101}, {"da feira no domingo ao meio-dia", 12, 0, 107}, {"de sair às 9 e meia", 9, 30, -1},
                {"de sair às 10 horas e 15 minutos", 10, 15, -1}, {"de ver o jogo sábado às 21h", 21, 0, 106}};
        for (Object[] x : h) {
            Pedido q = p("me lembre " + x[0]);
            assertEquals(x[0] + " " + q.texto, Tipo.LEMBRAR, q.tipo);
            assertEquals((String) x[0], x[1], q.a);
            assertEquals((String) x[0], x[2], q.b);
            assertEquals((String) x[0], x[3], q.dias);
        }
        for (String x : new String[] {"daqui a 2 semanas de ligar", "daqui a 3 meses", "daqui a um mês", "daqui a 10 segundos", "de segunda a sexta às 8h", "dia primeiro às 8h", "dia vinte e cinco às 8h",
                "de 8 em 8 horas do remédio", "de sair às 8h ou às 9h", "de pagar as 3 contas", "de ir a uma festa", "todas as segundas às 8h"}) tipo(Tipo.FALTA, "me lembre " + x);
        tipo(Tipo.PERGUNTA, "lembra qual é a capital da França?", "lembra da nossa conversa?", "avise as meninas que cheguei");
        assertEquals(18, p("alarme às dezoito horas").a);
        tipo(Tipo.FALTA, "apagar o lembrete");
        assertEquals("", p("apagar lembretes").texto);
        tipo(Tipo.FALTA, "me lembre de comprar pão", "me lembre dia 25 às 8h de ligar", "me lembre todo dia às 8h do remédio", "me lembre do dentista 25/12 às 8h", "me lembre da prova semana que vem às 8h");
        tipo(Tipo.LEMBRETES_VER, "lembretes", "ver os lembretes", "meus lembretes");
        tipo(Tipo.LEMBRETES_APAGAR, "apagar o lembrete do remédio", "cancelar todos os lembretes");
        assertEquals("remedio", p("apagar o lembrete do remédio").texto);
        for (String x : new String[] {"avisa a Ana que o exame deu positivo", "manda pra Ana que estou no hospital", "responder a Ana no WhatsApp estou no hospital com a mamãe e não vou conseguir chegar hoje à noite",
                "Quantum, diz pra Ana que eu vou", "fala com a Ana", "lembrar da consulta", "escreve para o João que atrasei",
                "informa a Ana que eu estou doente", "preciso avisar a Ana que estou no hospital", "me ajuda a responder a Ana", "você consegue avisar o João que atrasei", "vou dizer pra Ana que terminei",
                "faz um pix de 50 reais para o João", "passa pra Ana que eu já saí", "deixa um recado pra Ana", "registra que tomei o remédio", "cancela a consulta de amanhã",
                "pede pra Ana comprar meu remédio", "você poderia avisar a Ana que estou no hospital", "será que você pode avisar a Ana que atrasei", "gostaria que você avisasse a Ana que atrasei",
                "faz uma transferência de 500 reais para o João", "fala que estou no hospital", "não posso esquecer de tomar o remédio", "tem que avisar a Ana", "bom dia, avisa a Ana", "e avisa a Ana",
                "me faz um favor, avisa a Ana", "agora, por favor, avisa a Ana", "explica pra minha mãe que terminei", "notifica a Ana que terminei", "conta uma novidade pra Ana: passei", "remarca a consulta", "diz uma coisa pra Ana: passei",
                "minha chefe quer que eu fale para a Ana que saí"}) assertTrue(x, Interprete.pareceAcao(x));
        for (String x : new String[] {"por que o céu é azul?", "o que é um buraco negro", "fale sobre a lua", "me explica a fotossíntese", "escreva um poema curto", "quem foi Machado de Assis", "quero saber como funciona um motor", "me ajuda a entender ondas", "traduz bom dia para inglês",
                "como eu aviso o banco que perdi o cartão", "estou com dúvida em física", "informações sobre a lua", "informática é o quê", "transferência de calor", "me explica para que serve um transistor",
                "o que é registro de imóvel", "conta uma história", "explica a lei de Ohm", "e na Lua?", "faz um resumo da segunda guerra", "me fala sobre a fotossíntese", "explica para mim o que é inércia", "deixa mais simples",
                "diz qual é a capital da França", "me fala uma coisa que eu não sei", "conta uma curiosidade que eu não sei", "escreve um texto para eu treinar leitura"}) assertTrue(x, !Interprete.pareceAcao(x));
        for (String x : new String[] {"quanto tenho de bateria", "como tá a bateria", "quanto de bateria eu tenho"}) tipo(Tipo.BATERIA, x);
        tipo(Tipo.HORA, "que horas são agora, por favor");
        tipo(Tipo.CONTA, "quanto é 15% de 200?", "quantos dias faltam para o Natal?");
        tipo(Tipo.MUSICA, "pausar a música", "pausa a música", "próxima música", "pula essa música", "música anterior", "continua a música", "toca uma música", "para a música");
        tipo(Tipo.TOCAR, "toca Legião Urbana", "toque músicas do Djavan");
        assertEquals("Legião Urbana", Interprete.entender("toca Legião Urbana").texto);
        tipo(Tipo.PERGUNTA, "tocar violão é difícil?", "toca no assunto da prova", "o que é música", "como tirar uma foto boa", "tela", "som", "o som se propaga no vácuo?");
        tipo(Tipo.CAMERA, "abre a câmera", "tira uma foto", "gravar um vídeo");
        tipo(Tipo.AJUSTES, "aumenta o brilho", "ligar o modo avião", "ajustes de som", "ativar a localização", "abrir as configurações de tela", "ligar o wi-fi");
        tipo(Tipo.VOLUME, "aumenta o som");
        tipo(Tipo.BATERIA, "bateria");

        tipo(Tipo.ESPACO, "quanto espaço eu tenho no celular");
        for (String x : new String[] {"tenho alguma notificação?", "tem mensagem nova", "quantas notificações eu tenho"}) tipo(Tipo.AVISOS_VER, x);
        tipo(Tipo.ALARME, "acorda eu às 7");
        tipo(Tipo.AVISOS_VER, "notificações do Quantum");
        tipo(Tipo.DIA, "Como está meu dia?", "como vai ser o meu dia hoje", "resumo do dia", "Quantum, me dê o resumo do meu dia", "meu dia", "resumir meu dia");
        tipo(Tipo.PERGUNTA, "como está o dia em Paris?", "como organizar meu dia?");
        tipo(Tipo.AGENDA_VER, "o que tenho hoje?", "agenda de amanhã", "minha agenda", "ver a agenda da semana", "o que eu tenho marcado amanhã", "meus compromissos de hoje", "o que tenho na agenda");
        assertEquals(1, p("agenda de amanhã").a);
        assertEquals(7, p("agenda da semana").b);
        tipo(Tipo.AGENDA, "agendar dentista amanhã às 15h", "agenda dentista amanhã às 15h");
        tipo(Tipo.PERGUNTA, "o que tem na salada caesar?", "o que tem", "o que é um lembrete?");
    }

    @Test public void quandoOLembreteToca() {
        java.time.ZonedDateTime quarta = java.time.ZonedDateTime.of(2026, 12, 23, 10, 0, 0, 0, java.time.ZoneId.of("America/Sao_Paulo"));
        String[][] c = {{"às 15h", "2026-12-23T15:00"}, {"às 9h", "2026-12-24T09:00"}, {"amanhã às 9h", "2026-12-24T09:00"}, {"sexta às 8h", "2026-12-25T08:00"},
                {"quarta às 8h", "2026-12-30T08:00"}, {"quarta às 11h", "2026-12-23T11:00"}, {"em 20 minutos", "2026-12-23T10:20"}, {"em 2 dias", "2026-12-25T10:00"}};
        for (String[] x : c) {
            assertEquals(x[0], x[1], java.time.Instant.ofEpochMilli(Lembretes.quando(p("me lembre de sair " + x[0]), quarta)).atZone(quarta.getZone()).toLocalDateTime().toString());
        }
        assertEquals(-1, Lembretes.quando(p("me lembre de sair hoje às 9h"), quarta));
    }

    @Test public void leituras() {
        tipo(Tipo.HORA, "Que horas são?", "que dia é hoje");
        tipo(Tipo.BATERIA, "bateria", "Como está a bateria?", "quanto tenho de bateria");
        tipo(Tipo.ESPACO, "espaço livre", "quanto espaço tenho", "armazenamento");
        tipo(Tipo.AJUDA, "ajuda", "", "O que você faz?");
    }

    @Test public void alarme() {
        Object[][] casos = {
            {"alarme às 7h30", 7, 30}, {"me acorda às 6", 6, 0}, {"Quantum, me acorde às 7 e meia", 7, 30},
            {"colocar alarme para as 18:45", 18, 45}, {"criar um alarme às 7 da noite", 19, 0},
            {"alarme 10h", 10, 0}, {"alarme às vinte e duas horas", 22, 0}, {"alarme às sete e quinze", 7, 15}, {"alarme às sete e vinte e cinco", 7, 25}, {"alarme 7 horas da noite", 19, 0}, {"alarme às 6h15 da tarde", 18, 15}, {"despertador às sete da manhã", 7, 0}, {"alarme ao meio-dia", 12, 0},
            {"alarme às 7:05 amanhã", 7, 5}, {"alarme às 12 da noite", 0, 0}, {"alarme para as 5 horas e 20", 5, 20}};
        for (Object[] c : casos) {
            Pedido r = p((String) c[0]);
            assertEquals((String) c[0], Tipo.ALARME, r.tipo);
            assertArrayEquals((String) c[0], new int[] {(int) c[1], (int) c[2]}, new int[] {r.a, r.b});
        }
        tipo(Tipo.FALTA, "criar alarme", "alarme às 27h", "alarme às 7:80");
    }

    @Test public void timer() {
        assertEquals(600, p("timer de 10 minutos").a);
        assertEquals(5400, p("temporizador de 1 hora e 30 minutos").a);
        assertEquals(5400, p("timer de uma hora e meia").a);
        assertEquals(1800, p("timer de meia hora").a);
        assertEquals(1500, p("timer de vinte e cinco minutos").a);
        assertEquals(300, p("cronometre cinco minutos").a);
        tipo(Tipo.FALTA, "timer", "timer de 90 horas");
    }

    @Test public void lanternaNaoViraTelefonema() {
        assertEquals(1, p("ligar a lanterna").a);
        assertEquals(0, p("desligue a lanterna").a);
        tipo(Tipo.LANTERNA, "liga a lanterna", "acender lanterna", "apaga a lanterna");
        tipo(Tipo.LIGAR, "ligar para a mãe", "liga pro João");
        assertEquals("190", p("ligue para 190").texto);
        assertEquals("11987654321", p("ligar para 11 98765-4321").texto);
        assertEquals("", p("ligar para Maria").texto);
    }

    @Test public void textosMantemAcentos() {
        assertEquals("já chego aí", p("mandar mensagem dizendo já chego aí").texto);
        assertEquals("chego já", p("envia um zap: chego já").texto);
        assertEquals("Praça da Sé", p("rota para Praça da Sé").texto);
        assertEquals("previsão do tempo", p("pesquisar previsão do tempo").texto);
        tipo(Tipo.FALTA, "mandar mensagem para Ana");
    }

    @Test public void agenda() {
        Pedido r = p("agendar dentista amanhã às 15h");
        assertEquals(Tipo.AGENDA, r.tipo);
        assertEquals("dentista amanhã às 15h", r.texto);
        assertArrayEquals(new int[] {15, 0, 1}, new int[] {r.a, r.b, r.dias});
        assertEquals(2, p("marcar reunião depois de amanhã às 9h").dias);
        assertEquals(-1, p("marcar almoço com Ana").a);
    }

    @Test public void abrir() {
        assertEquals("WhatsApp", p("abrir o WhatsApp").texto);
        assertEquals("Spotify", p("Quantum, abre o app do Spotify.").texto);
        assertEquals("internet", p("abrir Wi-Fi").texto);
        assertEquals("bluetooth", p("ligar o bluetooth").texto);
        assertEquals("internet", p("desligar wi-fi").texto);
        assertEquals("geral", p("abrir configurações").texto);
    }

    @Test public void avisos() {
        tipo(Tipo.AVISOS_VER, "notificações", "ver as notificações", "mostre minhas notificações", "Ver as notificações", "mostrar notificações novas", "o que chegou?", "quais são as notificações", "ler notificações do WhatsApp");
        tipo(Tipo.AVISOS_RESUMIR, "resuma as notificações", "resumir minhas notificações do Gmail");
        tipo(Tipo.AVISOS_ABRIR, "abrir a notificação do WhatsApp", "abre a última notificação do Gmail");
        tipo(Tipo.AVISOS_LIMPAR, "limpar as notificações", "apague todas as notificações");
        assertEquals("whatsapp", p("abrir a notificação do WhatsApp").texto);
        String[][] r = {{"responder a Mari: Chego às 8, tá?", "Mari", "Chego às 8, tá?"}, {"Responda ao João no WhatsApp dizendo que já vou", "João no WhatsApp", "já vou"},
                {"responder para a Ana, dizendo: oi", "Ana", "oi"}, {"responder a Ana dizendo que horas você vem", "Ana", "que horas você vem"}, {"responder a Ana: falando nisso, vou sair", "Ana", "falando nisso, vou sair"}, {"responder a Ana, chego 8:30 e volto", "Ana", "chego 8:30 e volto"}, {"responda a mensagem da Bia que estou indo", "Bia", "estou indo"},
                {"quantum, responder no grupo Trio Parada Dura: oss", "Trio Parada Dura", "oss"}};
        for (String[] x : r) {
            Pedido q = p(x[0]);
            assertEquals(x[0], Tipo.RESPONDER, q.tipo);
            assertEquals(x[0], x[0].contains("grupo") ? 1 : 0, q.a);
            assertEquals(x[0], x[1], q.quem);
            assertEquals(x[0], x[2], q.texto);
        }
        tipo(Tipo.FALTA, "responder a Mari", "responder a Ana, João e Pedro: já chego", "responder a Mari: " + "a".repeat(1001));
        tipo(Tipo.PERGUNTA, "responda a pergunta: qual a capital da França?", "responda o que é fotossíntese", "Responda o que é um buraco negro, em uma frase", "responda a estas perguntas: 1 e 2", "responda a uma pergunta: por quê?", "responda para mim: quanto é 2 mais 2", "responda em uma frase: o que é átomo?", "como responder a uma crítica?");
        tipo(Tipo.ESTUDAR, "estudar", "quero estudar", "Abrir a Universidade", "continuar meus estudos", "vamos estudar agora", "abrir a trilha");
        tipo(Tipo.PERGUNTA, "como estudar melhor?", "o que é uma universidade?");
        tipo(Tipo.PERGUNTA, "como desativar notificações no Android?", "o que são notificações push");
        assertEquals("Token [código escondido]", Aviso.semCodigo("Token 1234"));
        assertEquals("G-", Aviso.semCodigo("G-"));
        assertEquals("[código escondido] é seu código de verificação", Aviso.semCodigo("G-482 913 é seu código de verificação"));
        assertEquals("Use [código escondido] para entrar", Aviso.semCodigo("Use 482913 para entrar"));
        assertEquals("Seu código é [código escondido]", Aviso.semCodigo("Seu código é A7K9Q2"));
        assertEquals("", p("ver as notificações do celular").texto);
        assertEquals(1, p("limpar a última notificação").a);
        assertEquals("Pedido 48291 saiu", Aviso.semCodigo("Pedido 48291 saiu"));
    }

    @Test public void restoViraPergunta() {
        tipo(Tipo.PERGUNTA, "por que o céu é azul?", "como funciona um alarme de incêndio", "explique o que é bateria de lítio",
                "o que é uma rota comercial", "ligar os pontos significa o quê", "me conte uma história");
        assertEquals("Por que o céu é azul?", p(" Por que o céu é azul? ").texto);
    }

    @Test public void escolheOApp() {
        List<String> nomes = List.of("WhatsApp Business", "WhatsApp", "Google Maps", "Câmera", "YouTube Music", "YouTube");
        assertEquals(1, Interprete.melhorApp("whatsapp", nomes));
        assertEquals(1, Interprete.melhorApp("whats app", nomes));
        assertEquals(2, Interprete.melhorApp("maps", nomes));
        assertEquals(3, Interprete.melhorApp("camera", nomes));
        assertEquals(5, Interprete.melhorApp("you", nomes));
        assertEquals(-1, Interprete.melhorApp("banco", nomes));
        assertEquals(-1, Interprete.melhorApp("!", nomes));
    }
    @org.junit.Test public void chamadaEPermissoes() {
        org.junit.Assert.assertTrue(Interprete.desligarChamada("Desligar o modo de chamada por voz"));
        org.junit.Assert.assertTrue(Interprete.desligarChamada("Quantum, desative a chamada por voz"));
        org.junit.Assert.assertFalse(Interprete.desligarChamada("não desligue a chamada por voz"));
        org.junit.Assert.assertFalse(Interprete.desligarChamada("desligue a chamada por voz e abra X"));
        org.junit.Assert.assertTrue(Interprete.todosOsApps("liberar o acesso a todos os apps"));
    }
}
