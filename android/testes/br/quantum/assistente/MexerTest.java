package br.quantum.assistente;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;
import static org.robolectric.Shadows.shadowOf;

import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.content.pm.ActivityInfo;
import android.content.pm.ApplicationInfo;
import android.content.pm.ResolveInfo;
import android.graphics.Rect;
import android.net.Uri;
import android.os.Looper;
import android.view.View;
import android.view.WindowManager;
import android.view.accessibility.AccessibilityNodeInfo;
import android.view.accessibility.AccessibilityWindowInfo;
import android.widget.LinearLayout;
import android.widget.TextView;
import br.quantum.assistente.Pedido.Tipo;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import org.junit.After;
import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.RuntimeEnvironment;
import org.robolectric.android.controller.ServiceController;
import org.robolectric.annotation.Config;
import org.robolectric.shadow.api.Shadow;
import org.robolectric.shadows.ShadowAccessibilityNodeInfo;
import org.robolectric.shadows.ShadowAccessibilityWindowInfo;

@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class MexerTest {
    private static final String APP = "com.spotify.music";
    private final Context c = RuntimeEnvironment.getApplication();
    private ServiceController<Mao> controle;
    private Mao mao;

    @Before public void ligar() {
        Mao.fila = Runnable::run;
        controle = Robolectric.buildService(Mao.class).create();
        mao = controle.get();
        mao.onServiceConnected();
        Mexer.liberar(c, APP, true);
    }

    @After public void desligar() { controle.destroy(); }

    // ---------------------------------------------------------------- frases

    private static String passos(String t) {
        Pedido p = Interprete.entender(t);
        assertEquals(t, Tipo.MEXER, p.tipo);
        List<Mexer.Passo> l = Mexer.passos(p.texto);
        return p.quem + ": " + l;
    }

    @Test public void entendeOsPassos() {
        assertEquals("Spotify: [Tocar em «Buscar»]", passos("no Spotify, toque em Buscar"));
        assertEquals("spotify: [Tocar em «buscar»]", passos("Quantum, no spotify toque em buscar."));
        assertEquals("Spotify: [Tocar em «Buscar»]", passos("clique em Buscar no Spotify"));
        assertEquals("Spotify: [Tocar em «Buscar», Escrever «Legião Urbana», Apertar a tecla de confirmar do teclado]",
                passos("no Spotify, toque em Buscar, digite Legião Urbana e confirme"));
        assertEquals("WhatsApp: [Tocar em «Ana», Escrever «chego às 10, e volte logo» no campo «Mensagem», Tocar em «Enviar»]",
                passos("abra o WhatsApp e toque em Ana, depois digite \"chego às 10, e volte logo\" no campo Mensagem e aperte o botão Enviar"));
        assertEquals("notas: [Rolar para baixo, Rolar para cima, Voltar uma tela]", passos("no app de notas role para baixo, suba e volte"));
        assertNull("na dúvida, nenhum passo", Mexer.passos("toque em Buscar e volte logo"));
        assertNull(Mexer.passos("role, role, role, role, role, role, role"));
    }

    @Test public void naoConfundeComOutrosPedidos() {
        String[][] f = {{"toque Legião Urbana", "TOCAR"}, {"abrir o WhatsApp", "ABRIR_APP"}, {"o que é clique em marketing?", "PERGUNTA"}, {"no Brasil chove muito", "PERGUNTA"},
                {"liberar espaço no celular", "PERGUNTA"}, {"responder a Ana no WhatsApp: já chego", "RESPONDER"}, {"me lembre de sair às 15h", "LEMBRAR"}, {"voltar a música", "MUSICA"},
                {"tirar uma foto", "CAMERA"}, {"remover os lembretes", "LEMBRETES_APAGAR"}, {"como tocar em uma banda?", "PERGUNTA"}, {"guarde que no Spotify toque em Buscar", "GUARDAR"}};
        for (String[] x : f) assertEquals(x[0], x[1], Interprete.entender(x[0]).tipo.name());
        Object[][] l = {{"liberar o app Spotify", "spotify", 1}, {"liberar o Spotify para você mexer", "spotify", 1}, {"tirar o Spotify da lista", "spotify", 0}, {"bloquear o app Spotify", "spotify", 0}, {"apps liberados", "", -1}};
        for (Object[] x : l) {
            Pedido p = Interprete.entender((String) x[0]);
            assertEquals((String) x[0], Tipo.LIBERAR, p.tipo);
            assertEquals(x[1], p.quem);
            assertEquals(x[2], p.a);
        }
        assertFalse("o que ele manda escrever não vira treino", Pedidos.serve(Interprete.entender("no Spotify, digite oi"), "no Spotify, digite oi"));
    }

    @Test public void senhaBancoECompraFicamFora() {
        for (String t : new String[] {"toque em Pagar", "digite 1234 no campo Senha", "toque em Finalizar compra", "digite minha s3nha", "toque em Pix"}) assertNotNull(t, Mexer.motivoDosPassos(Mexer.passos(t)));
        assertNull(Mexer.motivoDosPassos(Mexer.passos("toque em Buscar e digite Legião Urbana")));
        String[][] apps = {{"com.nu.production", "Nubank"}, {"com.itau", "Itaú"}, {"com.mercadolibre", "Mercado Livre"}, {"com.android.vending", "Play Store"}, {"com.android.settings", "Configurações"},
                {"br.com.brainweb.ifood", "iFood"}, {"com.x8bit.bitwarden", "Bitwarden"}, {"com.exemplo.abc", "Banco Novo"}, {"com.exemplo.abc", "Minha Loja"}, {"com.google.android.permissioncontroller", "Permissões"}, {c.getPackageName(), "QUANTUM"}};
        for (String[] a : apps) assertNotNull(a[1], Mexer.motivoDoApp(c, a[0], a[1]));
        for (String[] a : new String[][] {{APP, "Spotify"}, {"com.whatsapp", "WhatsApp"}, {"com.google.android.youtube", "YouTube"}, {"com.google.android.keep", "Google Keep"}}) assertNull(a[1], Mexer.motivoDoApp(c, a[0], a[1]));
        ResolveInfo r = new ResolveInfo();
        r.activityInfo = new ActivityInfo();
        r.activityInfo.packageName = "org.navegador";
        r.activityInfo.name = "x";
        shadowOf(c.getPackageManager()).addResolveInfoForIntent(new Intent(Intent.ACTION_VIEW, Uri.parse("https://example.com/")).addCategory(Intent.CATEGORY_BROWSABLE), r);
        assertTrue(Mexer.motivoDoApp(c, "org.navegador", "Raposa").contains("navegadores"));
    }

    // ---------------------------------------------------------------- uma tela de mentira

    private static AccessibilityNodeInfo no(String texto, boolean clicavel, AccessibilityNodeInfo... filhos) {
        AccessibilityNodeInfo n = AccessibilityNodeInfo.obtain();
        n.setVisibleToUser(true);
        n.setEnabled(true);
        n.setClickable(clicavel);
        n.setText(texto);
        n.setPackageName(APP);
        n.setClassName("android.view.View");
        n.setBoundsInScreen(new Rect(0, 0, 100, 50));
        for (AccessibilityNodeInfo f : filhos) ((ShadowAccessibilityNodeInfo) Shadow.extract(n)).addChild(f);
        return n;
    }

    private static AccessibilityNodeInfo campo(String dica) {
        AccessibilityNodeInfo n = no("", true);
        n.setHintText(dica);
        n.setEditable(true);
        return n;
    }

    private static AccessibilityWindowInfo janela(AccessibilityNodeInfo raiz, boolean foco) {
        AccessibilityWindowInfo w = Shadow.newInstanceOf(AccessibilityWindowInfo.class);
        ShadowAccessibilityWindowInfo s = Shadow.extract(w);
        s.setType(AccessibilityWindowInfo.TYPE_APPLICATION);
        s.setFocused(foco);
        raiz.setBoundsInScreen(new Rect(0, 0, 1000, 2000));
        s.setRoot(raiz);
        return w;
    }

    private void tela(AccessibilityNodeInfo raiz) { shadowOf(mao).setWindows(List.of(janela(raiz, true))); }

    private static List<Integer> feito(AccessibilityNodeInfo n) { return ((ShadowAccessibilityNodeInfo) Shadow.extract(n)).getPerformedActions(); }

    private static void passar(long ms) { shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMillis(ms)); }

    private View cartao() {
        for (View v : shadowOf((WindowManager) mao.getSystemService(Context.WINDOW_SERVICE)) == null ? List.<View>of() : janelas()) if (v.findViewById(R.id.maoTexto) != null) return v;
        return null;
    }

    private List<View> janelas() {
        List<View> r = new ArrayList<>();
        for (View v : ((org.robolectric.shadows.ShadowWindowManagerImpl) Shadow.extract(mao.getSystemService(Context.WINDOW_SERVICE))).getViews()) r.add(v);
        return r;
    }

    private String texto() { return ((TextView) cartao().findViewById(R.id.maoTexto)).getText().toString(); }

    private boolean temFazer() { return cartao().findViewById(R.id.maoFazer).getVisibility() == View.VISIBLE; }

    private void fazer() { cartao().findViewById(R.id.maoFazer).performClick(); }

    private void comecar(String passos) { assertTrue(Mao.comecar(APP, "Spotify", Mexer.passos(passos), false)); }

    // ---------------------------------------------------------------- agir

    @Test public void soTocaDepoisDoFazer() {
        AccessibilityNodeInfo texto = no("Buscar", false), botao = no(null, true, texto);
        tela(no(null, false, no("Início", true), botao));
        comecar("toque em Buscar");
        assertTrue("Parar à vista desde o começo", cartao().findViewById(R.id.maoParar).isShown() || cartao().findViewById(R.id.maoParar).getVisibility() == View.VISIBLE);
        assertFalse(temFazer());
        passar(500);
        assertTrue(texto(), texto().startsWith("Tocar em «Buscar»?"));
        fazer();
        assertTrue("toque rápido demais não vale", feito(botao).isEmpty());
        passar(800);
        assertTrue(feito(botao).isEmpty());
        fazer();
        passar(100);
        assertEquals(List.of(AccessibilityNodeInfo.ACTION_CLICK), feito(botao));
        passar(900);
        assertFalse(Mao.ocupada());
        fazer();
        assertEquals("o mesmo sim não vale duas vezes", 1, feito(botao).size());
        assertTrue(Mao.pegarRecado().startsWith("Feito"));
        passar(11_000);
        assertNull("some sozinho", cartao());
    }

    @Test public void escreveSoNoCampoECadaPassoPedeFazer() {
        AccessibilityNodeInfo campo = campo("Mensagem"), enviar = no("Enviar", true);
        tela(no(null, false, campo, enviar));
        comecar("digite oi no campo Mensagem e toque em Enviar");
        passar(1300);
        assertTrue(texto(), texto().contains("Escrever «oi» em «Mensagem»"));
        fazer();
        assertEquals(List.of(AccessibilityNodeInfo.ACTION_FOCUS, AccessibilityNodeInfo.ACTION_SET_TEXT), feito(campo));
        assertTrue("enviar espera outro Fazer", feito(enviar).isEmpty());
        passar(2000);
        assertTrue(feito(enviar).isEmpty());
        assertTrue(texto(), texto().contains("passo 2 de 2"));
        fazer();
        assertEquals(1, feito(enviar).size());
    }

    private static AccessibilityNodeInfo lista(AccessibilityNodeInfo... n) {
        AccessibilityNodeInfo l = no(null, false, n);
        l.setScrollable(true);
        return l;
    }

    private void umaVez(String passos) { assertTrue(Mao.comecar(APP, "Spotify", Mexer.passos(passos), true)); }

    @Test public void umaAutorizacaoValeParaOsPassosLidosNoCartao() {
        AccessibilityNodeInfo campo = campo("Pesquisar"), item = no("Legião Urbana", true);
        campo.setFocused(true);
        tela(no(null, false, campo, lista(item)));
        umaVez("digite Legião em Pesquisar e toque em Legião Urbana");
        passar(1000);
        assertFalse(temFazer());
        assertTrue(texto(), texto().startsWith("Vou fazer: Escrever"));
        assertTrue("dá tempo de parar", feito(campo).isEmpty());
        passar(6000);
        assertEquals(List.of(AccessibilityNodeInfo.ACTION_SET_TEXT), feito(campo));
        assertEquals(1, feito(item).size());
        passar(3000);
        assertFalse(Mao.ocupada());
    }

    @Test public void pararValeNaAutorizacaoUnica() {
        AccessibilityNodeInfo b = no("Buscar", true);
        tela(no(null, false, b));
        umaVez("toque em Buscar");
        passar(1000);
        cartao().findViewById(R.id.maoParar).performClick();
        passar(5000);
        assertTrue(feito(b).isEmpty());
    }

    @Test public void semVoltaEDiferenteDoCartaoAindaPedemOToque() {
        AccessibilityNodeInfo parecido = no("Buscar tudo na loja", true), com = no(null, true, no("Ana", false), no("Apagar conversa", false));
        AccessibilityNodeInfo escrito = campo("Pesquisar");
        escrito.setText("rascunho");
        Object[][] casos = {{"toque em Enviar", no("Enviar", true)}, {"toque em Publicar", no("Publicar", true)}, {"toque em Excluir", no("Excluir", true)}, {"toque em Seguir", no("Seguir", true)},
                {"toque em Ligar", no("Ligar", true)}, {"toque em OK", no("OK", true)}, {"toque em Buscar", parecido}, {"toque em Ana", com}, {"digite oi no campo Mensagem", campo("Mensagem")},
                {"digite oi em Pesquisar", escrito}, {"volte", no("Início", true)}};
        for (Object[] x : casos) {
            AccessibilityNodeInfo n = (AccessibilityNodeInfo) x[1];
            tela(no(null, false, lista(n)));
            umaVez((String) x[0]);
            passar(6000);
            assertTrue(x[0] + texto(), temFazer());
            assertTrue((String) x[0], feito(n).isEmpty() && shadowOf(mao).getGlobalActionsPerformed().isEmpty());
        }
        for (String t : new String[] {"Videochamada", "Ligação de voz", "Repostar", "Reenviar", "Esvaziar lixeira", "Participar", "Recusar", "Desconectar", "Ana ❌"}) {
            AccessibilityNodeInfo n = no(t, true);
            tela(no(null, false, lista(n)));
            umaVez("toque em " + t.replace(" ❌", ""));
            passar(6000);
            assertTrue(t + texto(), temFazer() && feito(n).isEmpty());
        }
        // Fora de uma lista, num botão, numa chave de ligar ou numa tela de escolher para quem.
        AccessibilityNodeInfo solto = no("Ana", true), botao = no("Ana", true), chave = no("Ana", true), destino = no("Ana", true);
        botao.setClassName("android.widget.Button");
        chave.setCheckable(true);
        for (AccessibilityNodeInfo raiz : new AccessibilityNodeInfo[] {no(null, false, solto), no(null, false, lista(botao)), no(null, false, lista(chave)), no(null, false, no("Encaminhar para", false), lista(destino))}) {
            tela(raiz);
            umaVez("toque em Ana");
            passar(6000);
            assertTrue(texto(), temFazer());
        }
        // O botão que abre o campo só segue sozinho se for o da pesquisa.
        AccessibilityNodeInfo evento = no("Participar do evento", true), eventos = no("Evento da turma", true);
        for (AccessibilityNodeInfo n : new AccessibilityNodeInfo[] {evento, eventos}) {
            tela(no(null, false, lista(n)));
            umaVez("digite festa no campo Evento");
            passar(8000);
            assertTrue(texto(), temFazer() && feito(n).isEmpty());
        }
        AccessibilityNodeInfo lupa = no("Pesquisar", true);
        tela(no(null, false, lupa));
        umaVez("pesquise física");
        passar(5000);
        assertEquals("a lupa segue com a autorização dada", 1, feito(lupa).size());
        // Confirmar o teclado num campo de mensagem envia: também espera.
        AccessibilityNodeInfo m = campo("Mensagem");
        m.setFocused(true);
        tela(no(null, false, m));
        umaVez("confirme");
        passar(6000);
        assertTrue(temFazer());
        assertTrue(feito(m).isEmpty());
    }

    @Test public void aAutorizacaoUnicaNaoPassaPelasTelasProibidas() {
        AccessibilityNodeInfo b = no("Buscar", true);
        tela(no(null, false, no("Forma de pagamento", false), b));
        umaVez("toque em Buscar");
        passar(6000);
        assertFalse(temFazer());
        assertTrue(texto(), texto().contains("quem mexe é você"));
        assertTrue(feito(b).isEmpty());
    }

    /** "Parar", tela apagada ou conversa trocada no meio do pedido de foco: o texto não entra. */
    @Test public void nadaEEscritoSeAlgoMudaEnquantoOCampoGanhaFoco() {
        for (int caso = 0; caso < 4; caso++) {
            int qual = caso;
            AccessibilityNodeInfo campo = campo("Mensagem"), outro = campo("Mensagem");
            tela(no(null, false, no("Turma 1", false), campo));
            comecar("digite oi");
            passar(1300);
            assertTrue(temFazer());
            ((ShadowAccessibilityNodeInfo) Shadow.extract(campo)).setOnPerformActionListener((acao, b) -> {
                if (acao != AccessibilityNodeInfo.ACTION_FOCUS) return true;
                if (qual == 0) cartao().findViewById(R.id.maoParar).performClick();
                else if (qual == 1) shadowOf((android.os.PowerManager) c.getSystemService(Context.POWER_SERVICE)).turnScreenOn(false);
                else if (qual == 2) tela(no(null, false, no("Turma 2", false), outro));
                return qual != 3;
            });
            fazer();
            passar(100);
            assertEquals("caso " + caso, List.of(AccessibilityNodeInfo.ACTION_FOCUS), feito(campo));
            assertTrue("caso " + caso, feito(outro).isEmpty());
            shadowOf((android.os.PowerManager) c.getSystemService(Context.POWER_SERVICE)).turnScreenOn(true);
        }
    }

    @Test public void botaoNoDialogoEPagamentoAtras() {
        AccessibilityNodeInfo sim = no("Confirmar", true);
        shadowOf(mao).setWindows(List.of(janela(no(null, false, sim), true), janela(no(null, false, no("Pix", false), no("Para Ana", false)), false)));
        comecar("toque em Confirmar");
        passar(1300);
        assertFalse(temFazer());
        assertTrue(texto(), texto().contains("quem mexe é você"));
    }

    @Test public void campoQueSubiuComOTecladoContinuaValendo() {
        AccessibilityNodeInfo campo = campo("Mensagem");
        tela(no(null, false, no("Turma 1", false), campo));
        comecar("digite oi");
        passar(1300);
        assertTrue(texto(), texto().contains("Nesta tela: Turma 1"));
        ((ShadowAccessibilityNodeInfo) Shadow.extract(campo)).setOnPerformActionListener((acao, b) -> {
            campo.setBoundsInScreen(new Rect(0, 60, 100, 90));
            return true;
        });
        fazer();
        assertEquals(List.of(AccessibilityNodeInfo.ACTION_FOCUS, AccessibilityNodeInfo.ACTION_SET_TEXT), feito(campo));
    }

    @Test public void oNumeroDoNomeSeparaAsConversas() {
        String[][] pares = {{"Turma 1", "Turma 2"}, {"Reunião 19:30", "Reunião 20:30"}, {"Obra " + "x".repeat(70) + " 1", "Obra " + "x".repeat(70) + " 2"}};
        for (String passo : new String[] {"digite oi", "confirme", "toque em Mensagem", "volte"}) for (String[] par : pares) {
            AccessibilityNodeInfo um = campo("Mensagem"), dois = campo("Mensagem");
            um.setFocused(true);
            dois.setFocused(true);
            tela(no(null, false, no(par[0], false), um));
            comecar(passo);
            passar(1300);
            assertTrue(passo + texto(), temFazer());
            tela(no(null, false, no(par[1], false), dois));
            fazer();
            passar(50);
            assertTrue(passo + " em " + par[1], feito(um).isEmpty() && feito(dois).isEmpty() && shadowOf(mao).getGlobalActionsPerformed().isEmpty());
        }
        for (String[] x : new String[][] {{"0:15 de 3:20", "0:16 de 3:20"}, {"-2:10", "-2:09"}, {"1 minuto 5 segundos de 3 minutos", "1 minuto 6 segundos de 3 minutos"}, {"há 5 dias", "há 6 dias"}, {"100 dias", ""}}) {
            AccessibilityNodeInfo b = no("Buscar", true);
            tela(no(null, false, no(x[0], false), b));
            comecar("toque em Buscar");
            passar(1300);
            tela(no(null, false, no(x[1].isEmpty() ? "200 dias" : x[1], false), b));
            fazer();
            assertEquals(x[0], x[1].isEmpty() ? 0 : 1, feito(b).size());
        }
        // O relógio e o contador não atrapalham.
        AccessibilityNodeInfo campo = campo("Mensagem");
        campo.setFocused(true);
        tela(no(null, false, no("Turma 1", false), no("12:30", false), no("3 mensagens", false), campo));
        comecar("digite oi");
        passar(1300);
        tela(no(null, false, no("Turma 1", false), no("12:31", false), no("4 mensagens", false), campo));
        fazer();
        assertEquals(List.of(AccessibilityNodeInfo.ACTION_SET_TEXT), feito(campo));
    }

    @Test public void pagamentoEmPedacosSeparadosTambemEBarrado() {
        String[][] ruins = {{"Pagamento", "Pix", "Confirmar"}, {"Pagamento", "Confirmar"}, {"Pix", "Confirmar"}, {"Cartão de crédito", "Boleto", "Confirmar"}, {"Transferência", "R$ 10,00", "Confirmar"}, {"Checkout", "Confirmar"}, {"Dados do pagamento", "Confirmar"}, {"Pagamento da fatura", "Confirmar"}, {"Boleto", "Saldo", "Confirmar"}};
        for (String[] x : ruins) {
            AccessibilityNodeInfo botao = no("Confirmar", true);
            AccessibilityNodeInfo[] nos = new AccessibilityNodeInfo[x.length];
            for (int i = 0; i < x.length - 1; i++) nos[i] = no(x[i], false);
            nos[x.length - 1] = botao;
            tela(no(null, false, nos));
            comecar("toque em Confirmar");
            passar(1300);
            assertFalse(x[0], temFazer());
            assertTrue(texto(), texto().contains("quem mexe é você"));
            assertTrue(feito(botao).isEmpty());
        }
        for (String[] x : new String[][] {{"Ana", "te pago amanhã, me passa o pix depois do almoço"}, {"Física quântica", "O valor da ciência"}, {"Início", "Shorts"}, {"Ana", "manda o pix"}, {"qual o valor?", "manda o pix"}}) {
            tela(no(null, false, no(x[0], false), no(x[1], false), no("Enviar", true), no("Buscar", true)));
            comecar("toque em Buscar");
            passar(1300);
            assertTrue(x[1] + ": " + texto(), temFazer());
        }
    }

    @Test public void pararTiraTudo() {
        AccessibilityNodeInfo botao = no("Buscar", true);
        tela(no(null, false, botao));
        comecar("toque em Buscar");
        passar(1300);
        View c = cartao();
        c.findViewById(R.id.maoParar).performClick();
        assertFalse(Mao.ocupada());
        c.findViewById(R.id.maoFazer).performClick();
        assertTrue(feito(botao).isEmpty());
        c.findViewById(R.id.maoParar).performClick();
        assertTrue(janelas().isEmpty());
    }

    @Test public void paraSeATelaMudou() {
        tela(no(null, false, no("Buscar", true)));
        comecar("toque em Buscar");
        passar(1300);
        AccessibilityNodeInfo outro = no("Buscar", true, no("Apagar conta", false));
        tela(no(null, false, outro));
        fazer();
        passar(100);
        assertTrue(feito(outro).isEmpty());
        assertFalse(temFazer());
        passar(1300);
        assertTrue("mostra de novo, com o que mudou", texto().contains("A tela mudou") && texto().contains("Apagar conta"));
        assertTrue(feito(outro).isEmpty());
    }

    @Test public void paraSeOutroAppVeioParaAFrente() {
        AccessibilityNodeInfo botao = no("Buscar", true);
        tela(no(null, false, botao));
        comecar("toque em Buscar");
        passar(1300);
        AccessibilityNodeInfo banco = no("Buscar", true), raiz = no(null, false, banco);
        raiz.setPackageName("com.nu.production");
        tela(raiz);
        fazer();
        assertTrue(feito(banco).isEmpty());
        passar(100);
        assertTrue(texto(), texto().contains("saiu do Spotify"));
    }

    @Test public void naoAgeEmTelaDeSenhaOuPagamento() {
        AccessibilityNodeInfo senha = campo("x");
        senha.setPassword(true);
        for (AccessibilityNodeInfo ruim : new AccessibilityNodeInfo[] {senha, no("Número do cartão", false), no("Confirmar pagamento", true), no("Digite sua senha", false), no("Senha", false), no("Pagar com Pix", false), comOlho(),
                no(null, false, no("Total", false), no("R$ 50,00", false)), pagina()}) {
            AccessibilityNodeInfo ok = no("Continuar", true);
            tela(no(null, false, ruim, ok));
            comecar("toque em Continuar");
            passar(1300);
            assertFalse(temFazer());
            assertTrue(texto(), texto().contains("quem mexe é você"));
            assertTrue(feito(ok).isEmpty());
        }
        // O nome é inocente, mas o botão, por dentro, fala de compra.
        AccessibilityNodeInfo falso = no(null, true, no("Continuar", false), no("Comprar por 10 reais", false));
        tela(no(null, false, falso));
        comecar("toque em Continuar");
        passar(3000);
        assertFalse(temFazer());
        assertTrue(texto(), texto().contains("compra"));
    }

    @Test public void naDuvidaNaoEscolhe() {
        tela(no(null, false, no("Ana", true), no("Ana", true)));
        comecar("toque em Ana");
        passar(3000);
        assertTrue(texto(), texto().contains("achei 2 lugares"));
        tela(no(null, false, no("Início", true)));
        comecar("toque em Buscar");
        passar(9000);
        assertTrue(texto(), texto().contains("não achei «Buscar»") && texto().contains("Início"));
        tela(no(null, false, campo("Um"), campo("Dois")));
        comecar("digite oi");
        passar(3000);
        assertTrue(texto(), texto().contains("mais de um campo"));
    }

    /** Campo de senha com o "olho" ligado: sem bolinhas, mas do tipo senha. */
    private static AccessibilityNodeInfo comOlho() {
        AccessibilityNodeInfo n = campo("x");
        n.setInputType(android.text.InputType.TYPE_CLASS_TEXT | android.text.InputType.TYPE_TEXT_VARIATION_VISIBLE_PASSWORD);
        return n;
    }

    private static AccessibilityNodeInfo pagina() {
        AccessibilityNodeInfo n = no(null, false);
        n.setClassName("android.webkit.WebView");
        return n;
    }

    @Test public void botaoDesativadoNaoPassaOToqueParaALinha() {
        AccessibilityNodeInfo enviar = no("Enviar", true), linha = no(null, true, enviar);
        enviar.setEnabled(false);
        tela(no(null, false, linha));
        comecar("toque em Enviar");
        passar(9500);
        assertTrue(texto(), texto().contains("desativado"));
        assertTrue(feito(linha).isEmpty());
    }

    @Test public void conversaTrocadaPedeDeNovo() {
        AccessibilityNodeInfo campo = campo("Mensagem");
        tela(no(null, false, no("Ana", false), campo));
        comecar("digite oi");
        passar(1300);
        assertTrue(temFazer());
        AccessibilityNodeInfo outro = campo("Mensagem");
        tela(no(null, false, no("Pedro", false), outro));
        fazer();
        passar(100);
        assertTrue(feito(outro).isEmpty() && feito(campo).isEmpty());
        tela(no(null, false, no("Ana", false)));
        comecar("volte");
        passar(1300);
        tela(no(null, false, no("Pedro", false)));
        fazer();
        assertTrue(shadowOf(mao).getGlobalActionsPerformed().isEmpty());
    }

    @Test public void telaQueNaoCabeNaConferenciaNaoETocada() {
        AccessibilityNodeInfo botao = no("Buscar", true);
        AccessibilityNodeInfo[] muitos = new AccessibilityNodeInfo[4100];
        muitos[0] = botao;
        for (int i = 1; i < muitos.length; i++) muitos[i] = no(null, false);
        tela(no(null, false, muitos));
        comecar("toque em Buscar");
        passar(1300);
        assertFalse(temFazer());
        assertTrue(feito(botao).isEmpty());
    }

    @Test public void confirmarSoComCampoEmUso() {
        AccessibilityNodeInfo campo = campo("Pesquisar");
        tela(no(null, false, campo));
        comecar("confirme");
        passar(9500);
        assertTrue(texto(), texto().contains("nenhum campo"));
        campo.setFocused(true);
        comecar("confirme");
        passar(1300);
        assertTrue(texto(), texto().contains("em «Pesquisar»"));
        fazer();
        passar(100);
        assertEquals(1, feito(campo).size());
    }

    @Test public void telaApagadaTiraTudoDeCima() {
        tela(no(null, false, no("Buscar", true)));
        comecar("toque em Buscar");
        passar(1300);
        c.sendBroadcast(new Intent(Intent.ACTION_SCREEN_OFF));
        passar(100);
        assertTrue(janelas().isEmpty());
        assertFalse(Mao.ocupada());
        assertTrue(Mao.pegarRecado().contains("bloqueada"));
    }

    @Test public void dialogoPorCimaDePagamentoNaoETocado() {
        AccessibilityNodeInfo sim = no("Sim", true);
        AccessibilityWindowInfo frente = janela(no(null, false, sim), true), fundo = janela(no(null, false, no("Forma de pagamento", false)), false);
        shadowOf(mao).setWindows(List.of(frente, fundo));
        comecar("toque em Sim");
        passar(1300);
        assertFalse(temFazer());
        assertTrue(feito(sim).isEmpty());
    }

    @Test public void pesquisarAbreDigitaEConfirmaComUmFazerCada() {
        String certo = "youtube: [Escrever «física quântica» no campo «Pesquisar», Apertar a tecla de confirmar do teclado]";
        for (String f : new String[] {"no YouTube, pesquise física quântica", "abra o YouTube e pesquise por física quântica.", "Quantum, no youtube procure física quântica"}) assertEquals(f, certo, passos(f).replace("YouTube", "youtube"));
        for (String f : new String[] {"digite física quântica em Pesquisar", "digite física quântica na busca.", "digite física quântica no campo Pesquisar"}) assertEquals(f, "física quântica", Mexer.passos(f).get(0).texto);
        assertEquals("cheguei em casa", Mexer.passos("digite cheguei em casa").get(0).texto);

        AccessibilityNodeInfo lupa = no(null, true), inicio = no("Início", true);
        lupa.setContentDescription("Pesquisar");
        tela(no(null, false, lupa, inicio));
        comecar("pesquise física quântica");
        passar(3000);
        assertTrue(texto(), texto().startsWith("Tocar em «Pesquisar»?") && texto().contains("passo 1 de 3"));
        assertTrue(feito(lupa).isEmpty());
        fazer();
        AccessibilityNodeInfo campo = campo("Vídeos e canais");
        campo.setFocused(true);
        tela(no(null, false, campo));
        passar(2500);
        assertEquals(1, feito(lupa).size());
        assertTrue(texto(), texto().contains("Escrever «física quântica» em «Vídeos e canais»") && texto().contains("passo 2 de 3"));
        assertTrue(feito(campo).isEmpty());
        fazer();
        passar(2500);
        assertEquals(List.of(AccessibilityNodeInfo.ACTION_SET_TEXT), feito(campo));
        assertTrue(texto(), texto().contains("passo 3 de 3"));
        fazer();
        passar(1500);
        assertEquals(2, feito(campo).size());
        assertTrue(texto(), texto().startsWith("Fiz os 3 passos"));
        passar(4500);
        assertNull("o aviso de feito sai logo", cartao());
    }

    @Test public void outrosJeitosDePedir() {
        String busca = "youtube: [Escrever «física quântica» no campo «Pesquisar», Apertar a tecla de confirmar do teclado]", escreve = "youtube: [Escrever «física quântica»]";
        for (String f : new String[] {"agora abra o YouTube e pesquise física quântica", "abra no YouTube e pesquise física quântica", "abra o YouTube pesquise física quântica", "entre no YouTube e procure física quântica",
                "vai no YouTube e pesquisa física quântica", "pesquise física quântica no YouTube", "então pesquisar por física quântica no YouTube."}) assertEquals(f, busca, passos(f).replace("YouTube", "youtube"));
        for (String f : new String[] {"agora abra no YouTube e digite física quântica", "Agora, abra o YouTube e digite física quântica", "digite física quântica no YouTube"}) assertEquals(f, escreve, passos(f).replace("YouTube", "youtube"));
        String[][] outros = {{"pesquise hotéis na Bahia", "PESQUISA"}, {"pesquisar previsão do tempo", "PESQUISA"}, {"agora abra o YouTube", "ABRIR_APP"}, {"vá com calma", "PERGUNTA"}, {"agora me explica física quântica", "PERGUNTA"}, {"pesquise o que é netflix", "PESQUISA"}};
        for (String[] x : outros) assertEquals(x[0], x[1], Interprete.entender(x[0]).tipo.name());
    }

    @Test public void digitarSemDizerOndeAbreAPesquisaSoNoComeco() {
        AccessibilityNodeInfo lupa = no(null, true), ana = no("Ana", true);
        lupa.setContentDescription("Pesquisar");
        tela(no(null, false, lupa, ana));
        comecar("digite física quântica");
        passar(3000);
        assertTrue(texto(), texto().startsWith("Tocar em «Pesquisar»?") && texto().contains("passo 1 de 2"));
        assertTrue(feito(lupa).isEmpty());
        comecar("toque em Ana e digite oi");
        passar(1300);
        fazer();
        passar(9500);
        assertTrue("a conversa não abriu: não vai para a pesquisa. " + texto(), texto().startsWith("Parei") && feito(lupa).isEmpty());
    }

    @Test public void cartaoNaoCobreOCampoNemOTeclado() {
        AccessibilityNodeInfo campo = campo("Pesquisar"), sugestao = no("Física", true);
        campo.setBoundsInScreen(new Rect(0, 20, 300, 60));
        AccessibilityWindowInfo teclado = Shadow.newInstanceOf(AccessibilityWindowInfo.class);
        ShadowAccessibilityWindowInfo s = Shadow.extract(teclado);
        int tudo = mao.altura(), topo = tudo * 6 / 10;
        assertTrue("altura " + tudo, tudo > 300);
        s.setType(AccessibilityWindowInfo.TYPE_INPUT_METHOD);
        s.setBoundsInScreen(new Rect(0, topo, 320, tudo));
        sugestao.setBoundsInScreen(new Rect(0, topo - 60, 300, topo - 10));
        shadowOf(mao).setWindows(List.of(teclado, janela(no(null, false, campo, sugestao), true)));
        comecar("digite oi em Pesquisar");
        passar(1300);
        WindowManager.LayoutParams l = (WindowManager.LayoutParams) cartao().getLayoutParams();
        assertEquals("campo no alto: cartão embaixo ", android.view.Gravity.BOTTOM, l.gravity);
        assertEquals("logo acima do teclado", tudo - topo, l.y);
        comecar("toque em Física");
        passar(1300);
        assertEquals("alvo embaixo: cartão no alto", android.view.Gravity.TOP, ((WindowManager.LayoutParams) cartao().getLayoutParams()).gravity);
        fazer();
        passar(1000);
        l = (WindowManager.LayoutParams) cartao().getLayoutParams();
        assertTrue(texto(), texto().startsWith("Feito"));
        assertEquals("o aviso final também", tudo - topo, l.gravity == android.view.Gravity.BOTTOM ? l.y : -1);
    }

    @Test public void resenhaNaoESenha() {
        assertNull(Mexer.palavraProibida("resenha do filme, desenhar, a cartola"));
        for (String t : new String[] {"s e n h a", "senha123", "s3nha", "minha senha"}) assertEquals(t, "senha", Mexer.palavraProibida(t));
        assertNotNull("número de cartão", Mexer.motivoDosPassos(Mexer.passos("digite 4111 1111 1111 1111")));
    }

    @Test public void soComecaEmAppLiberado() {
        assertFalse(Mao.comecar("com.whatsapp", "WhatsApp", Mexer.passos("toque em Ana"), false));
        Mexer.liberar(c, "com.nu.production", true);
        assertFalse("nem na lista", Mao.comecar("com.nu.production", "Nubank", Mexer.passos("toque em Ana"), false));
        assertFalse(Mao.comecar(APP, "Spotify", Mexer.passos("toque em Pagar"), false));
        AccessibilityNodeInfo botao = no("Buscar", true);
        tela(no(null, false, botao));
        comecar("toque em Buscar");
        passar(1300);
        Mexer.liberar(c, APP, false);
        fazer();
        assertTrue(feito(botao).isEmpty());
    }

    @Test public void telaBloqueadaEncerra() {
        AccessibilityNodeInfo botao = no("Buscar", true);
        tela(no(null, false, botao));
        comecar("toque em Buscar");
        passar(1300);
        shadowOf((android.app.KeyguardManager) mao.getSystemService(Context.KEYGUARD_SERVICE)).setKeyguardLocked(true);
        fazer();
        assertTrue(feito(botao).isEmpty());
        assertFalse(Mao.ocupada());
    }

    // ---------------------------------------------------------------- na conversa

    private void instalar(String pacote, String nome) {
        ComponentName n = new ComponentName(pacote, pacote + ".Tela");
        ActivityInfo a = new ActivityInfo();
        a.packageName = pacote;
        a.name = n.getClassName();
        a.exported = true;
        a.nonLocalizedLabel = nome;
        a.applicationInfo = new ApplicationInfo();
        a.applicationInfo.packageName = pacote;
        a.applicationInfo.nonLocalizedLabel = nome;
        ResolveInfo r = new ResolveInfo();
        r.activityInfo = a;
        r.nonLocalizedLabel = nome;
        shadowOf(c.getPackageManager()).addResolveInfoForIntent(new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER), r);
    }

    private static String ultima(TelaAssistente t) {
        LinearLayout l = t.findViewById(R.id.conversa);
        return ((TextView) l.getChildAt(l.getChildCount() - 1)).getText().toString();
    }

    private static void pedir(TelaAssistente t, String frase) {
        ((TextView) t.findViewById(R.id.entrada)).setText(frase);
        t.findViewById(R.id.enviar).performClick();
    }

    private static String cartao(TelaAssistente t) { return t.findViewById(R.id.cartao).getVisibility() == View.VISIBLE ? ((TextView) t.findViewById(R.id.cartaoTexto)).getText().toString() : ""; }

    private static View naFolha(View v, String rotulo) {
        if (v instanceof TextView && v.isClickable() && ((TextView) v).getText().toString().equals(rotulo)) return v;
        if (v instanceof android.view.ViewGroup) for (int i = 0; i < ((android.view.ViewGroup) v).getChildCount(); i++) {
            View r = naFolha(((android.view.ViewGroup) v).getChildAt(i), rotulo);
            if (r != null) return r;
        }
        return null;
    }

    @Test public void escolherAppPorBotaoEscondeOsProibidosEPedeOCartao() {
        Mexer.liberar(c, APP, false);
        instalar(APP, "Spotify");
        instalar("com.nu.production", "Nubank");
        TelaAssistente t = Robolectric.buildActivity(TelaAssistente.class).setup().get();
        pedir(t, "apps liberados");
        naFolha(t.findViewById(R.id.dicas), "Liberar um app").performClick();
        for (int i = 0; i < 50 && org.robolectric.shadows.ShadowDialog.getLatestDialog() == null; i++) {
            android.os.SystemClock.sleep(5);
            try { Thread.sleep(20); } catch (InterruptedException e) { throw new AssertionError(e); }
            org.robolectric.shadows.ShadowLooper.idleMainLooper();
        }
        View f = org.robolectric.shadows.ShadowDialog.getLatestDialog().getWindow().getDecorView();
        assertNull("banco não aparece", naFolha(f, "Nubank"));
        naFolha(f, "Spotify").performClick();
        assertTrue(cartao(t), cartao(t).startsWith("Liberar o Spotify"));
        assertFalse("escolher na lista ainda não libera", Mexer.liberado(c, APP));
        org.robolectric.shadows.ShadowSystemClock.advanceBy(java.time.Duration.ofMillis(TelaAssistente.TOQUE_DUPLO_MS));
        t.findViewById(R.id.fazer).performClick();
        assertTrue(Mexer.liberado(c, APP));
    }

    @Test public void daConversaAteOApp() {
        Mexer.liberar(c, APP, false);
        instalar(APP, "Spotify");
        instalar("com.nu.production", "Nubank");
        TelaAssistente t = Robolectric.buildActivity(TelaAssistente.class).setup().get();
        pedir(t, "no Nubank, toque em Início");
        assertTrue(ultima(t), ultima(t).contains("eu não mexo"));
        pedir(t, "liberar o app Nubank");
        assertTrue(ultima(t), ultima(t).contains("não pode ser liberado"));
        pedir(t, "apps liberados");
        assertTrue(ultima(t), ultima(t).startsWith("Ainda não posso mexer"));
        pedir(t, "no Spotify, toque em Buscar");
        assertTrue(cartao(t), cartao(t).startsWith("Liberar o Spotify"));
        assertFalse("a lista começa vazia", Mexer.liberado(c, APP));
        t.findViewById(R.id.fazer).performClick();
        assertTrue(Mexer.liberado(c, APP));
        assertTrue(cartao(t), cartao(t).contains("1. Tocar em «Buscar»"));
        t.findViewById(R.id.fazer).performClick();
        assertFalse("toque duplo não aprova o segundo cartão", Mao.ocupada());
        passar(1100);
        t.findViewById(R.id.fazer).performClick();
        assertTrue(Mao.ocupada());
        assertEquals(APP, shadowOf(t).getNextStartedActivity().getComponent().getPackageName());
        pedir(t, "tirar o Spotify da lista");
        assertFalse(Mexer.liberado(c, APP));
        Mexer.liberar(c, APP, true);
        controle.destroy();
        pedir(t, "no Spotify, toque em Buscar");
        assertTrue(cartao(t), cartao(t).contains("O risco"));
        t.findViewById(R.id.fazer).performClick();
        assertEquals(android.provider.Settings.ACTION_ACCESSIBILITY_SETTINGS, shadowOf(t).getNextStartedActivity().getAction());
        controle = Robolectric.buildService(Mao.class).create();
    }
}
