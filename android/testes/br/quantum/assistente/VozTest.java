package br.quantum.assistente;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;
import static org.robolectric.Shadows.shadowOf;

import android.app.Application;
import android.app.KeyguardManager;
import android.app.Notification;
import android.content.ComponentName;
import android.content.Intent;
import android.media.AudioManager;
import android.provider.Settings;
import android.view.View;
import android.widget.TextView;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.After;
import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.RuntimeEnvironment;
import org.robolectric.android.controller.ServiceController;
import org.robolectric.annotation.Config;
import org.robolectric.shadows.ShadowLooper;

@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34, qualifiers = "pt-rBR-w390dp-h844dp-xhdpi")
public class VozTest {
    private final Application c = RuntimeEnvironment.getApplication();
    private final AtomicInteger pedacos = new AtomicInteger();
    private volatile boolean dita;
    private volatile boolean solto;
    private ServiceController<VigiaVoz> servico;

    @Before public void preparar() {
        VigiaVoz.pegarChamado();
        VigiaVoz.pegarPedido();
        VigiaVoz.usar(false);
        VigiaVoz.fabrica = x -> new Palavra() {
            @Override public boolean ouviu(short[] som, int n) {
                pedacos.incrementAndGet();
                boolean r = dita;
                dita = false;
                return r;
            }
            @Override public void soltar() { solto = true; }
        };
        shadowOf(c).grantPermissions(android.Manifest.permission.RECORD_AUDIO, android.Manifest.permission.POST_NOTIFICATIONS);
        Settings.Secure.putString(c.getContentResolver(), "voice_interaction_service", new ComponentName(c, ServicoAssistente.class).flattenToString());
    }

    @After public void parar() throws Exception {
        if (servico != null) servico.destroy();
        for (int i = 0; servico != null && !solto && i < 100; i++) Thread.sleep(20);
        VigiaVoz.fabrica = Palavra::doAparelho;
    }

    private VigiaVoz comecar() {
        VigiaVoz.ajustes(c).edit().putBoolean("ligada", true).apply();
        servico = Robolectric.buildService(VigiaVoz.class).create().startCommand(0, 1);
        return servico.get();
    }

    private void esperar(int mais) throws Exception {
        int alvo = pedacos.get() + mais;
        for (int i = 0; i < 200 && pedacos.get() < alvo; i++) Thread.sleep(10);
        assertTrue("ouvindo", pedacos.get() >= alvo);
    }

    private Intent chamar() throws Exception {
        esperar(1);
        dita = true;
        Intent i = null;
        for (int n = 0; n < 200 && i == null; n++) {
            Thread.sleep(10);
            ShadowLooper.idleMainLooper();
            i = shadowOf(c).getNextStartedActivity();
        }
        return i;
    }

    @Test public void vemDesligadoESoLigaComoAssistenteEComOsAvisos() {
        assertFalse(VigiaVoz.ligada(c));
        assertFalse(VigiaVoz.conferir(c));
        assertNull(shadowOf(c).getNextStartedService());
        assertTrue(VigiaVoz.ligar(c, false));
        assertEquals(VigiaVoz.class.getName(), shadowOf(c).getNextStartedService().getComponent().getClassName());
        shadowOf(c.getSystemService(android.app.NotificationManager.class)).setNotificationsEnabled(false);
        assertFalse("sem poder mostrar o aviso, não ouve", VigiaVoz.conferir(c));
        shadowOf(c.getSystemService(android.app.NotificationManager.class)).setNotificationsEnabled(true);
        shadowOf(c).denyPermissions(android.Manifest.permission.RECORD_AUDIO);
        assertFalse(VigiaVoz.conferir(c));
        shadowOf(c).grantPermissions(android.Manifest.permission.RECORD_AUDIO);
        Settings.Secure.putString(c.getContentResolver(), "voice_interaction_service", "outro/.App");
        assertFalse("outro assistente", VigiaVoz.conferir(c));
    }

    @Test public void avisoFixoComBotaoDePararQueDesligaDeVez() {
        VigiaVoz v = comecar();
        Notification n = shadowOf(v).getLastForegroundNotification();
        assertNotNull(n);
        assertTrue((n.flags & Notification.FLAG_ONGOING_EVENT) != 0);
        assertEquals("Parar de ouvir", n.actions[0].title.toString());
        assertNotNull("dispensado, volta", n.deleteIntent);
        v.onStartCommand(shadowOf(n.actions[0].actionIntent).getSavedIntent(), 0, 2);
        assertFalse(VigiaVoz.ligada(c));
        assertTrue(shadowOf(v).isStoppedBySelf());
    }

    @Test public void palavraAbreAEscutaUmaVezEBloqueadoAbreATelaReservada() throws Exception {
        comecar();
        Intent i = chamar();
        assertNotNull(i);
        assertEquals(TelaAssistente.class.getName(), i.getComponent().getClassName());
        assertTrue(VigiaVoz.pegarChamado());
        assertFalse("vale uma vez", VigiaVoz.pegarChamado());
        org.robolectric.shadows.ShadowSystemClock.advanceBy(java.time.Duration.ofMillis(VigiaVoz.DEPOIS_MS));
        shadowOf(c.getSystemService(KeyguardManager.class)).setKeyguardLocked(true);
        i = chamar();
        assertEquals(TelaVoz.class.getName(), i.getComponent().getClassName());
    }

    @Test public void soltaOMicrofoneNaConversaENaLigacao() throws Exception {
        comecar();
        esperar(2);
        VigiaVoz.usar(true);
        Thread.sleep(150);
        int antes = pedacos.get();
        Thread.sleep(200);
        assertEquals("a conversa por voz tem prioridade", antes, pedacos.get());
        c.getSystemService(AudioManager.class).setMode(AudioManager.MODE_IN_CALL);
        VigiaVoz.usar(false);
        Thread.sleep(1300);
        assertEquals("numa ligação, não ouve", antes, pedacos.get());
        c.getSystemService(AudioManager.class).setMode(AudioManager.MODE_NORMAL);
        esperar(1);
    }

    private static short[] som(String nome) throws Exception {
        byte[] b = java.nio.file.Files.readAllBytes(java.nio.file.Path.of("testes/voz", nome));
        java.nio.ByteBuffer d = java.nio.ByteBuffer.wrap(b).order(java.nio.ByteOrder.LITTLE_ENDIAN);
        int p = 12;
        while (!new String(b, p, 4, java.nio.charset.StandardCharsets.US_ASCII).equals("data")) p += 8 + d.getInt(p + 4);
        short[] s = new short[d.getInt(p + 4) / 2];
        d.position(p + 8);
        d.asShortBuffer().get(s);
        return s;
    }

    /** O detector de verdade, com as redes do instalador, dá as notas que a conversa do PC mediu em Python. */
    @Test public void detectorDaAsMesmasNotasDoPc() throws Exception {
        org.json.JSONObject notas = new org.json.JSONObject(new String(java.nio.file.Files.readAllBytes(java.nio.file.Path.of("testes/voz/notas_esperadas.json")), java.nio.charset.StandardCharsets.UTF_8));
        for (String nome : new String[] {"exemplo_chamada.wav", "exemplo_quase.wav"}) {
            short[] s = som(nome);
            org.json.JSONArray certo = notas.getJSONObject(nome).getJSONArray("nota_por_passo_a_partir_do_passo_16");
            Palavra.Detector d = new Palavra.Detector(c);
            int i = 0;
            for (int p = 0; p + Palavra.Detector.PASSO <= s.length; p += Palavra.Detector.PASSO) {
                float n = d.passo(java.util.Arrays.copyOfRange(s, p, p + Palavra.Detector.PASSO));
                if (n >= 0) assertEquals(nome + " " + i, certo.getDouble(i++), n, 0.002);
            }
            assertEquals(certo.length(), i);
            d.soltar();
        }
    }

    @Test public void conferenciaAceitaSoAsPalavrasDaLista() throws Exception {
        assertTrue(Conferencia.aceita("{\"result\":[{\"conf\":0.3,\"word\":\"[unk]\"},{\"conf\":0.4,\"word\":\"quanto\"}],\"text\":\"[unk] quanto\"}"));
        assertFalse(Conferencia.aceita("{\"result\":[{\"conf\":1,\"word\":\"quântica\"}],\"text\":\"quântica\"}"));
        assertFalse(Conferencia.aceita("{\"text\":\"\"}"));
    }

    @Test public void chamadaDisparaUmaVezEQuaseChamadaNao() throws Exception {
        for (String nome : new String[] {"exemplo_chamada.wav", "exemplo_quase.wav"}) {
            short[] s = som(nome);
            Palavra d = Palavra.doAparelho(c);
            int vezes = 0;
            // Pedaços de tamanho quebrado, como o microfone pode entregar.
            for (int p = 0; p < s.length; p += 3_001) if (d.ouviu(java.util.Arrays.copyOfRange(s, p, p + 3_001), Math.min(3_001, s.length - p))) vezes++;
            assertEquals(nome, nome.contains("chamada") ? 1 : 0, vezes);
            d.soltar();
        }
    }

    @Test public void pausas() {
        assertEquals("", VigiaVoz.pausa(false, false, false, false));
        assertEquals("", VigiaVoz.pausa(true, true, false, false));
        assertEquals("", VigiaVoz.pausa(true, false, true, false));
        assertTrue(VigiaVoz.pausa(true, false, false, false).startsWith("Em pausa"));
        assertTrue(VigiaVoz.pausa(false, true, false, true).startsWith("Em pausa"));
    }

    @Test public void outroAppNaoLigaOMicrofoneImitandoAPalavra() {
        TelaAssistente t = Robolectric.buildActivity(TelaAssistente.class, new Intent(TelaAssistente.ACAO_VOZ)).setup().windowFocusChanged(true).get();
        assertEquals("Falar", ((TextView) t.findViewById(R.id.falar)).getText().toString());
        assertTrue("sem o chamado, a tela de bloqueio fecha", Robolectric.buildActivity(TelaVoz.class).setup().get().isFinishing());
    }

    private static View botao(View v, String t) {
        if (v instanceof TextView) return t.contentEquals(((TextView) v).getText()) ? v : null;
        View r = null;
        if (v instanceof android.view.ViewGroup) for (int i = 0; r == null && i < ((android.view.ViewGroup) v).getChildCount(); i++) r = botao(((android.view.ViewGroup) v).getChildAt(i), t);
        return r;
    }

    @Test public void desligarSoOAvisoDaVozParaAEscutaEOsLembretesNaoContam() {
        VigiaVoz v = comecar();
        android.app.NotificationManager n = c.getSystemService(android.app.NotificationManager.class);
        n.createNotificationChannel(new android.app.NotificationChannel("lembretes", "x", android.app.NotificationManager.IMPORTANCE_NONE));
        assertTrue(VigiaVoz.podeMostrar(c));
        shadowOf(n).setNotificationsEnabled(false);
        c.sendBroadcast(new Intent(android.app.NotificationManager.ACTION_APP_BLOCK_STATE_CHANGED));
        ShadowLooper.idleMainLooper();
        assertTrue(shadowOf(v).isStoppedBySelf());
        assertFalse(VigiaVoz.ligar(c, false));
        assertFalse("disse que não ligou: não liga depois", VigiaVoz.ligada(c));
    }

    @Test public void umPedidoPorChamado() {
        android.content.pm.ResolveInfo r = new android.content.pm.ResolveInfo();
        r.serviceInfo = new android.content.pm.ServiceInfo();
        r.serviceInfo.packageName = "com.google.android.tts";
        r.serviceInfo.name = "com.google.android.tts.Voz";
        r.serviceInfo.exported = true;
        shadowOf(c.getPackageManager()).addResolveInfoForIntent(new Intent(android.speech.RecognitionService.SERVICE_INTERFACE), r);
        java.util.List<String> fatos = new java.util.ArrayList<>();
        Ouvido[] o = new Ouvido[1];
        o[0] = new Ouvido(c, new Ouvido.Dono() {
            @Override public boolean podeOuvir() { return true; }
            @Override public void estado(String t) {}
            @Override public void ouviu(String t) { fatos.add(t + " " + o[0].ligado()); }
            @Override public void desligou(String m) { fatos.add("fim " + m); }
        });
        o[0].ligar(true);
        ShadowLooper.idleMainLooper();
        android.os.Bundle b = new android.os.Bundle();
        b.putStringArrayList(android.speech.SpeechRecognizer.RESULTS_RECOGNITION, new java.util.ArrayList<>(java.util.List.of("que horas são")));
        org.robolectric.shadow.api.Shadow.<org.robolectric.shadows.ShadowSpeechRecognizer>extract(org.robolectric.shadows.ShadowSpeechRecognizer.getLatestSpeechRecognizer()).triggerOnResults(b);
        assertEquals(java.util.List.of("fim null", "que horas são false"), fatos);
        o[0].ligar(true);
        shadowOf(android.os.Looper.getMainLooper()).idleFor(java.time.Duration.ofMillis(Ouvido.SILENCIO_CHAMADO_MS + 1000));
        assertFalse("chamado por engano fecha logo", o[0].ligado());
    }

    private static String tudo(View v) {
        if (v instanceof TextView) return v.getVisibility() == View.VISIBLE ? ((TextView) v).getText() + "\n" : "";
        StringBuilder s = new StringBuilder();
        if (v instanceof android.view.ViewGroup) for (int i = 0; i < ((android.view.ViewGroup) v).getChildCount(); i++) s.append(tudo(((android.view.ViewGroup) v).getChildAt(i)));
        return s.toString();
    }

    @Test public void bloqueadoSoRespondeOQueNaoEPessoal() throws Exception {
        Memoria.guardar(c, "meu sapato é 42");
        for (String t : new String[] {"que horas são", "como está a bateria", "quanto é 15% de 200"}) assertTrue(t, Aparelho.leituraPublica(Interprete.entender(t).tipo));
        for (String t : new String[] {"como está meu dia", "ver as notificações", "ver os lembretes", "o que você sabe sobre mim", "qual é o número do meu sapato", "Quantum, qual é o número do meu sapato", "responder a Ana: oi", "ligar a lanterna", "o que é um buraco negro", "repita", "qual número você usaria para escolher meu calçado?",
                "mandar mensagem dizendo oi", "me lembre de sair às 15h", "no YouTube, pesquise física", "o meu cpf é 529.982.247-25, está certo?"}) assertFalse(t, Aparelho.leituraPublica(Interprete.entender(t).tipo));
        VigiaVoz v = comecar();
        shadowOf(c.getSystemService(KeyguardManager.class)).setKeyguardLocked(true);
        v.chamou();
        TelaVoz t = Robolectric.buildActivity(TelaVoz.class).setup().windowFocusChanged(true).get();
        assertFalse(t.isFinishing());
        Fala.escolher(c, Fala.TUDO);
        c.getSystemService(AudioManager.class).setRingerMode(AudioManager.RINGER_MODE_NORMAL);
        var fala = shadowOf(org.robolectric.shadows.ShadowTextToSpeech.getLastTextToSpeechInstance());
        org.robolectric.shadows.ShadowTextToSpeech.addLanguageAvailability(new java.util.Locale("pt", "BR"));
        fala.getOnInitListener().onInit(android.speech.tts.TextToSpeech.SUCCESS);
        ShadowLooper.idleMainLooper();
        for (String frase : new String[] {"qual número você usaria para escolher meu calçado?", "repita", "o que é um buraco negro"}) {
            t.atender(frase);
            String tela = tudo(t.findViewById(android.R.id.content));
            assertTrue(tela, tela.contains("Desbloqueie"));
            assertFalse(tela, tela.contains(frase));
            assertFalse(tela, tela.contains("42"));
            assertEquals("Desbloqueie o celular para eu continuar.", fala.getLastSpokenText());
        }
        t.atender("ver as notificações");
        String s = tudo(t.findViewById(android.R.id.content));
        assertTrue(s, s.contains("Desbloqueie") && s.contains("Desbloquear"));
        assertNull("outro app não alcança o pedido antes do desbloqueio", VigiaVoz.pegarPedido());
        t.atender("que horas são");
        s = tudo(t.findViewById(android.R.id.content));
        assertFalse(s, s.contains("Desbloquear"));
        assertFalse("a hora é produzida localmente e muda o áudio", fala.getLastSpokenText().contains("Desbloqueie"));
        assertEquals("quem fala bloqueado pode não ser ele: não guarda", 0, Pedidos.quantos(c));
        t.atender("ligar a lanterna");
        shadowOf(c.getSystemService(KeyguardManager.class)).setKeyguardLocked(false);
        botao(t.findViewById(android.R.id.content), "Desbloquear").performClick();
        assertTrue(t.isFinishing());
        TelaAssistente a = Robolectric.buildActivity(TelaAssistente.class, new Intent(TelaAssistente.ACAO_VOZ)).setup().windowFocusChanged(true).get();
        s = tudo(a.findViewById(android.R.id.content));
        assertTrue(s, s.contains("ligar a lanterna"));
        assertEquals("nem depois do desbloqueio", 0, Pedidos.quantos(c));
    }
}
