package br.quantum.assistente;

import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;

import java.math.BigInteger;
import java.nio.charset.StandardCharsets;
import java.security.KeyPair;
import java.security.KeyPairGenerator;
import java.security.Signature;
import java.security.interfaces.ECPublicKey;
import java.security.spec.ECGenParameterSpec;
import org.junit.Test;

public class ProtocoloTest {
    @Test public void assinaturaCruaValeParaAChave() throws Exception {
        KeyPairGenerator g = KeyPairGenerator.getInstance("EC");
        g.initialize(new ECGenParameterSpec("secp256r1"));
        // Muitas voltas: o DER muda de tamanho quando r ou s começa com zero.
        for (int i = 0; i < 600; i++) {
            KeyPair k = g.generateKeyPair();
            byte[] msg = Protocolo.textoAssinado("POST", "/v1/conversa", "1", "n", "ç" + i).getBytes(StandardCharsets.UTF_8);
            Signature s = Signature.getInstance("SHA256withECDSA");
            s.initSign(k.getPrivate());
            s.update(msg);
            byte[] crua = Protocolo.derParaCrua(s.sign());
            assertEquals(64, crua.length);
            Signature v = Signature.getInstance("SHA256withECDSAinP1363Format");
            v.initVerify(k.getPublic());
            v.update(msg);
            assertTrue(v.verify(crua));
            ECPublicKey p = (ECPublicKey) k.getPublic();
            byte[] publica = Protocolo.publicaCrua(p.getW().getAffineX(), p.getW().getAffineY());
            assertEquals(65, publica.length);
            assertEquals(87, Protocolo.b64url(publica).length());
            assertEquals(p.getW().getAffineX(), new BigInteger(1, java.util.Arrays.copyOfRange(publica, 1, 33)));
        }
    }

    @Test public void textoIgualAoDaPonte() {
        assertEquals("qp2\nGET\n/v1/estado\n123\nabc\ne3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
                Protocolo.textoAssinado("GET", "/v1/estado", "123", "abc", ""));
    }

    @Test public void endereco() {
        assertEquals("https://ponte-q.x.workers.dev", Protocolo.enderecoValido(" https://Ponte-q.x.workers.dev/ "));
        for (String ruim : new String[] {"", "http://a.workers.dev", "https://127.0.0.1", "https://localhost", "https://u:s@a.dev",
                "https://a.dev:8443", "https://a.dev/x", "https://a.dev/?q=1", "https://[::1]", "ponte"}) {
            assertNull(ruim, Protocolo.enderecoValido(ruim));
        }
    }

    @Test public void privacidade() {
        for (String ruim : new String[] {"meu e-mail é a.b@c.com", "CPF 123.456.789-09", "liga 11 98765-4321", "minha senha é azul123",
                "cartão 4111 1111 1111 1111", "use gsk_abcdefgh1234",
                "minha senha do banco é 4321", "a senha é gira@sol", "Seu código do WhatsApp: 123-456", "código de verificação 884213", "o PIN 4321",
                "ligue para (11) 9 8765-4321", "ligue 98765–4321", "cpf 123 456 789 09", "cpf １２３.456.789-09", "cartão 4111.1111.1111.1111", "cpf 123.456.789.09", "ligue 11.98765.4321", "senha do cofre 4321"}) {
            assertNotNull(ruim, Privacidade.motivoBloqueio(ruim));
        }
        for (String bom : new String[] {"quanto é 1234 vezes 5678?", "o que aconteceu em 1889?", "como criar uma senha forte?", "o PIB em 2025", "como criar senha eficiente?", "o que é um token econômico",
                "o que faz uma senha ser segura em 2026?", "o Código Penal de 1940 ainda vale?", "o que houve entre 1914-1918 e 1939-1945?", "faça um código python que some 1000 números",
                "a população passou de 203 080 756 pessoas?", "a luz anda a 299792458 m/s?", "quanto é 1.000.000.000.000 dividido por 12?", "o que é o IP 192.168.100.20?", "latitude -23.55052000",
                "o que é um token ERC-20?", "a senha deve ter: 8 caracteres?", "a senha do banco em 2026"}) {
            assertNull(bom, Privacidade.motivoBloqueio(bom));
        }
    }

    @Test public void codigoFaladoNaoSaiNemVaiParaOTreino() {
        for (String ruim : new String[] {"884213 é sua confirmação", "Meu CVV é 123", "o cvv do cartão é 1 2 3", "123 é o CVV", "o código atrás do cartão é 123", "minha senha é um dois três quatro", "meu CVV é um dois três",
                "4321 é minha senha", "1990 é a minha senha", "seu código de verificação chegou 884 213", "use 884213 para entrar", "não compartilhe 884213 com ninguém", "4821 confirmação do banco", "Meu CVV é cento e vinte e três", "2047 é sua confirmação"}) {
            assertNotNull(ruim, Privacidade.motivoBloqueio(ruim));
            assertFalse(ruim, Pedidos.serve(Pedido.de(Pedido.Tipo.PERGUNTA, ruim), ruim));
        }
        for (String bom : new String[] {"o que é CVV?", "o telefone do CVV é 188", "CVV 188 funciona 24 horas?", "o CVV atende no cento e oitenta e oito?", "o que é o código P0420 do carro?", "o que é um código de confirmação?", "quais os três tipos de senha que existem?", "por que o CVV tem 3 dígitos?", "o Código Civil de 2002 mudou o quê?", "me dê um exemplo de viés de confirmação em 2020",
                "quanto é 12345 dividido por 5?", "quem foi confirmado como presidente em 1994?"}) assertNull(bom, Privacidade.motivoBloqueio(bom));
    }

    @Test public void recadoComInterrogacaoNaoViraPergunta() {
        for (String f : new String[] {"No WhatsApp, digite você já chegou?", "abra o WhatsApp e escreva você já chegou?", "digite você já chegou no WhatsApp?"}) {
            Pedido p = Interprete.entender(f);
            assertEquals(f, Pedido.Tipo.MEXER, p.tipo);
            assertEquals(f, "você já chegou?", Mexer.passos(p.texto).get(0).texto);
            assertFalse(f, Pedidos.serve(p, f));
        }
        for (String f : new String[] {"no YouTube, toque em Inscrever-se?", "no Spotify pesquise Legião Urbana?", "clique em Buscar no Spotify?"}) {
            Pedido p = Interprete.entender(f);
            assertEquals(f, Pedido.Tipo.FALTA, p.tipo);
            assertFalse(f, Pedidos.serve(p, f));
        }
        assertEquals(Pedido.Tipo.MEXER, Interprete.entender("Escreva você já chegou no WhatsApp?").tipo);
        for (String f : new String[] {"Escreva no WhatsApp você já chegou", "No WhatsApp, manda você já chegou?", "no Bloco, digite oi tudo bem?", "digite você já chegou?", "agora digita oi tudo bem?"}) assertTrue(f, Interprete.pareceAcao(f));
        for (String f : new String[] {"no Brasil chove muito?", "o que é clique em marketing?", "como digitar mais rápido no WhatsApp?", "no YouTube tem aula de física?", "Na Bahia, volta a chover amanhã?", "No português, quem escreve mexer com x?", "digital influencer ganha quanto?"}) assertEquals(f, Pedido.Tipo.PERGUNTA, Interprete.entender(f).tipo);
    }

    @Test public void cvvNaTelaSaiEFraseEnormeNaoTrava() {
        assertFalse(TextoDaTela.limitar("", "Cartão final 10\nCVV: 123").texto.contains("123"));
        assertTrue(TextoDaTela.limitar("", "Ligue para o CVV: 188").texto.contains("188"));
        long antes = System.nanoTime();
        for (String x : new String[] {"um ", "1 ", "senha ", "cvv ", "código de ", "no a, ", "digite ", "abra a e "}) {
            String t = x.repeat(6000 / x.length());
            Privacidade.motivoBloqueio(t);
            Interprete.pareceAcao(t);
            Mexer.duvida(t + "?");
        }
        assertTrue(System.nanoTime() - antes < 10_000_000_000L);
    }

    @Test public void telaEscondeCodigosMesmoEmLinhasSeparadas() {
        String t = TextoDaTela.montar("x", java.util.List.of("Seu código do WhatsApp: 123-456", "Digite o código", "884213", "senha do banco é 4321", "(11) 9 8765-4321")).texto;
        for (String x : new String[] {"123-456", "884213", "4321", "8765"}) assertFalse(t, t.contains(x));
        for (String x : new String[] {"Token: 123 456", "código de verificação: 123 456", "Código de verificação: não compartilhe. 884213", "Use 884213 para entrar no Google",
                "884213 é sua confirmação", "Não compartilhe: 884213", "Senha do Wi-Fi\nazul2024", "senha do wifi azul2024", "8\n8\n4\n2\n1\n3"}) {
            String r = TextoDaTela.limitar("", x).texto;
            assertFalse(r, r.matches("(?s).*\\d.*"));
        }
        for (String bom : new String[] {"O Código Penal de 1940 e a Copa de 1958", "Código Florestal de 2012", "10² = 100, ½ de 5 × 10³, 1º lugar", "[código escondido]\n• Ana: sala 1204"}) {
            assertEquals(bom, TextoDaTela.limitar("", bom).texto);
        }
        assertNull("código que não é segredo pode ser guardado", Privacidade.motivoParaNaoGuardar("o código do cliente da Vivo é 884213"));
        assertTrue(new Aviso("0|br.com.bb.android|1|null|10", "BB", "Olá", "Novidade", true, 1).reservado());
        assertTrue(new Aviso("0|com.x|1|null|10", "Loja", "Olá", "Sua fatura fechou", true, 1).reservado());
        assertFalse(new Aviso("0|com.whatsapp|1|null|10", "WhatsApp", "Ana", "Chego às 8", true, 1).reservado());
        long antes = System.nanoTime();
        for (String x : new String[] {"a", "1", "1 ", "senha ", "código a ", "a.", "1\n"}) TextoDaTela.limitar("", x.repeat(6000 / x.length()));
        assertTrue("texto enorme não trava a tela", System.nanoTime() - antes < 5_000_000_000L);
        for (String p : new String[] {"com.nu.production", "com.itau", "br.com.bb.android", "com.google.android.apps.authenticator2"}) assertTrue(p, Privacidade.appReservado(p));
        for (String p : new String[] {"com.whatsapp", "com.android.chrome", "com.google.android.gm"}) assertFalse(p, Privacidade.appReservado(p));
    }

    @Test public void textoDaTela() {
        TextoDaTela t = TextoDaTela.montar("x", java.util.List.of(" Oi\n tudo ", "Oi tudo", "", "ana@b.com, 11 98765-4321", "CPF 123.456.789-09"));
        assertEquals("Oi tudo\n[removido], [removido]\nCPF [removido]", t.texto);
        assertNull(TextoDaTela.montar("x", java.util.List.of(" ", "\n")));
        TextoDaTela longo = TextoDaTela.montar("x", java.util.List.of("palavra ".repeat(1000)));
        assertTrue(longo.cortado);
        assertEquals(TextoDaTela.MAX, longo.texto.length());
        assertEquals("[removido] ok", TextoDaTela.limitar("", "ana\u200b@b.com o\u202ek").texto);
        long t0 = System.nanoTime();
        assertTrue(TextoDaTela.limitar("", "a".repeat(2_000_000)).cortado);
        assertTrue(System.nanoTime() - t0 < 2_000_000_000L);
        String fim = "x ".repeat(2995) + "11 98765-4321";
        assertTrue(!TextoDaTela.limitar("", fim).texto.contains("9876"));
        TextoDaTela.deixar(t);
        assertEquals(t, TextoDaTela.pegar());
        assertNull(TextoDaTela.pegar());
    }

    @Test public void conversaRespeitaOsLimites() {
        Conversa c = new Conversa();
        for (int i = 0; i < 20; i++) c.guardar("p" + i, "r" + i);
        assertEquals(11, c.para("x").size());
        assertEquals("p15", c.para("x").get(0).texto);
        Conversa longa = new Conversa();
        for (int i = 0; i < 5; i++) longa.guardar("a".repeat(1000), "b".repeat(5000));
        int total = 0;
        for (Conversa.Mensagem m : longa.para("c".repeat(1500))) {
            assertTrue(m.texto.length() <= Conversa.MAX_TEXTO);
            total += m.texto.length();
        }
        assertTrue(total <= Conversa.MAX_TOTAL);
        assertEquals("x", longa.para("x").get(longa.para("x").size() - 1).texto);
    }
}
