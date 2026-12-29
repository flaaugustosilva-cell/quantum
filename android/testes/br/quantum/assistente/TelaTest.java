package br.quantum.assistente;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;
import static org.robolectric.Shadows.shadowOf;

import android.content.Intent;
import android.provider.AlarmClock;
import android.view.View;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.TextView;
import java.util.List;
import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.RuntimeEnvironment;
import org.robolectric.annotation.Config;
import org.robolectric.annotation.GraphicsMode;

@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34, qualifiers = "pt-rBR-w390dp-h844dp-xhdpi")
@GraphicsMode(GraphicsMode.Mode.NATIVE)
public class TelaTest {
    private TelaAssistente tela;

    @Before public void limpar() { TextoDaTela.esquecer(); Atualizador.pedirToque(null); org.robolectric.shadows.ShadowSpeechRecognizer.setIsOnDeviceRecognitionAvailable(false); }

    private void abrir(Intent i) { tela = Robolectric.buildActivity(TelaAssistente.class, i).setup().windowFocusChanged(true).get(); }

    private void pedir(String t) {
        ((EditText) tela.findViewById(R.id.entrada)).setText(t);
        tela.findViewById(R.id.enviar).performClick();
    }

    private boolean cartaoAberto() { return tela.findViewById(R.id.cartao).getVisibility() == View.VISIBLE; }

    private String cartao() { return ((TextView) tela.findViewById(R.id.cartaoTexto)).getText().toString(); }

    private String ultima() {
        LinearLayout l = tela.findViewById(R.id.conversa);
        return ((TextView) l.getChildAt(l.getChildCount() - 1)).getText().toString();
    }

    private Intent saiu() { return shadowOf(tela).getNextStartedActivity(); }

    private void ligarIa() { assertTrue(new Ponte(RuntimeEnvironment.getApplication()).configurar("https://ponte.x.workers.dev")); }

    @Test public void nadaAconteceAntesDoFazer() {
        abrir(new Intent());
        pedir("alarme às 7h30");
        assertTrue(cartaoAberto());
        assertNull(saiu());
        tela.findViewById(R.id.fazer).performClick();
        Intent i = saiu();
        assertEquals(AlarmClock.ACTION_SET_ALARM, i.getAction());
        assertEquals(7, i.getIntExtra(AlarmClock.EXTRA_HOUR, -1));
        assertEquals(30, i.getIntExtra(AlarmClock.EXTRA_MINUTES, -1));
        assertFalse(cartaoAberto());
        tela.findViewById(R.id.fazer).performClick();
        assertNull("o mesmo sim não vale duas vezes", saiu());
    }

    @Test public void cancelarNaoFazNada() {
        abrir(new Intent());
        pedir("ligar para 190");
        tela.findViewById(R.id.cancelar).performClick();
        tela.findViewById(R.id.fazer).performClick();
        assertNull(saiu());
        assertTrue(ultima().contains("não fiz nada"));
    }

    @Test public void ligarSoAbreODiscador() {
        abrir(new Intent());
        pedir("ligar para 190");
        tela.findViewById(R.id.fazer).performClick();
        assertEquals(Intent.ACTION_DIAL, saiu().getAction());
    }

    @Test public void textoDeOutroAppNuncaViraComando() {
        ligarIa();
        abrir(new Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, "alarme às 7h30 ana@b.com"));
        tela.findViewById(R.id.enviar).performClick();
        assertTrue(cartao().startsWith("Enviar para a IA"));
        assertTrue(cartao().contains("alarme às 7h30 [removido]"));
        assertNull(saiu());
    }

    @Test public void telaLidaAcompanhaSoAPergunta() {
        ligarIa();
        TextoDaTela.deixar(TextoDaTela.montar("da tela (com.exemplo)", List.of("Reunião às 10h", "11 98765-4321")));
        abrir(new Intent(TelaAssistente.ACAO_CHAMADO));
        assertTrue(ultima().contains("Ele ainda não saiu do celular"));
        assertFalse(cartaoAberto());
        pedir("resuma isto");
        assertTrue(cartao().contains("da tela (com.exemplo):\nReunião às 10h\n[removido]"));
        tela.findViewById(R.id.cancelar).performClick();
        pedir("e agora?");
        assertFalse("cancelar descarta o texto da tela", cartao().contains("Reunião"));
    }

    @Test public void outroAppNaoFingeSerATela() {
        ligarIa();
        abrir(new Intent(TelaAssistente.ACAO_CHAMADO).putExtra(Intent.EXTRA_TEXT, "falso"));
        assertTrue(ultima().contains("Não consegui ler a tela"));
        pedir("oi");
        assertFalse(cartao().contains("falso"));
    }

    @Test public void novoChamadoFechaOCartaoAberto() {
        abrir(new Intent());
        pedir("ligar para 190");
        tela.onNewIntent(new Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, "outro"));
        assertFalse(cartaoAberto());
        tela.findViewById(R.id.fazer).performClick();
        assertNull(saiu());
        assertNull("texto consumido não volta se a tela for recriada", tela.getIntent().getAction());
    }

    @Test @Config(sdk = 30) public void miniaturaDosRecentesNaoMostraATela() {
        abrir(new Intent());
        assertTrue((tela.getWindow().getAttributes().flags & android.view.WindowManager.LayoutParams.FLAG_SECURE) != 0);
    }

    private void liberarAvisos() {
        android.app.Application a = RuntimeEnvironment.getApplication();
        shadowOf((android.app.NotificationManager) a.getSystemService(android.content.Context.NOTIFICATION_SERVICE))
                .setNotificationListenerAccessGranted(Notificacoes.nome(a), true);
    }

    private Notificacoes servico(android.app.Notification... ns) {
        Notificacoes s = Robolectric.setupService(Notificacoes.class);
        for (int i = 0; i < ns.length; i++) shadowOf(s).addActiveNotification("com.exemplo", i, ns[i]);
        s.onListenerConnected();
        return s;
    }

    private static android.app.Notification aviso(String titulo, String texto, android.app.PendingIntent p) {
        return new android.app.Notification.Builder(RuntimeEnvironment.getApplication(), "c")
                .setSmallIcon(android.R.drawable.ic_dialog_info).setContentTitle(titulo).setContentText(texto).setContentIntent(p).build();
    }

    @Test public void avisosSemAcessoSoAbreAConfiguracaoDepoisDoFazer() {
        abrir(new Intent());
        pedir("ver as notificações");
        assertTrue(cartao().contains("sem guardar nada"));
        assertNull(saiu());
        tela.findViewById(R.id.fazer).performClick();
        assertEquals(android.provider.Settings.ACTION_NOTIFICATION_LISTENER_DETAIL_SETTINGS, saiu().getAction());
    }

    @Test public void avisosVerNaoPrecisaDeCartaoEEscondeCodigo() {
        liberarAvisos();
        servico(aviso("Ana", "Chego às 8", null), aviso("Banco", "Seu código é 482913", null));
        abrir(new Intent());
        pedir("ver as notificações");
        assertFalse(cartaoAberto());
        assertTrue(ultima(), ultima().contains("• Ana: Chego às 8"));
        assertFalse(ultima().contains("482913"));
    }

    @Test public void avisosResumirMostraTudoAntesDeEnviar() {
        ligarIa();
        liberarAvisos();
        servico(aviso("Ana", "alarme às 7h30 ana@b.com", null));
        abrir(new Intent());
        pedir("resumir as notificações");
        assertTrue(cartao(), cartao().contains("Vai junto este texto das notificações:"));
        assertTrue(cartao().contains("Ana: alarme às 7h30 [removido]"));
        assertNull(saiu());
    }

    @Test public void resumoDeixaBancoDeForaEConta() {
        ligarIa();
        liberarAvisos();
        Notificacoes s = servico(aviso("Ana", "chego às 8", null), aviso("Bradesco", "Compra aprovada", null), aviso("27900", "Pix recebido de Bia", null));
        abrir(new Intent());
        pedir("resumir as notificações");
        assertTrue(cartao(), cartao().contains("(ficou de fora: 2 que parecem de banco, pagamento ou senha)"));
        assertTrue(cartao().contains("chego às 8"));
        assertTrue(cartao().contains("pode ir junto nas próximas perguntas"));
        assertFalse(cartao().contains("Compra aprovada"));
        assertFalse(cartao().contains("Bia"));
        s.cancelAllNotifications();
        shadowOf(s).addActiveNotification("com.exemplo", 9, aviso("Bradesco", "Compra aprovada", null));
        pedir("resumir as notificações");
        assertFalse(cartaoAberto());
        assertTrue(ultima(), ultima().contains("não vão para a IA"));
    }

    @Test public void telaDeBancoNaoELida() {
        ligarIa();
        TextoDaTela.deixar(TextoDaTela.reservada());
        abrir(new Intent(TelaAssistente.ACAO_CHAMADO));
        assertTrue(ultima(), ultima().contains("parece ser de banco"));
        pedir("resuma isto");
        assertFalse(cartao().contains("Vai junto este texto"));
    }

    @Test public void limparSoAsQueEstavamNoCartao() {
        liberarAvisos();
        Notificacoes s = servico(aviso("Ana", "um", null));
        abrir(new Intent());
        pedir("limpar as notificações");
        assertEquals(1, s.getActiveNotifications().length);
        shadowOf(s).addActiveNotification("com.exemplo", 9, aviso("Bia", "chegou depois", null));
        tela.findViewById(R.id.fazer).performClick();
        assertEquals(1, s.getActiveNotifications().length);
        assertEquals("Bia", s.getActiveNotifications()[0].getNotification().extras.getString("android.title"));
    }

    @Test public void cartaoDeLimparMostraTodasAsQueSaem() {
        liberarAvisos();
        android.app.Notification[] ns = new android.app.Notification[45];
        for (int i = 0; i < ns.length; i++) ns[i] = i < 3 ? aviso(null, null, null) : aviso("Ana", i < 6 ? "igual" : "n" + i, null);
        servico(ns);
        abrir(new Intent());
        pedir("limpar as notificações");
        assertTrue(cartao().contains("estas 45 notificações"));
        assertEquals(45, cartao().split("• ", -1).length - 1);
    }

    @Test public void secretaNaoAparece() {
        liberarAvisos();
        android.app.Notification n = aviso("Oculta", "segredo", null);
        n.visibility = android.app.Notification.VISIBILITY_SECRET;
        servico(n);
        abrir(new Intent());
        pedir("ver as notificações");
        assertTrue(ultima().contains("Nenhuma notificação"));
    }

    @Test public void abrirSoAMesmaDoCartao() {
        liberarAvisos();
        android.content.Context c = RuntimeEnvironment.getApplication();
        android.app.PendingIntent p = android.app.PendingIntent.getActivity(c, 0, new Intent("x.ABRIR"), android.app.PendingIntent.FLAG_IMMUTABLE);
        servico(aviso("Ana", "oi", p));
        List<Aviso> l = Notificacoes.abertas(c);
        Aviso a = l.get(0);
        assertFalse(Notificacoes.abrir(c, new Aviso(a.chave, a.app, a.titulo, a.texto, true, a.quando + 1)));
        assertEquals(0, Notificacoes.limpar(List.of(new Aviso(a.chave, a.app, a.titulo, a.texto, true, a.quando + 1))));
        assertTrue(Notificacoes.abrir(c, a));
        assertEquals("x.ABRIR", shadowOf(RuntimeEnvironment.getApplication()).getNextStartedActivity().getAction());
    }

    /** Conversa com botão "Responder", como a dos apps de mensagem. */
    private static android.app.Notification conversa(String titulo, String texto, String grupo) {
        android.content.Context c = RuntimeEnvironment.getApplication();
        android.app.PendingIntent p = android.app.PendingIntent.getBroadcast(c, titulo.hashCode(), new Intent("x.RESPONDER").setPackage("com.exemplo").putExtra("para", titulo), android.app.PendingIntent.FLAG_MUTABLE);
        shadowOf(p).setCreatorPackage("com.exemplo");
        android.app.Notification n = new android.app.Notification.Builder(c, "c").setSmallIcon(android.R.drawable.ic_dialog_info).setContentTitle(titulo).setContentText(texto)
                .addAction(new android.app.Notification.Action.Builder(null, "Marcar como lida", p).build())
                .addAction(new android.app.Notification.Action.Builder(null, "Responder", p).addRemoteInput(new android.app.RemoteInput.Builder("campo").build()).build()).build();
        if (grupo != null) {
            n.extras.putCharSequence(android.app.Notification.EXTRA_CONVERSATION_TITLE, grupo);
            n.extras.putBoolean(android.app.Notification.EXTRA_IS_GROUP_CONVERSATION, true);
        }
        return n;
    }

    private static List<Intent> respostas() {
        List<Intent> r = new java.util.ArrayList<>();
        for (Intent i : shadowOf(RuntimeEnvironment.getApplication()).getBroadcastIntents()) if ("x.RESPONDER".equals(i.getAction())) r.add(i);
        return r;
    }

    @Test public void responderSoDepoisDoFazerEComOTextoExato() {
        liberarAvisos();
        servico(conversa("Ana", "que horas?", null), conversa("Bia", "oi", null));
        abrir(new Intent());
        pedir("responder a Ana: Chego às 8, tá?");
        assertTrue(cartao(), cartao().contains("Para: Ana, no ") && cartao().contains("Texto: Chego às 8, tá?") && cartao().contains("que horas?"));
        tela.findViewById(R.id.cancelar).performClick();
        assertEquals(0, respostas().size());
        pedir("responder a Ana: Chego às 8, tá?");
        assertEquals(0, respostas().size());
        tela.findViewById(R.id.fazer).performClick();
        assertEquals(1, respostas().size());
        Intent i = respostas().get(0);
        assertEquals("Ana", i.getStringExtra("para"));
        assertEquals("Chego às 8, tá?", android.app.RemoteInput.getResultsFromIntent(i).getCharSequence("campo").toString());
        assertTrue(ultima(), ultima().startsWith("Entreguei"));
    }

    // ---------------------------------------------------------------- botões

    private static View achar(View v, String rotulo) {
        if (v instanceof TextView && v.getVisibility() == View.VISIBLE && ((TextView) v).getText().toString().startsWith(rotulo)) return v;
        if (v instanceof android.view.ViewGroup) for (int i = 0; i < ((android.view.ViewGroup) v).getChildCount(); i++) {
            View r = achar(((android.view.ViewGroup) v).getChildAt(i), rotulo);
            if (r != null) return r;
        }
        return null;
    }

    private static android.app.Dialog folha() {
        android.app.Dialog d = org.robolectric.shadows.ShadowDialog.getLatestDialog();
        return d != null && d.isShowing() ? d : null;
    }

    /** Toca no que está na frente: a folha aberta ou a tela. */
    private void tocar(String rotulo) {
        View v = achar((folha() == null ? tela.getWindow() : folha().getWindow()).getDecorView(), rotulo);
        assertNotNull(rotulo, v);
        while (!v.isClickable()) v = (View) v.getParent();
        v.performClick();
    }

    private void escreverNaFolha(String t) { ((EditText) folha().getCurrentFocus()).setText(t); }

    @Test public void inicioMostraAtalhosEVoltaParaAConversa() {
        abrir(new Intent());
        assertEquals("Bom dia!", TelaAssistente.saudacao(5));
        assertEquals("Boa tarde!", TelaAssistente.saudacao(12));
        assertEquals("Boa noite!", TelaAssistente.saudacao(18));
        assertEquals("Boa noite!", TelaAssistente.saudacao(4));
        assertEquals(View.VISIBLE, tela.findViewById(R.id.inicio).getVisibility());
        assertEquals(View.GONE, tela.findViewById(R.id.voltarInicio).getVisibility());
        pedir("bateria");
        assertEquals(View.GONE, tela.findViewById(R.id.inicio).getVisibility());
        tocar("Início");
        assertEquals(View.VISIBLE, tela.findViewById(R.id.inicio).getVisibility());
        tocar("Conversa");
        assertEquals(View.VISIBLE, tela.findViewById(R.id.conversa).getVisibility());
        assertTrue(ultima(), ultima().contains("Bateria"));
    }

    @Test public void umBotaoPorVezNaBarra() {
        abrir(new Intent());
        View enviar = tela.findViewById(R.id.enviar);
        View falar = tela.findViewById(R.id.falar);
        assertTrue(enviar.getVisibility() == View.GONE && falar.getVisibility() == View.VISIBLE);
        ((EditText) tela.findViewById(R.id.entrada)).setText("oi");
        assertTrue(enviar.getVisibility() == View.VISIBLE && falar.getVisibility() == View.GONE);
    }

    @Test public void lembretePorBotaoCriaUmaVezEDesfaz() {
        android.content.Context c = RuntimeEnvironment.getApplication();
        shadowOf((android.app.Application) c).grantPermissions(android.Manifest.permission.POST_NOTIFICATIONS);
        abrir(new Intent());
        tocar("Lembrete");
        tocar("Em 1 hora");
        assertNotNull("sem texto, a folha continua aberta", folha());
        assertTrue(Lembretes.todos(c).isEmpty());
        escreverNaFolha("Tomar o remédio");
        View b = achar(folha().getWindow().getDecorView(), "Em 1 hora");
        b.performClick();
        b.performClick();
        assertEquals("toque duplo cria um só", 1, Lembretes.todos(c).size());
        assertEquals("Tomar o remédio", Lembretes.todos(c).get(0).texto);
        assertTrue(ultima(), ultima().startsWith("Combinado."));
        tocar("Desfazer");
        assertTrue(Lembretes.todos(c).isEmpty());
        tocar("Início");
        tocar("Lembrete");
        escreverNaFolha("x");
        tocar("Fechar");
        assertNull(folha());
        assertTrue("fechar não cria nada", Lembretes.todos(c).isEmpty());
    }

    @Test public void responderPorBotaoAindaMostraOCartaoEVaiSoParaAEscolhida() {
        liberarAvisos();
        servico(conversa("Ana", "que horas?", null), conversa("Bia", "oi", null));
        abrir(new Intent());
        tocar("Notificações");
        tocar("Responder");
        tocar("Ana");
        escreverNaFolha("Chego às 8");
        tocar("Ver antes de enviar");
        assertTrue(cartao(), cartao().contains("Para: Ana, no ") && cartao().contains("Texto: Chego às 8"));
        assertEquals("Enviar", ((TextView) tela.findViewById(R.id.fazer)).getText().toString());
        tela.findViewById(R.id.fazer).performClick();
        assertEquals("o segundo toque de um toque duplo não envia", 0, respostas().size());
        assertTrue(cartaoAberto());
        org.robolectric.shadows.ShadowSystemClock.advanceBy(java.time.Duration.ofMillis(TelaAssistente.TOQUE_DUPLO_MS));
        tela.findViewById(R.id.fazer).performClick();
        assertEquals(1, respostas().size());
        assertEquals("Ana", respostas().get(0).getStringExtra("para"));
    }

    @Test public void resumirPorBotaoAindaPedeOCartaoAntesDeSairDoCelular() {
        ligarIa();
        liberarAvisos();
        servico(conversa("Ana", "que horas?", null));
        abrir(new Intent());
        tocar("Notificações");
        assertFalse(cartaoAberto());
        tocar("Resumir");
        assertTrue(cartao(), cartao().startsWith("Enviar para a IA") && cartao().contains("que horas?"));
        assertEquals("Perguntar à IA", ((TextView) tela.findViewById(R.id.fazer)).getText().toString());
        assertEquals("com o cartão aberto, não há outros botões", View.GONE, tela.findViewById(R.id.dicasRolagem).getVisibility());
    }

    @Test public void mensagemPorBotaoAbreAEscolhaDoAndroid() {
        abrir(new Intent());
        tocar("Mensagem");
        escreverNaFolha("Já chego");
        tocar("Escolher para quem");
        Intent i = saiu();
        assertEquals(Intent.ACTION_CHOOSER, i.getAction());
        assertEquals("Já chego", ((Intent) i.getParcelableExtra(Intent.EXTRA_INTENT)).getStringExtra(Intent.EXTRA_TEXT));
    }

    @Test public void maisTemAjustesEOCaminhoDaDigital() {
        abrir(new Intent());
        tocar("Mais");
        tocar("Pedidos do PC");
        assertTrue(ultima(), ultima().contains("ligue a IA"));
        ligarIa();
        abrir(new Intent());
        tocar("Mais");
        tocar("Ajustes");
        tocar("Autorizar pedidos do PC pelo celular");
        assertEquals(TelaGuardiao.class.getName(), saiu().getComponent().getClassName());
    }

    @Test public void pessoaQueEscreveuNoGrupoNaoEAConversaDela() {
        liberarAvisos();
        servico(conversa("Trio Parada Dura (4 mensagens): Mari", "oi", "Trio Parada Dura (4 mensagens)"), conversa("Vizinhos: Mari", "oi", null));
        abrir(new Intent());
        pedir("responder a Mari: oi");
        assertFalse(cartaoAberto());
        assertTrue(ultima(), ultima().contains("Não achei"));
        assertTrue(new Aviso("k", "Zap", "Mari", "oi", true, 1, "", true, true).conversa.isEmpty());
        assertEquals("Mari (2 mensagens) vendas", new Aviso("k", "Zap", "x", "oi", true, 1, "Mari (2 mensagens) vendas (3 mensagens)", true, true).conversa);
        pedir("responder ao Trio: oi");
        assertTrue(cartao(), cartao().contains("Para: Trio Parada Dura (grupo)"));
    }

    @Test public void responderPerguntaQuandoHaDuasEExplicaQuandoNaoDa() {
        liberarAvisos();
        servico(conversa("Ana Lima", "a", null), conversa("Ana Souza", "b", null), aviso("Correio", "chegou", null), conversa("Banco Azul", "oi", null),
                conversa("Loja", "Seu código é 482913", null));
        abrir(new Intent());
        pedir("responder ao grupo da Ana Lima: oi");
        assertFalse(cartaoAberto());
        assertTrue(ultima(), ultima().contains("do grupo"));
        pedir("responder a Ana: oi");
        assertFalse(cartaoAberto());
        assertTrue(ultima(), ultima().contains("Ana Lima") && ultima().contains("Ana Souza"));
        pedir("responder a Ana Souza: oi");
        assertTrue(cartao(), cartao().contains("Para: Ana Souza"));
        for (String x : new String[] {"Correio", "Banco Azul", "Loja"}) {
            pedir("responder ao " + x + ": oi");
            assertFalse(x, cartaoAberto());
            assertTrue(ultima(), ultima().contains("Não respondo essa por aqui"));
        }
    }

    /** Cada texto vira um botão com campo livre; "*" na frente marca o botão como resposta para o Android. */
    private static android.app.Notification botoes(String titulo, String criador, String... nomes) {
        android.content.Context c = RuntimeEnvironment.getApplication();
        android.app.Notification.Builder b = new android.app.Notification.Builder(c, "c").setSmallIcon(android.R.drawable.ic_dialog_info).setContentTitle(titulo).setContentText("oi");
        for (String x : nomes) {
            android.app.PendingIntent p = android.app.PendingIntent.getBroadcast(c, (titulo + x).hashCode(), new Intent("x.RESPONDER").putExtra("para", x), android.app.PendingIntent.FLAG_MUTABLE);
            shadowOf(p).setCreatorPackage(criador);
            android.app.Notification.Action.Builder a = new android.app.Notification.Action.Builder(null, x.replace("*", ""), p).addRemoteInput(new android.app.RemoteInput.Builder("campo").build());
            if (x.startsWith("*")) a.setSemanticAction(android.app.Notification.Action.SEMANTIC_ACTION_REPLY);
            b.addAction(a.build());
        }
        return b.build();
    }

    @Test public void soRespondePeloBotaoDeResposta() {
        liberarAvisos();
        servico(botoes("Foto", "com.exemplo", "Adicionar comentário"), botoes("Dois", "com.exemplo", "*Responder", "*Responder a todos"), botoes("Alheio", "com.outro", "*Responder"),
                botoes("Publico", "com.exemplo", "*Comentar"), botoes("Certa", "com.exemplo", "Adicionar nota", "*Enviar resposta"));
        abrir(new Intent());
        for (String x : new String[] {"Foto", "Dois", "Alheio", "Publico"}) {
            pedir("responder a " + x + ": oi");
            assertFalse(x, cartaoAberto());
            assertTrue(ultima(), ultima().contains("não oferece responder"));
        }
        pedir("responder a Certa: oi");
        assertTrue(cartao(), cartao().contains("«Enviar resposta»"));
        tela.findViewById(R.id.fazer).performClick();
        assertEquals(1, respostas().size());
        assertEquals("*Enviar resposta", respostas().get(0).getStringExtra("para"));
    }

    @Test public void botaoTrocadoDepoisDoCartaoNaoRecebe() {
        liberarAvisos();
        Notificacoes s = servico(botoes("Ana", "com.exemplo", "*Responder"));
        android.content.Context c = RuntimeEnvironment.getApplication();
        Aviso a = Notificacoes.abertas(c).get(0);
        s.getActiveNotifications()[0].getNotification().actions = botoes("Ana", "com.exemplo", "*Resposta").actions;
        assertEquals(Notificacoes.Envio.MUDOU, Notificacoes.responder(c, a, "oi"));
        assertEquals(0, respostas().size());
    }

    @Test public void conversaQueMudouNaoRecebeEMostraCartaoNovo() {
        liberarAvisos();
        Notificacoes s = servico(conversa("Ana", "vem?", null));
        abrir(new Intent());
        pedir("responder a Ana: sim");
        s.cancelNotification(s.getActiveNotifications()[0].getKey());
        org.robolectric.shadows.ShadowSystemClock.advanceBy(java.time.Duration.ofSeconds(2));
        shadowOf(s).addActiveNotification("com.exemplo", 0, conversa("Ana", "empresta dinheiro?", null));
        tela.findViewById(R.id.fazer).performClick();
        assertEquals(0, respostas().size());
        assertTrue(cartao(), cartao().contains("Nada foi enviado") && cartao().contains("empresta dinheiro?"));
        tela.findViewById(R.id.fazer).performClick();
        assertEquals("toque duplo não aprova", 0, respostas().size());
        assertTrue(cartaoAberto());
        org.robolectric.shadows.ShadowSystemClock.advanceBy(java.time.Duration.ofSeconds(2));
        tela.findViewById(R.id.fazer).performClick();
        assertEquals(1, respostas().size());
    }

    private static void navegador(String pacote) {
        android.content.pm.ActivityInfo a = new android.content.pm.ActivityInfo();
        a.packageName = pacote;
        a.name = pacote + ".Tela";
        a.exported = true;
        a.applicationInfo = new android.content.pm.ApplicationInfo();
        a.applicationInfo.packageName = pacote;
        android.content.pm.ResolveInfo r = new android.content.pm.ResolveInfo();
        r.activityInfo = a;
        shadowOf(RuntimeEnvironment.getApplication().getPackageManager()).addResolveInfoForIntent(
                new Intent(Intent.ACTION_VIEW, android.net.Uri.parse(Aparelho.UNIVERSIDADE)).addCategory(Intent.CATEGORY_BROWSABLE), r);
    }

    @Test public void estudarAbreOndeOProgressoMora() {
        navegador("org.outro.navegador");
        navegador("com.android.chrome");
        abrir(new Intent());
        pedir("estudar");
        assertTrue(cartao().contains("Universidade"));
        assertNull(saiu());
        tela.findViewById(R.id.fazer).performClick();
        semRespostaDoChrome();
        assertEquals("com.android.chrome", saiu().getPackage());
        tela.onActivityResult(Aparelho.UNIVERSIDADE_ABERTA, 0, null);
        navegador("org.chromium.webapk.abc");
        tela.findViewById(R.id.estudar).performClick();
        semRespostaDoChrome();
        Intent i = saiu();
        assertEquals("o app antigo pode ser removido: quem abre é o Chrome, com o mesmo progresso", "com.android.chrome", i.getPackage());
        assertEquals(Aparelho.UNIVERSIDADE, i.getDataString());
        assertTrue("aba dentro do QUANTUM", i.hasExtra("android.support.customtabs.extra.SESSION"));
        assertEquals("fica na mesma tarefa", 0, i.getFlags() & Intent.FLAG_ACTIVITY_NEW_TASK);
        assertFalse("sem sessão, abre com a barra", i.hasExtra(SemBarra.TELA_CHEIA));
        assertNull("abre uma vez só", saiu());
    }

    /** O Chrome não respondeu: passa o tempo de espera. */
    private static void semRespostaDoChrome() {
        shadowOf(android.os.Looper.getMainLooper()).idleFor(java.time.Duration.ofMillis(SemBarra.ESPERA_MS + 100));
    }

    /** Um Chrome de mentira, que lê o pedido como o de verdade. */
    private static android.os.Binder chrome(boolean aceita, android.os.IBinder[] recebida) {
        return new android.os.Binder() {
            @Override protected boolean onTransact(int qual, android.os.Parcel d, android.os.Parcel r, int modo) {
                assertEquals(SemBarra.NOVA_SESSAO, qual);
                d.enforceInterface(SemBarra.PROTOCOLO);
                recebida[0] = d.readStrongBinder();
                r.writeNoException();
                r.writeInt(aceita ? 1 : 0);
                return true;
            }
        };
    }

    @Test public void estudarEmTelaCheiaQuandoOChromeAceita() {
        navegador("com.android.chrome");
        android.os.IBinder[] sessao = new android.os.IBinder[1];
        shadowOf(RuntimeEnvironment.getApplication()).setComponentNameAndServiceForBindService(new android.content.ComponentName("com.android.chrome", "x"), chrome(true, sessao));
        abrir(new Intent());
        tela.findViewById(R.id.estudar).performClick();
        shadowOf(android.os.Looper.getMainLooper()).idle();
        Intent i = saiu();
        assertTrue(i.getBooleanExtra(SemBarra.TELA_CHEIA, false));
        assertNotNull(sessao[0]);
        assertEquals("a mesma sessão que o Chrome recebeu", sessao[0], i.getExtras().getBinder(SemBarra.SESSAO));
        semRespostaDoChrome();
        assertNull("abre uma vez só", saiu());
        assertNull("o Chrome recusou", SemBarra.sessao(chrome(false, sessao)));
        assertNull(SemBarra.sessao(null));
    }

    private void instalado(String pacote, String dono) {
        navegador(pacote);
        android.content.pm.PackageInfo p = new android.content.pm.PackageInfo();
        p.packageName = pacote;
        p.applicationInfo = new android.content.pm.ApplicationInfo();
        p.applicationInfo.packageName = pacote;
        p.applicationInfo.metaData = new android.os.Bundle();
        p.applicationInfo.metaData.putString("org.chromium.webapk.shell_apk.runtimeHost", dono);
        shadowOf(RuntimeEnvironment.getApplication().getPackageManager()).installPackage(p);
    }

    @Test public void voltandoDaUniversidadeOfereceTirarOIconeAntigo() {
        navegador("com.android.chrome");
        abrir(new Intent());
        tela.onActivityResult(Aparelho.UNIVERSIDADE_ABERTA, 0, null);
        assertFalse("sem ícone antigo, nada a oferecer", cartaoAberto());
        instalado("org.chromium.webapk.abc", "com.android.chrome");
        tela.onActivityResult(Aparelho.UNIVERSIDADE_ABERTA, 0, null);
        assertTrue(cartao(), cartao().contains("Salvar cópia"));
        assertNull(saiu());
        tela.findViewById(R.id.fazer).performClick();
        Intent i = saiu();
        assertEquals(android.provider.Settings.ACTION_APPLICATION_DETAILS_SETTINGS, i.getAction());
        assertEquals("package:org.chromium.webapk.abc", i.getDataString());
        tela.onActivityResult(Aparelho.UNIVERSIDADE_ABERTA, 0, null);
        assertFalse("não insiste", cartaoAberto());
    }

    @Test public void naoOfereceTirarIconeDeOutroNavegador() {
        instalado("org.chromium.webapk.abc", "com.brave.browser");
        navegador("org.chromium.webapk.semdono");
        abrir(new Intent());
        assertNull(new Aparelho(tela).iconeAntigo());
    }

    @Test public void atualizaNaHoraSoComOToque() throws Exception {
        java.io.File f = java.io.File.createTempFile("atualizacao", ".apk", RuntimeEnvironment.getApplication().getCacheDir());
        java.nio.file.Files.write(f.toPath(), new byte[] {1, 2, 3});
        abrir(new Intent());
        tela.guardarAtualizacao(f, 99);
        tela.oferecerTroca();
        Atualizador.FILA.submit(() -> {}).get();
        assertTrue("espera o toque", f.exists());
        tela.findViewById(R.id.fazer).performClick();
        Atualizador.FILA.submit(() -> {}).get();
        assertFalse(f.exists());
        Intent toque = new Intent("confirmar.instalacao");
        Atualizador.entregou(99);
        new Atualizador.Resultado().onReceive(tela, new Intent().putExtra("sessao", 99)
                .putExtra(android.content.pm.PackageInstaller.EXTRA_STATUS, android.content.pm.PackageInstaller.STATUS_PENDING_USER_ACTION)
                .putExtra(Intent.EXTRA_INTENT, toque));
        assertEquals("confirmar.instalacao", saiu().getAction());
        assertNull(Atualizador.verConfirmacao());
    }

    @Test public void sairComCartaoDeAtualizacaoNaoInstala() throws Exception {
        java.io.File f = java.io.File.createTempFile("atualizacao", ".apk", RuntimeEnvironment.getApplication().getCacheDir());
        java.nio.file.Files.write(f.toPath(), new byte[] {1, 2, 3});
        abrir(new Intent());
        tela.guardarAtualizacao(f, 99);
        tela.oferecerTroca();
        tela.onStop();
        Atualizador.FILA.submit(() -> {}).get();
        assertTrue("sair do app não entrega o APK ao Android", f.exists());
    }

    @Test public void estudarRespeitaAppInstaladoPorOutroNavegador() {
        navegador("com.android.chrome");
        instalado("org.chromium.webapk.abc", "com.brave.browser");
        abrir(new Intent());
        tela.findViewById(R.id.estudar).performClick();
        assertEquals("org.chromium.webapk.abc", saiu().getPackage());
        assertTrue(ultima(), ultima().contains("Não remova o ícone"));
    }

    private static List<org.robolectric.shadows.ShadowAlarmManager.ScheduledAlarm> alarmes() {
        return shadowOf((android.app.AlarmManager) RuntimeEnvironment.getApplication().getSystemService(android.content.Context.ALARM_SERVICE)).getScheduledAlarms();
    }

    private static org.robolectric.shadows.ShadowNotificationManager avisador() {
        return shadowOf((android.app.NotificationManager) RuntimeEnvironment.getApplication().getSystemService(android.content.Context.NOTIFICATION_SERVICE));
    }

    @Test public void lembreteSoNasceDoFazerETocaUmaVez() {
        shadowOf(RuntimeEnvironment.getApplication()).grantPermissions(android.Manifest.permission.POST_NOTIFICATIONS);
        android.content.Context c = RuntimeEnvironment.getApplication();
        abrir(new Intent());
        pedir("me lembre de tomar água em 20 minutos");
        assertTrue(cartao(), cartao().contains("tomar água"));
        assertEquals(0, Lembretes.todos(c).size());
        tela.findViewById(R.id.fazer).performClick();
        assertTrue(ultima(), ultima().startsWith("Lembrete criado"));
        assertEquals(1, alarmes().size());
        int id = Lembretes.todos(c).get(0).id;
        Intent toque = new Intent(c, Lembretes.Toca.class).putExtra("id", id);
        new Lembretes.Toca().onReceive(c, toque);
        new Lembretes.Toca().onReceive(c, toque);
        assertEquals(1, avisador().size());
        assertEquals("tomar água em 20 minutos", avisador().getAllNotifications().get(0).extras.getString("android.text"));
        assertEquals(0, Lembretes.todos(c).size());
    }

    @Test public void lembreteVoltaDepoisDeReiniciarEApaga() {
        android.content.Context c = RuntimeEnvironment.getApplication();
        long agora = System.currentTimeMillis();
        assertTrue(Lembretes.criar(c, agora + 600_000, "remédio"));
        assertTrue(Lembretes.criar(c, agora - 1000, "vencido"));
        for (Lembretes.Lembrete l : Lembretes.todos(c)) c.getSystemService(android.app.AlarmManager.class).cancel(android.app.PendingIntent.getBroadcast(c, l.id, new Intent(c, Lembretes.Toca.class), android.app.PendingIntent.FLAG_IMMUTABLE));
        assertEquals(0, alarmes().size());
        new Lembretes.Religa().onReceive(c, new Intent(Intent.ACTION_BOOT_COMPLETED));
        assertEquals(1, alarmes().size());
        assertEquals(1, avisador().size());
        abrir(new Intent());
        pedir("apagar o lembrete do remédio");
        assertEquals(1, Lembretes.todos(c).size());
        tela.findViewById(R.id.fazer).performClick();
        assertEquals(0, Lembretes.todos(c).size());
        assertEquals(0, alarmes().size());
    }

    @Test public void semAvisosOLembreteNaoSePerde() {
        android.content.Context c = RuntimeEnvironment.getApplication();
        avisador().setNotificationsEnabled(false);
        Lembretes.criar(c, System.currentTimeMillis() - 1000, "remédio");
        new Lembretes.Toca().onReceive(c, new Intent().putExtra("id", Lembretes.todos(c).get(0).id));
        assertEquals(0, avisador().size());
        abrir(new Intent());
        assertTrue(cartao(), cartao().contains("remédio"));
        assertEquals("fica guardado até ele ver", 1, Lembretes.todos(c).size());
        tela.findViewById(R.id.fazer).performClick();
        assertEquals(0, Lembretes.todos(c).size());
        abrir(new Intent());
        pedir("me lembre de sair em 5 minutos");
        tela.findViewById(R.id.fazer).performClick();
        assertEquals("sem avisos não cria", 0, Lembretes.todos(c).size());
        if (android.os.Build.VERSION.SDK_INT >= 33) {
            tela.onRequestPermissionsResult(7, new String[1], new int[] {android.content.pm.PackageManager.PERMISSION_DENIED});
            assertTrue(ultima(), ultima().contains("Nada foi criado"));
            tela.onRequestPermissionsResult(7, new String[1], new int[] {android.content.pm.PackageManager.PERMISSION_GRANTED});
            assertTrue(ultima(), ultima().contains("Peça de novo"));
            abrir(new Intent());
            pedir("me lembre de sair em 5 minutos");
            tela.findViewById(R.id.fazer).performClick();
            tela.onRequestPermissionsResult(7, new String[1], new int[] {android.content.pm.PackageManager.PERMISSION_GRANTED});
            assertEquals(1, Lembretes.todos(c).size());
        }
    }

    /** Agenda de mentira, com as colunas que o app pede. */
    public static final class AgendaFalsa extends android.content.ContentProvider {
        static Object[][] eventos = {};
        @Override public boolean onCreate() { return true; }
        @Override public android.database.Cursor query(android.net.Uri u, String[] col, String s, String[] a, String o) {
            assertTrue(u.toString(), u.toString().matches("content://com.android.calendar/instances/when/\\d+/\\d+"));
            android.database.MatrixCursor m = new android.database.MatrixCursor(col);
            for (Object[] e : eventos) m.addRow(e);
            return m;
        }
        @Override public String getType(android.net.Uri u) { return null; }
        @Override public android.net.Uri insert(android.net.Uri u, android.content.ContentValues v) { throw new AssertionError(); }
        @Override public int delete(android.net.Uri u, String s, String[] a) { throw new AssertionError(); }
        @Override public int update(android.net.Uri u, android.content.ContentValues v, String s, String[] a) { throw new AssertionError(); }
    }

    @Test public void agendaPedePermissaoEMostraSoODia() throws Exception {
        java.time.LocalDate d = java.time.LocalDate.of(2026, 12, 23);
        long j = d.toEpochDay() + 2440588;
        long nove = d.atTime(9, 0).atZone(java.time.ZoneId.systemDefault()).toInstant().toEpochMilli();
        AgendaFalsa.eventos = new Object[][] {{"Feriado", nove, 1, j, j, null, 1, null, null}, {"Ontem", nove, 1, j - 1, j - 1, null, 1, 1, 0}, {"Dentista", nove, 0, j, j, "Centro", 1, 1, 1}, {null, nove, 0, j + 1, j + 1, "", 1, 1, 0},
                {"Escondido", nove, 0, j, j, "", 0, 1, 0}, {"Cancelado", nove, 0, j, j, "", 1, 2, 0}, {"Recusado", nove, 0, j, j, "", 1, 1, 2}};
        Robolectric.setupContentProvider(AgendaFalsa.class, "com.android.calendar");
        String t = Agenda.ler(RuntimeEnvironment.getApplication(), d, 1);
        assertTrue(t, t.contains("• dia inteiro: Feriado") && t.contains("• 09:00: Dentista, em Centro"));
        assertFalse(t, t.contains("Ontem") || t.contains("Escondido") || t.contains("Cancelado") || t.contains("Recusado") || t.contains("sem título"));
        assertTrue(Agenda.ler(RuntimeEnvironment.getApplication(), d, 7).contains("(sem título)"));
        abrir(new Intent());
        pedir("o que tenho hoje?");
        assertTrue(cartao(), cartao().contains("não gravo nem envio"));
    }

    private org.robolectric.shadows.ShadowSpeechRecognizer motor() {
        shadowOf(android.os.Looper.getMainLooper()).idleFor(java.time.Duration.ofMillis(900));
        return org.robolectric.shadow.api.Shadow.extract(org.robolectric.shadows.ShadowSpeechRecognizer.getLatestSpeechRecognizer());
    }

    private static android.os.Bundle fala(String t) {
        android.os.Bundle b = new android.os.Bundle();
        b.putStringArrayList(android.speech.SpeechRecognizer.RESULTS_RECOGNITION, new java.util.ArrayList<>(List.of(t)));
        return b;
    }

    private void servicoDeVoz(String pacote) {
        android.content.pm.ResolveInfo r = new android.content.pm.ResolveInfo();
        r.serviceInfo = new android.content.pm.ServiceInfo();
        r.serviceInfo.packageName = pacote;
        r.serviceInfo.name = pacote + ".Voz";
        r.serviceInfo.exported = true;
        shadowOf(RuntimeEnvironment.getApplication().getPackageManager()).addResolveInfoForIntent(new Intent(android.speech.RecognitionService.SERVICE_INTERFACE), r);
    }

    private String botaoFalar() { return ((TextView) tela.findViewById(R.id.falar)).getText().toString(); }

    private void conversarPorVoz() {
        servicoDeVoz(RuntimeEnvironment.getApplication().getPackageName());
        servicoDeVoz("com.google.android.tts");
        shadowOf(RuntimeEnvironment.getApplication()).grantPermissions(android.Manifest.permission.RECORD_AUDIO);
        abrir(new Intent());
        ligarFala(false);
        tela.findViewById(R.id.falar).performClick();
        assertEquals("Parar", botaoFalar());
    }

    private org.robolectric.shadows.ShadowTextToSpeech fala() { return shadowOf(org.robolectric.shadows.ShadowTextToSpeech.getLastTextToSpeechInstance()); }

    private void ligarFala(boolean tem) {
        org.robolectric.shadows.ShadowTextToSpeech.addLanguageAvailability(new java.util.Locale("pt", "BR"));
        fala().getOnInitListener().onInit(tem ? android.speech.tts.TextToSpeech.SUCCESS : android.speech.tts.TextToSpeech.ERROR);
        org.robolectric.shadows.ShadowLooper.idleMainLooper();
    }

    /** Termina de falar e dá tempo de o microfone voltar. */
    private void passar() {
        for (int i = 0; i < 9; i++) shadowOf(android.os.Looper.getMainLooper()).idleFor(java.time.Duration.ofMillis(110));
    }

    private String dito() { return fala().getLastSpokenText(); }

    private void conversarFalando() {
        servicoDeVoz("com.google.android.tts");
        shadowOf(RuntimeEnvironment.getApplication()).grantPermissions(android.Manifest.permission.RECORD_AUDIO);
        abrir(new Intent());
        ligarFala(true);
        tela.findViewById(R.id.falar).performClick();
        passar();
    }

    private void ouvir(String t) {
        motor().triggerOnResults(fala(t));
        passar();
    }

    @Test public void respondeEmVozMasOPessoalEsperaOPedido() {
        android.content.Context c = RuntimeEnvironment.getApplication();
        assertTrue(Memoria.guardar(c, "meu sapato é 42"));
        conversarFalando();
        ouvir("bateria");
        assertTrue(dito(), dito().startsWith("Bateria em"));
        ouvir("o que você sabe sobre mim");
        assertTrue(ultima(), ultima().contains("sapato"));
        assertTrue(dito(), dito().startsWith("Está na tela"));
        ouvir("leia");
        assertTrue(dito(), dito().contains("sapato é 42"));
        assertTrue(Fala.escolher(c, Fala.NADA));
        ouvir("bateria");
        assertTrue("nada quer dizer nada", dito().contains("sapato"));
        assertTrue(Fala.escolher(c, Fala.TUDO));
        ouvir("bateria");
        ouvir("o que você sabe sobre mim");
        assertTrue(dito(), dito().contains("sapato é 42"));
    }

    /** Como quem disse "Quantum": o microfone fecha depois do pedido e só volta para ouvir o "sim". */
    private void chamado(String pedido) {
        VigiaVoz.deixarPedido(pedido);
        tela.onNewIntent(new Intent(TelaAssistente.ACAO_VOZ));
    }

    @Test public void microfoneAbertoSoParaOSimFechaComOCartao() {
        android.content.Context c = RuntimeEnvironment.getApplication();
        servicoDeVoz("com.google.android.tts");
        shadowOf(RuntimeEnvironment.getApplication()).grantPermissions(android.Manifest.permission.RECORD_AUDIO);
        ligarIa();
        abrir(new Intent());
        ligarFala(true);
        for (int botao : new int[] {R.id.fazer, R.id.cancelar}) {
            chamado("alarme às 7h30");
            passar();
            assertEquals("Parar", botaoFalar());
            org.robolectric.shadows.ShadowSpeechRecognizer m = motor();
            tela.findViewById(botao).performClick();
            passar();
            assertEquals("Falar", botaoFalar());
            m.triggerOnResults(fala("por que o mar é salgado"));
            passar();
            assertFalse(ultima(), ultima().contains("salgado") || ultima().contains("Pensando"));
        }
        assertEquals(0, Pedidos.quantos(c));
        while (saiu() != null) { }
        chamado("alarme às 7h30");
        passar();
        ouvir("sim");
        assertEquals("sem tocar em nada", AlarmClock.ACTION_SET_ALARM, saiu().getAction());
        // Enviar outra coisa enquanto o cartão é lido não abre o microfone.
        chamado("alarme às 7h30");
        pedir("bateria");
        passar();
        assertEquals("Falar", botaoFalar());
        chamado("alarme às 7h30");
        tela.findViewById(R.id.falar).performClick();
        passar();
        assertEquals("Parar a leitura não liga a conversa", "Falar", botaoFalar());
        assertTrue(cartaoAberto());
    }

    @Test public void respostaDoCartaoEInteira() {
        for (String t : new String[] {"sim", "Sim.", "pode fazer", "Quantum, sim"}) assertEquals(t, 1, TelaAssistente.simOuNao(t));
        for (String t : new String[] {"não", "não pode", "cancela"}) assertEquals(t, -1, TelaAssistente.simOuNao(t));
        for (String t : new String[] {"pode?", "sim?", "sim mas espera", "assim", "faz tempo"}) assertEquals(t, 0, TelaAssistente.simOuNao(t));
    }

    @Test public void soLeituraNaoPedeAutorizacao() {
        abrir(new Intent());
        pedir("que horas são e quanto é 15% de 200");
        assertFalse(cartaoAberto());
        assertTrue(ultima(), ultima().contains("30"));
        pedir("coloque um timer de 10 minutos e mostre minha agenda");
        assertFalse("não esconde a parte que não junta", cartaoAberto());
        assertTrue(ultima(), ultima().contains("um por vez"));
        pedir("leia");
        assertTrue(ultima(), ultima().contains("nada para eu ler"));
    }

    @Test public void digitadoContinuaCalado() {
        abrir(new Intent());
        ligarFala(true);
        pedir("bateria");
        assertNull(dito());
    }

    @Test public void vozQueNaoLigaNaoTravaAConversa() {
        servicoDeVoz("com.google.android.tts");
        shadowOf(RuntimeEnvironment.getApplication()).grantPermissions(android.Manifest.permission.RECORD_AUDIO);
        abrir(new Intent());
        tela.findViewById(R.id.falar).performClick();
        motor().triggerOnResults(fala("bateria"));
        shadowOf(android.os.Looper.getMainLooper()).idleFor(java.time.Duration.ofSeconds(6));
        assertFalse(((TextView) tela.findViewById(R.id.entrada)).getHint().toString().startsWith("Falando"));
        motor().triggerOnResults(fala("que horas são"));
        assertTrue(ultima(), ultima().contains(":"));
    }

    @Test public void semLeituraDoCartaoSoToque() {
        conversarFalando();
        Fala.escolher(tela, Fala.NADA);
        org.robolectric.shadows.ShadowSpeechRecognizer antes = motor();
        ouvir("alarme às 7h30");
        assertTrue(cartaoAberto());
        antes.triggerOnResults(fala("sim"));
        passar();
        assertNull(saiu());
        assertTrue(cartaoAberto());
    }

    @Test public void pedidosLocaisNaoVaoParaPerguntasAbertas() {
        abrir(new Intent());
        for (String t : new String[]{"desligue o modo de chamada por voz", "libere o acesso a todos os apps"}) {
            assertFalse(Aparelho.leituraPublica(Interprete.entender(t).tipo));
        }
        pedir("libere o acesso a todos os apps");
        assertTrue(ultima().contains("um app por vez"));
        pedir("desligue o modo de chamada por voz");
        assertTrue(cartaoAberto());
        assertTrue(cartao().contains("Desligar a chamada por voz"));
    }

    @Test public void simFaladoValeSoNasSimples() {
        conversarFalando();
        ouvir("alarme às 7h30");
        assertTrue(cartaoAberto());
        assertTrue(dito(), dito().contains("Diga sim"));
        assertNull(saiu());
        ouvir("sim, eu falei com ela ontem");
        assertNull("frase comprida não é resposta", saiu());
        ouvir("sim");
        assertEquals(AlarmClock.ACTION_SET_ALARM, saiu().getAction());
        assertFalse(cartaoAberto());
        for (String t : new String[] {"ligar para 190", "mandar mensagem dizendo já chego", "guarde que meu carro é azul", "ligue a lanterna e guarde que meu carro é azul"}) {
            org.robolectric.shadows.ShadowSpeechRecognizer m = motor();
            motor().triggerOnResults(fala(t));
            passar();
            assertTrue(t + ": " + ultima(), cartaoAberto());
            assertFalse(t + dito(), dito().contains("Diga sim"));
            m.triggerOnResults(fala("sim"));
            passar();
            assertNull(t, saiu());
            assertTrue(t, cartaoAberto());
            tela.findViewById(R.id.cancelar).performClick();
            passar();
        }
        assertTrue(Memoria.todas(tela).isEmpty());
    }

    @Test public void naoFaladoCancelaEBloqueadoNaoAceita() {
        conversarFalando();
        ouvir("abrir a câmera e aumente o volume");
        tela.findViewById(R.id.cancelar).performClick();
        passar();
        ouvir("alarme às 7h30");
        ouvir("não");
        assertFalse(cartaoAberto());
        assertNull(saiu());
        ouvir("alarme às 7h30");
        shadowOf(tela.getSystemService(android.app.KeyguardManager.class)).setKeyguardLocked(true);
        ouvir("sim");
        assertNull(saiu());
        assertTrue(cartaoAberto());
        shadowOf(tela.getSystemService(android.app.KeyguardManager.class)).setKeyguardLocked(false);
    }

    @Test public void variasTarefasComUmaAutorizacao() {
        abrir(new Intent());
        pedir("coloque um timer de 10 minutos, abra a câmera e me lembre de comprar pão amanhã às 15h");
        assertTrue(ultima() + cartao(), cartao().contains("1. Iniciar um timer") && cartao().contains("2. Criar um lembrete") && cartao().contains("3. Abrir a câmera"));
        assertNull(saiu());
        shadowOf((android.app.NotificationManager) tela.getSystemService(android.content.Context.NOTIFICATION_SERVICE)).setNotificationsEnabled(true);
        shadowOf(RuntimeEnvironment.getApplication()).grantPermissions(android.Manifest.permission.POST_NOTIFICATIONS);
        tela.findViewById(R.id.fazer).performClick();
        assertEquals(1, Lembretes.todos(tela).size());
        // A última que abriu aparece por cima.
        Intent camera = saiu(), timer = saiu();
        assertEquals(AlarmClock.ACTION_SET_TIMER, timer.getAction());
        assertTrue(timer.getBooleanExtra(AlarmClock.EXTRA_SKIP_UI, false));
        assertEquals(android.provider.MediaStore.INTENT_ACTION_STILL_IMAGE_CAMERA, camera.getAction());
        tela.findViewById(R.id.fazer).performClick();
        assertNull("o mesmo sim não vale duas vezes", saiu());
        pedir("abra a câmera e toque Legião Urbana");
        assertFalse(cartaoAberto());
        assertTrue(ultima(), ultima().contains("uma tela por pedido"));
        pedir("ligue a lanterna e guarde que minha senha é 1234");
        assertFalse(cartaoAberto());
        assertTrue(Memoria.todas(tela).isEmpty());
    }

    @Test public void entendeColoqueEMarque() {
        assertEquals(Pedido.Tipo.TIMER, Interprete.entender("coloque um timer de 10 minutos").tipo);
        assertEquals(Pedido.Tipo.ALARME, Interprete.entender("coloque um alarme às 7h").tipo);
        assertEquals(Pedido.Tipo.AGENDA, Interprete.entender("marque dentista amanhã às 15h").tipo);
        assertEquals(Pedido.Tipo.PESQUISA, Interprete.entender("busque pão de queijo").tipo);
    }

    @Test public void separaSoQuandoCadaParteETarefa() {
        assertNull(Varios.entender("me lembre de comprar pão e ligar para a Ana às 15h"));
        assertNull(Varios.entender("mande mensagem dizendo já chego e ligue a lanterna"));
        assertNull(Varios.entender("guarde que comprei pão e ligue a lanterna"));
        assertNull(Varios.entender("por que o céu é azul e como está o tempo?"));
        assertNull(Varios.entender("no YouTube, pesquise pão e toque em Pesquisar"));
        assertNull(Varios.entender("ligue a lanterna"));
        assertNull(Varios.entender("avise a Ana que cheguei e ligue a lanterna"));
        assertEquals(3, Varios.entender("Quantum, desliga a lanterna, abaixa o volume e me diz que horas são").tarefas.size());
        assertEquals(2, Varios.entender("pausa a música e depois coloca um alarme às 7").tarefas.size());
        Varios.Lista l = Varios.entender("ligue a lanterna e mande mensagem dizendo já chego e abra a porta");
        assertEquals("já chego e abra a porta", l.tarefas.get(1).texto);
        assertNotNull(Varios.entender("ligue a lanterna e esqueça tudo").motivo);
        assertNotNull(Varios.entender("ligue a lanterna e responda a Ana dizendo oi").motivo);
    }

    @Test public void oQueSeOuveNaoTemMarcasNemPassaDoLimite() {
        assertEquals("Lista. um. dois veja um link", Fala.limpar("**Lista**\n• um\n• dois veja https://a.b/c"));
        String longo = Fala.limpar("Uma frase comum. ".repeat(200));
        assertTrue(longo.length() < Fala.MAX + 40 && longo.endsWith("comum. O resto está na tela."));
    }

    @Test public void conversaPorVozExplicaAntesDePedirOMicrofone() {
        servicoDeVoz("com.google.android.tts");
        shadowOf(RuntimeEnvironment.getApplication()).denyPermissions(android.Manifest.permission.RECORD_AUDIO);
        abrir(new Intent());
        tela.findViewById(R.id.falar).performClick();
        assertTrue(cartao(), cartao().contains("direto para a IA") && cartao().contains("não gravo o som"));
        assertEquals("Falar", botaoFalar());
        assertNull(org.robolectric.shadows.ShadowSpeechRecognizer.getLatestSpeechRecognizer());
    }

    @Test public void conversaPorVozOuveDeNovoESoGuardaOQuePode() {
        android.content.Context c = RuntimeEnvironment.getApplication();
        assertEquals(0, Pedidos.quantos(c));
        conversarPorVoz();
        motor().triggerOnResults(fala("que horas são"));
        motor().triggerOnResults(fala("bateria"));
        assertEquals("ouviu duas vezes sem toque", 2, Pedidos.quantos(c));
        assertTrue(Pedidos.tudo(c), Pedidos.tudo(c).contains("\"texto\":\"bateria\"") && Pedidos.tudo(c).contains("\"entendido\":\"BATERIA\""));
        motor().triggerOnResults(fala("meu CPF é 123.456.789-09"));
        motor().triggerOnResults(fala("guarde que meu sapato é 42"));
        assertTrue("memória continua pedindo o toque", cartaoAberto());
        assertEquals(2, Pedidos.quantos(c));
        tela.findViewById(R.id.cancelar).performClick();
        motor().triggerOnResults(fala("parar"));
        assertEquals("Falar", botaoFalar());
        assertTrue(Pedidos.apagar(c));
        assertEquals(0, Pedidos.quantos(c));
        pedir("bateria");
        assertEquals("digitado não entra", 0, Pedidos.quantos(c));
    }

    @Test public void conversaPorVozMandaAPerguntaDiretoMasNaoATela() {
        ligarIa();
        conversarPorVoz();
        motor().triggerOnResults(fala("por que o céu é azul?"));
        assertFalse("sem cartão", cartaoAberto());
        assertEquals("Pensando…", ultima());
    }

    @Test public void conversaPorVozNaoMandaRecadoNemDigitadoNemMemoriaSemCartao() {
        ligarIa();
        android.content.Context c = RuntimeEnvironment.getApplication();
        conversarPorVoz();
        for (String x : new String[] {"avisa a Ana que o exame deu positivo", "preciso avisar a Ana que estou no hospital", "procure na memória o diagnóstico da minha mãe"}) {
            motor().triggerOnResults(fala(x));
            assertTrue(x, cartao().startsWith("Enviar para a IA") && cartaoAberto());
            tela.findViewById(R.id.cancelar).performClick();
        }
        for (String x : new String[] {"mande mensagem para Ana que estou grávida", "me lembre de tomar o remédio do HIV às 15h"}) {
            motor().triggerOnResults(fala(x));
            if (cartaoAberto()) tela.findViewById(R.id.cancelar).performClick();
        }
        pedir("por que o mar é salgado?");
        assertTrue("digitado continua com cartão", cartaoAberto());
        assertEquals("", Pedidos.tudo(c));
    }

    @Test public void conversaPorVozPausaNaHoraEDesligaNaPausaLonga() {
        conversarPorVoz();
        org.robolectric.shadows.ShadowSpeechRecognizer m = motor();
        pedir("ligar para 190");
        assertTrue("o cartão solta o microfone na hora", m.isDestroyed());
        assertEquals("Parar", botaoFalar());
        shadowOf(android.os.Looper.getMainLooper()).idleFor(java.time.Duration.ofMillis(Ouvido.SILENCIO_MS + 1000));
        assertEquals("Falar", botaoFalar());
        assertTrue("o cartão não se perde", cartaoAberto());
    }

    @Test public void conversaPorVozDesligaSemToque() {
        conversarPorVoz();
        for (int i = 0; i < 20 && botaoFalar().equals("Parar"); i++) {
            motor().triggerOnResults(fala("bateria"));
            shadowOf(android.os.Looper.getMainLooper()).idleFor(java.time.Duration.ofMinutes(1));
        }
        assertEquals("Falar", botaoFalar());
        assertTrue(ultima(), ultima().contains("15 minutos sem um toque"));
    }

    @Test public void conversaPorVozComTextoDaTelaUsaCartao() {
        ligarIa();
        TextoDaTela.deixar(TextoDaTela.montar("da tela (com.exemplo)", List.of("Reunião às 10h")));
        servicoDeVoz("com.google.android.tts");
        shadowOf(RuntimeEnvironment.getApplication()).grantPermissions(android.Manifest.permission.RECORD_AUDIO);
        abrir(new Intent(TelaAssistente.ACAO_CHAMADO));
        tela.findViewById(R.id.falar).performClick();
        motor().triggerOnResults(fala("resuma isto"));
        assertTrue(cartao(), cartao().contains("Reunião às 10h"));
    }

    @Test public void conversaPorVozParaAoSairENoSilencio() {
        conversarPorVoz();
        org.robolectric.shadows.ShadowSpeechRecognizer m = motor();
        tela.onStop();
        assertTrue("soltou o microfone", m.isDestroyed());
        assertEquals("Falar", botaoFalar());
        tela.onStart();
        tela.findViewById(R.id.falar).performClick();
        assertEquals("Parar", botaoFalar());
        for (int i = 0; i < 13; i++) {
            motor().triggerOnReadyForSpeech(new android.os.Bundle());
            shadowOf(android.os.Looper.getMainLooper()).idleFor(java.time.Duration.ofSeconds(10));
        }
        assertEquals("Falar", botaoFalar());
        assertTrue(ultima(), ultima().contains("2 minutos em silêncio"));
    }

    @Test public void conversaPorVozTrocaDeMotorEDesisteDepoisDeFalhas() {
        org.robolectric.shadows.ShadowSpeechRecognizer.setIsOnDeviceRecognitionAvailable(true);
        conversarPorVoz();
        motor().triggerOnError(android.speech.SpeechRecognizer.ERROR_LANGUAGE_UNAVAILABLE);
        assertEquals("tenta o serviço de voz", "Parar", botaoFalar());
        for (int i = 0; i < 4; i++) {
            assertEquals("Parar", botaoFalar());
            shadowOf(android.os.Looper.getMainLooper()).idleFor(java.time.Duration.ofSeconds(5));
            motor().triggerOnError(android.speech.SpeechRecognizer.ERROR_NETWORK);
        }
        assertEquals("Falar", botaoFalar());
        assertTrue(ultima(), ultima().contains("não está respondendo"));
    }

    @Test public void conversaPorVozEsperaMaisACadaFalha() {
        conversarPorVoz();
        for (int i = 0; i < 2; i++) {
            motor().triggerOnError(android.speech.SpeechRecognizer.ERROR_RECOGNIZER_BUSY);
            shadowOf(android.os.Looper.getMainLooper()).idleFor(java.time.Duration.ofSeconds(4));
        }
        org.robolectric.shadows.ShadowSpeechRecognizer m = motor();
        m.triggerOnError(android.speech.SpeechRecognizer.ERROR_RECOGNIZER_BUSY);
        shadowOf(android.os.Looper.getMainLooper()).idleFor(java.time.Duration.ofMillis(1500));
        assertTrue("ainda não insistiu", motor().isDestroyed());
        shadowOf(android.os.Looper.getMainLooper()).idleFor(java.time.Duration.ofSeconds(2));
        assertTrue("tentou de novo", !motor().isDestroyed());
        motor().triggerOnResults(fala("obrigado"));
        assertEquals("De nada.", ultima());
        assertEquals("Parar", botaoFalar());
    }

    @Test public void conversaPorVozDesisteDeServicoMudoOuQueRecusaNaHora() {
        conversarPorVoz();
        shadowOf(android.os.Looper.getMainLooper()).idleFor(java.time.Duration.ofSeconds(80));
        assertEquals("Falar", botaoFalar());
        assertTrue(ultima(), ultima().contains("não está respondendo"));
        tela.findViewById(R.id.falar).performClick();
        assertEquals("Parar", botaoFalar());
        for (int i = 0; i < 100 && botaoFalar().equals("Parar"); i++) {
            shadowOf(android.os.Looper.getMainLooper()).idleFor(java.time.Duration.ofMillis(100));
            org.robolectric.shadows.ShadowSpeechRecognizer m = org.robolectric.shadow.api.Shadow.extract(org.robolectric.shadows.ShadowSpeechRecognizer.getLatestSpeechRecognizer());
            if (!m.isDestroyed()) m.triggerOnError(android.speech.SpeechRecognizer.ERROR_NO_MATCH);
        }
        assertEquals("não fica em laço", "Falar", botaoFalar());
    }

    @Test public void conversaPorVozSoDizOuvindoQuandoEstaPronta() {
        conversarPorVoz();
        android.widget.EditText campo = tela.findViewById(R.id.entrada);
        org.robolectric.shadows.ShadowSpeechRecognizer m = motor();
        assertEquals("Um instante…", campo.getHint().toString());
        m.triggerOnReadyForSpeech(new android.os.Bundle());
        assertEquals("Ouvindo…", campo.getHint().toString());
        m.triggerOnError(android.speech.SpeechRecognizer.ERROR_NETWORK);
        assertEquals("a espera não finge que ouve", "Um instante…", campo.getHint().toString());
        shadowOf(android.os.Looper.getMainLooper()).idleFor(java.time.Duration.ofSeconds(2));
        motor().triggerOnRmsChanged(1f);
        assertEquals("som chegando já é microfone aberto", "Ouvindo…", campo.getHint().toString());
        motor().triggerOnResults(fala("chega"));
        assertEquals("Falar", botaoFalar());
    }

    private String esperar(String trecho) throws Exception {
        for (int i = 0; i < 200 && !ultima().contains(trecho); i++) {
            Thread.sleep(10);
            shadowOf(android.os.Looper.getMainLooper()).idle();
        }
        return ultima();
    }

    @Test public void meuDiaJuntaTudoSemIaESemMostrarMensagens() throws Exception {
        ligarIa();
        android.app.Application c = RuntimeEnvironment.getApplication();
        shadowOf(c).denyPermissions(android.Manifest.permission.READ_CALENDAR);
        abrir(new Intent());
        pedir("como está meu dia?");
        String t = esperar("Seu dia");
        assertTrue(t, t.contains("Agenda de hoje: ainda sem acesso") && t.contains("Lembretes de hoje: nenhum") && t.contains("Notificações abertas: ainda sem acesso"));
        assertFalse(cartaoAberto());

        java.time.LocalDate d = java.time.LocalDate.now();
        long j = d.toEpochDay() + 2440588;
        AgendaFalsa.eventos = new Object[][] {{"Dentista", d.atTime(9, 0).atZone(java.time.ZoneId.systemDefault()).toInstant().toEpochMilli(), 0, j, j, "", 1, 1, 1}};
        Robolectric.setupContentProvider(AgendaFalsa.class, "com.android.calendar");
        shadowOf(c).grantPermissions(android.Manifest.permission.READ_CALENDAR);
        liberarAvisos();
        servico(aviso("Ana", "segredo da Ana", null), aviso("Bia", "oi", null));
        long meiaNoite = d.plusDays(1).atStartOfDay(java.time.ZoneId.systemDefault()).toInstant().toEpochMilli();
        assertTrue(Lembretes.criar(c, meiaNoite - 1, "remédio"));
        assertTrue(Lembretes.criar(c, meiaNoite, "só amanhã"));
        abrir(new Intent());
        pedir("como está meu dia?");
        t = esperar("Seu dia");
        assertTrue(t, t.contains("• 09:00: Dentista") && t.contains(": remédio") && t.contains("(2)."));
        assertFalse(t, t.contains("segredo da Ana") || t.contains("só amanhã"));
        assertFalse(cartaoAberto());
    }

    @Test public void memoriaSoComOFazerENuncaVaiParaAIa() {
        ligarIa();
        android.content.Context c = RuntimeEnvironment.getApplication();
        abrir(new Intent());
        pedir("guarde que meu sapato é 42");
        assertEquals(0, Memoria.todas(c).size());
        tela.findViewById(R.id.fazer).performClick();
        assertEquals(1, Memoria.todas(c).size());
        pedir("guarde que meu sapato é 42");
        assertFalse(cartaoAberto());
        pedir("guarde que o carro é prata");
        tela.findViewById(R.id.fazer).performClick();
        pedir("qual é o número do meu sapato?");
        assertTrue(ultima(), ultima().contains("• meu sapato é 42"));
        assertFalse(ultima(), ultima().contains("prata"));
        assertFalse("a memória já respondeu", cartaoAberto());
        pedir("perguntar à IA");
        assertTrue(cartao(), cartao().contains("qual é o número do meu sapato?"));
        assertTrue(cartao(), cartao().startsWith("Enviar para a IA"));
        assertFalse("a nota não vai junto", cartao().contains("42"));
        pedir("o que você sabe sobre buracos negros?");
        assertTrue(cartao(), cartao().contains("buracos negros"));
        assertFalse(cartao(), cartao().contains("42") || cartao().contains("prata"));
        pedir("esqueça o sapato");
        assertTrue(cartao(), cartao().contains("42") && !cartao().contains("prata"));
        assertEquals(2, Memoria.todas(c).size());
        tela.findViewById(R.id.fazer).performClick();
        assertEquals(1, Memoria.todas(c).size());
        assertEquals("o carro é prata", Memoria.todas(c).get(0).texto);
    }

    @Test public void memoriaRecusaSegredo() {
        abrir(new Intent());
        for (String x : new String[] {"a senha do wifi é casa5", "meu CPF é 123.456.789-09", "o cartão é 4111 1111 1111 1111", "o PIN é 1234", "meu CPF é 123-456-789-09", "123.456.789.09", "123.456.789 - 09", "12345678909", "o cartão 4111.1111.1111.1111", "o cartão 4111  1111  1111  1111", "o código do cofre é 4321"}) {
            pedir("guarde que " + x);
            assertFalse(x, cartaoAberto());
            assertTrue(ultima(), ultima().startsWith("Não guardo isso"));
        }
        for (String x : new String[] {"11 91234-5678", "+55 11 91234-5678", "(11) 3234-5678"}) {
            pedir("guarde que o telefone da Ana é " + x);
            assertTrue(x, cartaoAberto());
        }
    }

    @Test public void perguntasSobreEleAchamANota() {
        android.content.Context c = RuntimeEnvironment.getApplication();
        ligarIa();
        for (String x : new String[] {"meu nome é Flávio", "o nome do cachorro é Rex", "a Ana mora em Santos", "eu moro em Goiânia", "o número da casa é 12", "o aniversário da Ana é 5 de maio"}) Memoria.guardar(c, x);
        abrir(new Intent());
        for (String x : new String[] {"Qual é meu nome", "qual é o meu nome?", "como eu me chamo?", "como é meu nome", "você sabe meu nome?", "quem sou eu?"}) {
            pedir(x);
            assertTrue(x + ": " + ultima(), ultima().contains("• meu nome é Flávio") && !ultima().contains("Rex"));
        }
        pedir("onde eu moro?");
        assertTrue(ultima(), ultima().contains("Goiânia") && !ultima().contains("Santos"));
        pedir("onde a Ana mora?");
        assertTrue(ultima(), ultima().contains("Santos"));
        pedir("qual é o nome do cachorro?");
        assertTrue(ultima(), ultima().contains("Rex") && !ultima().contains("Flávio"));
        pedir("como funciona um motor?");
        assertTrue("pergunta comum continua indo para a IA", cartaoAberto());
    }

    @Test public void contaNaoUsaCartaoEMusicaUsa() {
        ligarIa();
        abrir(new Intent());
        pedir("quanto é 15% de 200?");
        assertEquals("15% de 200 = 30", ultima());
        assertFalse(cartaoAberto());
        for (String[] x : new String[][] {{"pausar a música", "Pausar"}, {"toca Legião Urbana", "Legião Urbana"}, {"tira uma foto", "Quem tira a foto é você"}, {"aumenta o brilho", "Quem muda é você"}}) {
            pedir(x[0]);
            assertTrue(x[0], cartaoAberto() && cartao().contains(x[1]));
        }
        tela.findViewById(R.id.fazer).performClick();
        assertEquals(android.provider.Settings.ACTION_DISPLAY_SETTINGS, shadowOf(tela).getNextStartedActivity().getAction());
        pedir("pausar a música");
        tela.findViewById(R.id.fazer).performClick();
        assertEquals(android.view.KeyEvent.KEYCODE_MEDIA_PAUSE, shadowOf((android.media.AudioManager) tela.getSystemService(android.content.Context.AUDIO_SERVICE)).getDispatchedMediaKeyEvents().get(0).getKeyCode());
    }

    @Test public void perguntasComunsAchamANota() {
        android.content.Context c = RuntimeEnvironment.getApplication();
        for (String x : new String[] {"a chave do carro está na gaveta", "o aniversário da Ana é 5 de maio", "a TV é da sala"}) Memoria.guardar(c, x);
        assertEquals("a chave do carro está na gaveta", Memoria.sobre(c, "onde deixei a chave do carro?").get(0).texto);
        assertEquals("o aniversário da Ana é 5 de maio", Memoria.sobre(c, "quando a Ana faz aniversário?").get(0).texto);
        assertEquals("a TV é da sala", Memoria.sobre(c, "a TV").get(0).texto);
        assertEquals(0, Memoria.sobre(c, "onde está?").size());
        abrir(new Intent());
        assertTrue("nenhum assistente lê esta tela", tela.findViewById(R.id.raiz) instanceof TelaReservada);
        pedir("Quantum, onde deixei a chave do carro?");
        assertTrue(ultima(), ultima().contains("gaveta"));
    }

    @Test public void resumoCanceladoNaoAcompanhaAPerguntaSeguinte() {
        ligarIa();
        liberarAvisos();
        servico(aviso("Ana", "particular", null));
        abrir(new Intent());
        pedir("resumir as notificações");
        pedir("por que o céu é azul?");
        assertFalse(cartao().contains("particular"));
    }

    @Test public void atualizacaoQuePedeToqueEsperaOFazer() {
        Atualizador.pedirToque(new Intent("x.CONFIRMAR"));
        abrir(new Intent());
        assertTrue(cartao().contains("versão nova"));
        assertNull(saiu());
        tela.findViewById(R.id.fazer).performClick();
        assertEquals("x.CONFIRMAR", saiu().getAction());
        assertNull(Atualizador.verConfirmacao());
        Atualizador.pedirToque(new Intent("x.CONFIRMAR"));
        abrir(new Intent());
        tela.findViewById(R.id.cancelar).performClick();
        assertNull(Atualizador.verConfirmacao());
        assertNull(saiu());
    }

    @Test public void cancelarConfirmacaoRecebidaEmSegundoPlanoPermiteTentarDeNovo() throws Exception {
        java.io.File f = java.io.File.createTempFile("atualizacao", ".apk", RuntimeEnvironment.getApplication().getCacheDir());
        java.nio.file.Files.write(f.toPath(), new byte[] {1, 2, 3});
        abrir(new Intent());
        tela.guardarAtualizacao(f, 99);
        tela.oferecerTroca();
        tela.findViewById(R.id.fazer).performClick();
        Atualizador.FILA.submit(() -> {}).get();
        tela.onStop();
        Atualizador.entregou(99);
        new Atualizador.Resultado().onReceive(tela, new Intent().putExtra("sessao", 99)
                .putExtra(android.content.pm.PackageInstaller.EXTRA_STATUS, android.content.pm.PackageInstaller.STATUS_PENDING_USER_ACTION)
                .putExtra(Intent.EXTRA_INTENT, new Intent("confirmar.instalacao")));
        tela.onStart();
        assertTrue(cartao().contains("pede um toque"));
        tela.findViewById(R.id.cancelar).performClick();
        java.io.File outra = java.io.File.createTempFile("atualizacao", ".apk", RuntimeEnvironment.getApplication().getCacheDir());
        tela.guardarAtualizacao(outra, 99);
        tocar("Mais");
        tocar("Ajustes");
        tocar("Procurar atualização");
        assertTrue(cartao().contains("Toque em Atualizar"));
        assertTrue(outra.exists());
    }

    @Test public void voltaAProcurarVersaoEmDezMinutos() {
        assertTrue(TelaAssistente.horaDeProcurar(5, 0));
        assertFalse(TelaAssistente.horaDeProcurar(1 + 9 * 60_000L, 1));
        assertTrue(TelaAssistente.horaDeProcurar(1 + 10 * 60_000L, 1));
    }

    @Test public void adiarAtualizacaoESairPreservaOApp() throws Exception {
        java.io.File f = java.io.File.createTempFile("atualizacao", ".apk", RuntimeEnvironment.getApplication().getCacheDir());
        java.nio.file.Files.write(f.toPath(), new byte[] {1, 2, 3});
        abrir(new Intent());
        tela.guardarAtualizacao(f, 99);
        tela.oferecerTroca();
        tela.findViewById(R.id.cancelar).performClick();
        tela.onStop();
        Atualizador.FILA.submit(() -> {}).get();
        assertTrue("adiar e sair não entregam o APK ao Android", f.exists());
    }

    @Test public void respostaDaIaSemAsteriscos() {
        CharSequence r = TextoRico.montar("# Resumo\n1. **Google – “Dados”**\n   - **Ação:** ver\n* 2 * 3 = 6 e 2**3");
        assertEquals("Resumo\n1. Google – “Dados”\n   • Ação: ver\n• 2 * 3 = 6 e 2**3", r.toString());
        assertEquals(3, ((android.text.Spanned) r).getSpans(0, r.length(), android.text.style.StyleSpan.class).length);
    }

    @Test public void avisaUmaVezQueAtualizou() {
        android.content.Context c = RuntimeEnvironment.getApplication();
        assertNull("instalação nova não é atualização", new Atualizador(c).acabouDeAtualizar());
        c.getSharedPreferences("atualizacao", 0).edit().putLong("vista", -1).commit();
        assertNotNull(new Atualizador(c).acabouDeAtualizar());
        assertNull(new Atualizador(c).acabouDeAtualizar());
    }

    @Test public void falhasSaoContadasPorVersao() {
        android.content.Context c = RuntimeEnvironment.getApplication();
        Atualizador.anotarFalha(c, 4);
        Atualizador.anotarFalha(c, 4);
        assertEquals(2, new Atualizador(c).falhas(4));
        assertEquals(0, new Atualizador(c).falhas(5));
        Atualizador.anotarFalha(c, 5);
        assertEquals(1, new Atualizador(c).falhas(5));
    }

    @Test public void semIaEDadoPessoal() {
        abrir(new Intent());
        pedir("por que o céu é azul?");
        assertTrue(ultima().contains("ainda não está ligada"));
        ligarIa();
        pedir("meu CPF é 123.456.789-09, está certo?");
        assertFalse(cartaoAberto());
        assertTrue(ultima().contains("Não enviei"));
    }

    @Test public void captura() throws Exception {
        String destino = System.getProperty("quantum.captura");
        ligarIa();
        TextoDaTela.deixar(TextoDaTela.montar("da tela (com.exemplo.noticias)", List.of("Eclipse total do Sol será visto em agosto", "O fenômeno dura cerca de dois minutos.")));
        abrir(new Intent(TelaAssistente.ACAO_CHAMADO));
        pedir("resuma isto");
        shadowOf(android.os.Looper.getMainLooper()).idle();
        View v = tela.getWindow().getDecorView();
        assertNotNull(v);
        if (destino == null) return;
        android.graphics.Bitmap b = android.graphics.Bitmap.createBitmap(v.getWidth(), v.getHeight(), android.graphics.Bitmap.Config.ARGB_8888);
        v.draw(new android.graphics.Canvas(b));
        try (java.io.FileOutputStream f = new java.io.FileOutputStream(destino)) { b.compress(android.graphics.Bitmap.CompressFormat.PNG, 100, f); }
    }
}
