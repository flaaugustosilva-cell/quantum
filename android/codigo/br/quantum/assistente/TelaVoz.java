package br.quantum.assistente;

import android.app.Activity;
import android.app.KeyguardManager;
import android.content.Intent;
import android.graphics.Insets;
import android.os.Build;
import android.os.Bundle;
import android.view.Gravity;
import android.view.WindowInsets;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * Chamado pela palavra com o celular bloqueado. Quem fala pode não ser o Flavio: só responde hora, bateria, contas e perguntas à IA
 * sem dado pessoal. O resto pede para desbloquear e segue na tela principal, com os cartões de sempre.
 */
public final class TelaVoz extends Activity {
    private static final long FECHA_MS = 30_000;

    private final ExecutorService fundo = Executors.newSingleThreadExecutor();
    private Ouvido ouvido;
    private Fala voz;
    private TextView titulo;
    private TextView texto;
    private Button principal;
    private boolean visivel;
    private boolean saiu;
    /** Uma troca de versão não pode fechar a tela no meio. */
    static volatile boolean emUso;
    /** Dito com o celular bloqueado; só sai daqui depois do desbloqueio. */
    private String guardado;
    private boolean ocupado;
    private final Runnable fechar = this::fecharSozinha;

    @Override
    protected void onCreate(Bundle salvo) {
        super.onCreate(salvo);
        setShowWhenLocked(true);
        setTurnScreenOn(true);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE | WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        montar();
        voz = new Fala(this, () -> {
            ouvido.conferir();
            // O tempo de fechar conta depois da fala.
            if (!voz.falando()) fecharDepois();
        });
        ouvido = new Ouvido(this, new Ouvido.Dono() {
            @Override public boolean podeOuvir() { return visivel && !voz.falando() && !ocupado && hasWindowFocus(); }
            @Override public void estado(String t) { titulo.setText(t); }
            @Override public void ouviu(String t) { atender(t); }
            @Override public void desligou(String motivo) { if (motivo != null) mostrar("Parei de ouvir", motivo.contains("Permissões") ? motivo : "", false); }
        });
        // Só a palavra abre esta tela: sem o chamado, o microfone não liga.
        if (salvo == null && VigiaVoz.pegarChamado() && VigiaVoz.temMicrofone(this)) ouvido.ligar(true);
        else finish();
    }

    @Override
    protected void onNewIntent(Intent i) {
        super.onNewIntent(i);
        if (!VigiaVoz.pegarChamado() || ocupado) return;
        voz.calar();
        mostrar("Um instante…", "", false);
        guardado = null;
        ouvido.ligar(true);
    }

    private void montar() {
        int m = Folha.dp(this, 24);
        LinearLayout raiz = new LinearLayout(this);
        raiz.setOrientation(LinearLayout.VERTICAL);
        raiz.setGravity(Gravity.CENTER_VERTICAL);
        raiz.setBackgroundColor(getColor(R.color.fundo));
        titulo = Folha.letra(this, "Um instante…", 26, R.color.texto);
        titulo.setAccessibilityLiveRegion(TextView.ACCESSIBILITY_LIVE_REGION_POLITE);
        texto = Folha.letra(this, "", 18, R.color.texto);
        ScrollView rolagem = new ScrollView(this);
        rolagem.addView(texto);
        LinearLayout.LayoutParams meio = new LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, 0, 1);
        meio.setMargins(0, m / 2, 0, m / 2);
        principal = new Button(this, null, 0, R.style.Botao);
        principal.setText("Desbloquear");
        principal.setVisibility(Button.GONE);
        principal.setOnClickListener(v -> desbloquear());
        Button fechar = new Button(this, null, 0, R.style.BotaoLeve);
        fechar.setText("Fechar");
        fechar.setOnClickListener(v -> finish());
        raiz.addView(titulo);
        raiz.addView(rolagem, meio);
        raiz.addView(principal, new LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT));
        raiz.addView(fechar, new LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT));
        raiz.setPadding(m, m, m, m);
        raiz.setOnApplyWindowInsetsListener((v, i) -> {
            if (Build.VERSION.SDK_INT >= 30) {
                Insets b = i.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout());
                v.setPadding(m + b.left, m + b.top, m + b.right, m + b.bottom);
            }
            return i;
        });
        setContentView(raiz);
    }

    private void mostrar(String t, String resto, boolean desbloquear) {
        titulo.setText(t);
        texto.setText(resto);
        principal.setVisibility(desbloquear ? Button.VISIBLE : Button.GONE);
        fecharDepois();
    }

    private void fecharDepois() {
        texto.removeCallbacks(fechar);
        texto.postDelayed(fechar, FECHA_MS);
    }

    private void responder(String pedido, String resposta) {
        mostrar(pedido, resposta, false);
        dizer(resposta);
    }

    /** Bloqueado e no silencioso, um chamado por engano não faz barulho. */
    private void dizer(String t) { if (!saiu && Fala.modo(this) != Fala.NADA && getSystemService(android.media.AudioManager.class).getRingerMode() != android.media.AudioManager.RINGER_MODE_SILENT) voz.dizer(t); }

    /** Pode ser respondido a qualquer pessoa que esteja por perto. */
    static boolean aberto(android.content.Context c, Pedido p, String t) {
        if (Interprete.desligarChamada(t) || Interprete.todosOsApps(t)) return false;
        switch (p.tipo) {
            case HORA: case BATERIA: case CONTA:
                return true;
            case PERGUNTA:
                String limpo = Interprete.semCortesia(t);
                return !Interprete.pareceAcao(t) && Privacidade.motivoBloqueio(t) == null && Memoria.sobre(c, limpo).isEmpty() && Memoria.sobre(c, t).isEmpty();
            default:
                return false;
        }
    }

    void atender(String t) {
        // Um pedido por chamado: o microfone fecha aqui.
        ocupado = true;
        ouvido.desligar(null);
        if (TelaAssistente.encerra(t)) {
            finish();
            return;
        }
        Pedido p = Interprete.entender(t);
        if (!aberto(this, p, t)) {
            ocupado = false;
            guardado = t;
            if (!bloqueado()) {
                seguir();
                return;
            }
            mostrar("Desbloqueie para eu continuar", "Você disse: " + t, true);
            dizer("Desbloqueie o celular para eu continuar.");
            return;
        }
        // Não entra no arquivo de pedidos do Flavio: bloqueado, pode ser outra pessoa falando.
        if (p.tipo != Pedido.Tipo.PERGUNTA) {
            ocupado = false;
            responder(t, new Aparelho(this).ler(p));
            return;
        }
        mostrar(t, "Pensando…", false);
        fundo.execute(() -> {
            String r;
            try {
                r = new Ponte(this).perguntar(new Conversa().para(t), null);
            } catch (Ponte.Falha e) {
                r = e.getMessage();
            }
            String resposta = r;
            runOnUiThread(() -> {
                ocupado = false;
                if (!isDestroyed()) responder(t, TextoRico.montar(resposta).toString());
            });
        });
    }

    private void fecharSozinha() { if (!ocupado && !ouvido.ligado() && !voz.falando()) finish(); }

    private boolean bloqueado() { return getSystemService(KeyguardManager.class).isKeyguardLocked(); }

    private void seguir() {
        if (guardado == null) return;
        VigiaVoz.deixarPedido(guardado);
        guardado = null;
        startActivity(new Intent(this, TelaAssistente.class).setAction(TelaAssistente.ACAO_VOZ));
        finish();
    }

    private void desbloquear() {
        // Pode ter desbloqueado pela digital com esta tela na frente.
        if (!bloqueado()) {
            seguir();
            return;
        }
        getSystemService(KeyguardManager.class).requestDismissKeyguard(this, new KeyguardManager.KeyguardDismissCallback() {
            @Override public void onDismissSucceeded() {
                seguir();
            }
            @Override public void onDismissError() { if (!bloqueado()) seguir(); }
        });
    }

    @Override
    protected void onStart() {
        super.onStart();
        visivel = true;
        saiu = false;
        emUso = true;
    }

    @Override
    public void onWindowFocusChanged(boolean foco) {
        super.onWindowFocusChanged(foco);
        ouvido.conferir();
    }

    @Override
    protected void onStop() {
        super.onStop();
        visivel = false;
        saiu = true;
        voz.calar();
        emUso = false;
        // Solta o microfone já, sem encerrar: o Android para e volta esta tela ao acender. Sem voltar logo, o Ouvido desliga e ela se fecha.
        ouvido.conferir();
    }

    @Override
    protected void onDestroy() {
        ouvido.desligar(null);
        fundo.shutdownNow();
        voz.desligar();
        super.onDestroy();
    }
}
