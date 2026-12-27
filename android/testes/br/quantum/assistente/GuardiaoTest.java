package br.quantum.assistente;

import static org.junit.Assert.assertArrayEquals;
import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;
import static org.robolectric.Shadows.shadowOf;

import android.app.NotificationManager;
import android.content.Intent;
import android.view.View;
import android.view.ViewGroup;
import android.widget.TextView;
import java.nio.charset.StandardCharsets;
import java.security.KeyPair;
import java.security.KeyPairGenerator;
import java.security.SecureRandom;
import java.security.spec.MGF1ParameterSpec;
import java.util.concurrent.TimeUnit;
import javax.crypto.Cipher;
import javax.crypto.spec.GCMParameterSpec;
import javax.crypto.spec.OAEPParameterSpec;
import javax.crypto.spec.PSource;
import javax.crypto.spec.SecretKeySpec;
import org.json.JSONException;
import org.json.JSONObject;
import org.junit.After;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.RuntimeEnvironment;
import org.robolectric.android.controller.ActivityController;
import org.robolectric.annotation.Config;
import org.robolectric.annotation.GraphicsMode;

@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34, qualifiers = "pt-rBR-w390dp-h844dp-xhdpi")
@GraphicsMode(GraphicsMode.Mode.NATIVE)
public class GuardiaoTest {
    private static final String N = "0123456789abcdef0123456789abcdef";

    private static String corpo(int passos, String texto) {
        return "{\"v\":\"qa/1\",\"n\":\"" + N + "\",\"ate\":1220,\"passos\":" + passos + ",\"rotulo\":\"Autorizar\",\"texto\":" + JSONObject.quote(texto) + "}";
    }

    private static Guardiao.PedidoDoPc pedido(int passos, String texto) {
        try {
            return Guardiao.PedidoDoPc.ler(corpo(passos, texto), N);
        } catch (JSONException e) {
            throw new AssertionError(e);
        }
    }

    @After public void limpar() {
        VigiaGuardiao.avisarTela(null);
        VigiaGuardiao.esquecer(RuntimeEnvironment.getApplication(), null);
    }

    @Test public void leSoOFormatoExatoEAssinaOTextoRecebido() {
        Guardiao.PedidoDoPc p = pedido(2, "Ler a página é");
        assertEquals("Ler a página é", p.texto);
        assertArrayEquals(("quantum-guardiao/autorizar/1\n" + corpo(2, "Ler a página é")).getBytes(StandardCharsets.UTF_8), p.paraAssinar());
        String bom = corpo(1, "x");
        for (String ruim : new String[] {bom.replace("qa/1", "qa/2"), bom.replace("\"passos\":1", "\"passos\":3"), bom.replace("}", ",\"escondido\":\"apaga tudo\"}"),
                bom.replace("\"texto\":\"x\"", "\"texto\":\" \""), bom.replace(N, N.replace('0', '1')), "[]", ""}) {
            try {
                Guardiao.PedidoDoPc.ler(ruim, N);
            } catch (JSONException e) {
                continue;
            }
            throw new AssertionError(ruim);
        }
    }

    @Test public void vozSoRecusaOuAbreADigital() {
        for (String t : new String[] {"não", "Não autorizo", "pare", "acho que não", "cancela isso", "recusar", "sim não", "para", "de jeito nenhum não"}) assertTrue(t, Guardiao.recusa(t));
        for (String t : new String[] {"sim", "Pode fazer.", "autorizo", "a digital"}) {
            assertFalse(t, Guardiao.recusa(t));
            assertTrue(t, Guardiao.querAutorizar(t));
        }
        for (String t : new String[] {"sim, mas não", "simples", "o que é isso aí", ""}) assertFalse(t, Guardiao.querAutorizar(t));
        assertTrue(Guardiao.querOuvirDeNovo("repete por favor"));
    }

    @Test public void leituraEscondeCodigoECortaTextoLongo() {
        String t = Guardiao.paraFalar(pedido(2, "=== Pedido ===\nsenha: abc123 em https://exemplo.com/a?b=c " + "0123456789abcdef".repeat(4)));
        assertTrue(t, t.startsWith("Atenção."));
        assertFalse(t, t.contains("abc123") || t.contains("0123456789abcdef") || t.contains("==="));
        assertTrue(t, t.contains("exemplo.com") && t.contains("digital"));
        assertTrue(Guardiao.paraFalar(pedido(1, "palavra ".repeat(300))).contains("O resto está na tela"));
    }

    /** O mesmo valor sai de cadastrar-celular-guardiao.ps1 e de tests/test_022i_celular.py. */
    @Test public void codigoDoCadastro() {
        assertEquals("a933 9da7 918f d56f ff72", Guardiao.codigo("AAA", "BBB"));
    }

    @Test public void abreOEnvelopeDoPc() throws Exception {
        KeyPairGenerator g = KeyPairGenerator.getInstance("RSA");
        g.initialize(2048);
        KeyPair par = g.generateKeyPair();
        byte[] chave = new byte[32];
        byte[] iv = new byte[12];
        new SecureRandom().nextBytes(chave);
        new SecureRandom().nextBytes(iv);
        Cipher rsa = Cipher.getInstance("RSA/ECB/OAEPWithSHA-256AndMGF1Padding");
        rsa.init(Cipher.ENCRYPT_MODE, par.getPublic(), new OAEPParameterSpec("SHA-256", "MGF1", MGF1ParameterSpec.SHA1, PSource.PSpecified.DEFAULT));
        Cipher aes = Cipher.getInstance("AES/GCM/NoPadding");
        aes.init(Cipher.ENCRYPT_MODE, new SecretKeySpec(chave, "AES"), new GCMParameterSpec(128, iv));
        aes.updateAAD("qe/1".getBytes(StandardCharsets.US_ASCII));
        byte[] c = aes.doFinal("olá".getBytes(StandardCharsets.UTF_8));
        JSONObject d = new JSONObject().put("f", "qe/1").put("k", Protocolo.b64url(rsa.doFinal(chave))).put("iv", Protocolo.b64url(iv)).put("c", Protocolo.b64url(c));
        assertEquals("olá", Guardiao.abrir(d, par.getPrivate()));
        c[0] ^= 1;
        d.put("c", Protocolo.b64url(c));
        try {
            Guardiao.abrir(d, par.getPrivate());
        } catch (java.security.GeneralSecurityException e) {
            return;
        }
        throw new AssertionError("aceitou texto trocado");
    }

    // ---------------------------------------------------------------- aviso e tela

    private static String tudo(View v) {
        if (v instanceof TextView) return ((TextView) v).getText() + (v.isEnabled() ? "" : " (parado)") + "\n";
        StringBuilder s = new StringBuilder();
        if (v instanceof ViewGroup) for (int i = 0; i < ((ViewGroup) v).getChildCount(); i++) s.append(tudo(((ViewGroup) v).getChildAt(i)));
        return s.toString();
    }

    private static String naTela(TelaGuardiao t) { return tudo(t.findViewById(android.R.id.content)); }

    private static void tocar(View v, String rotulo) { assertTrue(rotulo, tocarSe(v, rotulo)); }

    private static boolean tocarSe(View v, String rotulo) {
        if (v instanceof TextView && v.isClickable() && ((TextView) v).getText().toString().startsWith(rotulo)) return v.isEnabled() && v.performClick();
        if (v instanceof ViewGroup) for (int i = 0; i < ((ViewGroup) v).getChildCount(); i++) if (tocarSe(((ViewGroup) v).getChildAt(i), rotulo)) return true;
        return false;
    }

    private static void passar(long ms) {
        org.robolectric.shadows.ShadowLooper.idleMainLooper(ms, TimeUnit.MILLISECONDS);
    }

    @Test public void avisoApareceSemConteudoEAbreATela() {
        VigiaGuardiao.chegou(RuntimeEnvironment.getApplication(), pedido(1, "Ler segredo.txt"));
        NotificationManager n = RuntimeEnvironment.getApplication().getSystemService(NotificationManager.class);
        assertEquals(1, shadowOf(n).size());
        android.app.Notification a = shadowOf(n).getAllNotifications().get(0);
        assertFalse(a.extras.toString().contains("segredo"));
        assertEquals(NotificationManager.IMPORTANCE_HIGH, n.getNotificationChannel(a.getChannelId()).getImportance());
        assertEquals(TelaGuardiao.class.getName(), shadowOf(a.contentIntent).getSavedIntent().getComponent().getClassName());
        assertEquals(Guardiao.VALIDADE_MS, a.getTimeoutAfter());
    }

    @Test public void digitalSoDepoisDeVerETempo() {
        VigiaGuardiao.chegou(RuntimeEnvironment.getApplication(), pedido(1, "Ler a página exemplo"));
        ActivityController<TelaGuardiao> c = Robolectric.buildActivity(TelaGuardiao.class).setup();
        String t = naTela(c.get());
        assertTrue(t, t.contains("Ler a página exemplo") && t.contains("Recusar"));
        assertTrue(t, t.contains("(parado)"));
        passar(TelaGuardiao.ESPERA_MS + 700);
        t = naTela(c.get());
        assertTrue(t, t.contains("Autorizar com a digital\n"));
        c.pause().stop().destroy();
    }

    @Test public void textoLongoExigeDescer() {
        VigiaGuardiao.chegou(RuntimeEnvironment.getApplication(), pedido(1, "linha\n".repeat(200)));
        ActivityController<TelaGuardiao> c = Robolectric.buildActivity(TelaGuardiao.class).setup();
        passar(5000);
        assertTrue(naTela(c.get()), naTela(c.get()).contains("Desça até o fim do texto (parado)"));
        c.pause().stop().destroy();
    }

    @Test public void pedidoNovoComATelaAbertaComecaDoZero() throws JSONException {
        VigiaGuardiao.chegou(RuntimeEnvironment.getApplication(), pedido(1, "Curto"));
        ActivityController<TelaGuardiao> c = Robolectric.buildActivity(TelaGuardiao.class).setup();
        passar(3000);
        assertTrue(naTela(c.get()).contains("Autorizar com a digital\n"));
        String outro = N.replace('0', 'f');
        VigiaGuardiao.chegou(c.get(), Guardiao.PedidoDoPc.ler(corpo(1, "linha\n".repeat(200)).replace(N, outro), outro));
        passar(3000);
        assertTrue(naTela(c.get()), naTela(c.get()).contains("Desça até o fim do texto (parado)"));
        assertEquals("sem aviso por cima da própria tela", 1, shadowOf(RuntimeEnvironment.getApplication().getSystemService(NotificationManager.class)).size());
        c.pause().stop().destroy();
    }

    @Test public void servicoRecusadoPeloAndroidNaoDerrubaOApp() {
        android.content.Context c = new android.content.ContextWrapper(RuntimeEnvironment.getApplication()) {
            @Override public android.content.ComponentName startForegroundService(Intent i) { throw new IllegalStateException("não agora"); }
        };
        assertFalse(VigiaGuardiao.ligar(c));
        VigiaGuardiao.conferir(c);
        VigiaGuardiao.desligar(c);
        assertFalse(VigiaGuardiao.ligada(c));
    }

    @Test public void semReversoTemDoisPassos() {
        VigiaGuardiao.chegou(RuntimeEnvironment.getApplication(), pedido(2, "Enviar"));
        ActivityController<TelaGuardiao> c = Robolectric.buildActivity(TelaGuardiao.class).setup();
        passar(TelaGuardiao.ESPERA_MS + 700);
        tocar(c.get().findViewById(android.R.id.content), "Autorizar (1 de 2)");
        assertTrue(naTela(c.get()), naTela(c.get()).contains("com a digital (2 de 2) (parado)"));
        c.pause().stop().destroy();
    }

    @Test public void pedidoVencidoSomeDaTela() {
        VigiaGuardiao.chegou(RuntimeEnvironment.getApplication(), pedido(1, "Ler"));
        assertNotNull(VigiaGuardiao.atual());
        ActivityController<TelaGuardiao> c = Robolectric.buildActivity(TelaGuardiao.class).setup();
        passar(Guardiao.VALIDADE_MS + 1000);
        assertNull(VigiaGuardiao.atual());
        assertTrue(naTela(c.get()), naTela(c.get()).contains("Nenhum pedido aberto"));
        c.pause().stop().destroy();
    }

    @Test public void cadastroExigeAPonteLigada() {
        ActivityController<TelaGuardiao> c = Robolectric.buildActivity(TelaGuardiao.class, new Intent(TelaGuardiao.CONFIGURAR)).setup();
        tocar(c.get().findViewById(android.R.id.content), "Ligar e cadastrar");
        assertTrue(naTela(c.get()), naTela(c.get()).contains("ligue a IA"));
        assertFalse(VigiaGuardiao.ligada(c.get()));
        c.pause().stop().destroy();
    }
}
