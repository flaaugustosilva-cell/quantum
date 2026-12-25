package br.quantum.assistente;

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
                "cartão 4111 1111 1111 1111", "use gsk_abcdefgh1234"}) {
            assertNotNull(ruim, Privacidade.motivoBloqueio(ruim));
        }
        for (String bom : new String[] {"quanto é 1234 vezes 5678?", "o que aconteceu em 1889?", "como criar uma senha forte?", "o PIB em 2025", "como criar senha eficiente?", "o que é um token econômico"}) {
            assertNull(bom, Privacidade.motivoBloqueio(bom));
        }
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
