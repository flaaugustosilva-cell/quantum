package br.quantum.assistente;

import android.Manifest;
import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Insets;
import android.hardware.biometrics.BiometricManager;
import android.hardware.biometrics.BiometricPrompt;
import android.media.AudioManager;
import android.os.Build;
import android.os.Bundle;
import android.os.CancellationSignal;
import android.os.Handler;
import android.os.Looper;
import android.os.PowerManager;
import android.os.SystemClock;
import android.provider.Settings;
import android.security.keystore.KeyPermanentlyInvalidatedException;
import android.speech.tts.TextToSpeech;
import android.speech.tts.UtteranceProgressListener;
import android.view.MotionEvent;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import java.io.IOException;
import java.security.GeneralSecurityException;
import java.security.Signature;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import org.json.JSONException;
import org.json.JSONObject;

/**
 * Tela curta do pedido do PC: mostra o texto inteiro, lê em voz alta, aceita "não" falado e só autoriza com a digital.
 * Também é onde o Flavio cadastra ou desliga este celular.
 */
public final class TelaGuardiao extends Activity {
    static final String CONFIGURAR = "br.quantum.assistente.CONFIGURAR_GUARDIAO";
    static final long ESPERA_MS = 1200;
    private static final int PERMISSOES = 5;

    private final Handler relogio = new Handler(Looper.getMainLooper());
    private final Runnable passo = this::conferir;
    private TextView titulo;
    private TextView texto;
    private TextView estado;
    private ScrollView rolagem;
    private LinearLayout botoes;
    private Button autorizar;
    private TextToSpeech voz;
    private boolean vozPronta;
    private boolean falando;
    private int fala;
    private Ouvido ouvido;
    private boolean visivel;
    private boolean configurando;
    private Guardiao.PedidoDoPc pedido;
    private long mostradoEm;
    private boolean lido;
    private int passoAtual;
    private boolean enviando;
    private CancellationSignal digital;

    @Override
    protected void onCreate(Bundle salvo) {
        super.onCreate(salvo);
        // O texto do pedido não vai para a miniatura dos recentes, para prints nem para gravação da tela.
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE | WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        montar();
        voz = new TextToSpeech(this, s -> {
            vozPronta = s == TextToSpeech.SUCCESS && voz.setLanguage(new Locale("pt", "BR")) >= TextToSpeech.LANG_AVAILABLE;
            if (vozPronta) voz.setOnUtteranceProgressListener(new Fim());
            if (visivel && pedido != null) lerSePuder();
        });
        ouvido = new Ouvido(this, new Ouvido.Dono() {
            @Override public boolean podeOuvir() { return visivel && pedido != null && !falando && !enviando && digital == null && hasWindowFocus(); }
            @Override public void estado(String t) { dizerEstado(t.startsWith("Ouvindo") ? "Ouvindo: diga \"não\" para recusar, ou \"sim\" para usar a digital." : t); }
            @Override public void ouviu(String t) { escutou(t); }
            @Override public void desligou(String motivo) { if (motivo != null && pedido != null) dizerEstado("Responda nos botões."); }
        });
        receber(getIntent());
    }

    @Override
    protected void onNewIntent(Intent i) {
        super.onNewIntent(i);
        receber(i);
    }

    private void receber(Intent i) {
        configurando = CONFIGURAR.equals(i.getAction()) && VigiaGuardiao.atual() == null;
        if (configurando) configuracao(null);
        else mostrar(VigiaGuardiao.atual());
    }

    // ---------------------------------------------------------------- desenho

    private void montar() {
        int dp = (int) getResources().getDisplayMetrics().density;
        LinearLayout raiz = new LinearLayout(this);
        raiz.setOrientation(LinearLayout.VERTICAL);
        titulo = letra(22);
        titulo.setAccessibilityHeading(true);
        texto = letra(17);
        texto.setBackgroundResource(R.drawable.cartao);
        texto.setPadding(16 * dp, 14 * dp, 16 * dp, 14 * dp);
        rolagem = new ScrollView(this);
        rolagem.addView(texto);
        estado = letra(15);
        estado.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_POLITE);
        botoes = new LinearLayout(this);
        botoes.setOrientation(LinearLayout.VERTICAL);
        LinearLayout.LayoutParams cheio = new LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, 0, 1);
        cheio.setMargins(0, 12 * dp, 0, 12 * dp);
        raiz.addView(titulo);
        raiz.addView(rolagem, cheio);
        raiz.addView(estado);
        raiz.addView(botoes);
        int m = 20 * dp;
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

    private TextView letra(int tamanho) {
        TextView v = new TextView(this);
        v.setTextSize(tamanho);
        v.setTextColor(getColor(R.color.texto));
        return v;
    }

    private Button botao(String t, boolean forte, Runnable r) {
        Button b = new Button(this, null, 0, forte ? R.style.Botao : R.style.BotaoLeve);
        b.setText(t);
        b.setTextSize(17);
        b.setOnClickListener(v -> r.run());
        LinearLayout.LayoutParams l = new LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        l.topMargin = (int) (10 * getResources().getDisplayMetrics().density);
        botoes.addView(b, l);
        return b;
    }

    private void dizerEstado(String t) { if (!t.contentEquals(estado.getText())) estado.setText(t); }

    // ---------------------------------------------------------------- pedido

    private void mostrar(Guardiao.PedidoDoPc p) {
        if (enviando) return;
        if (p != null && pedido != null && p.numero.equals(pedido.numero)) return;
        fecharDigital();
        calar();
        configurando = false;
        pedido = p;
        passoAtual = 1;
        lido = false;
        mostradoEm = SystemClock.elapsedRealtime();
        botoes.removeAllViews();
        autorizar = null;
        rolagem.scrollTo(0, 0);
        if (p == null) {
            ouvido.desligar(null);
            titulo.setText("Nenhum pedido aberto");
            texto.setText("O pedido já foi respondido ou venceu. Se ele ainda estiver aberto no PC, um aviso novo aparece aqui.");
            dizerEstado("");
            botao("Fechar", true, this::finish);
            return;
        }
        titulo.setText(p.passos == 2 ? "Atenção: isto não pode ser desfeito ou usa a internet" : "O PC pede sua autorização");
        texto.setText(p.texto);
        autorizar = botao("", true, this::tocouAutorizar);
        // Recusa o toque se outra janela estiver cobrindo a tela, mesmo que só em parte.
        autorizar.setOnTouchListener((v, e) -> (e.getFlags() & (MotionEvent.FLAG_WINDOW_IS_OBSCURED | MotionEvent.FLAG_WINDOW_IS_PARTIALLY_OBSCURED)) != 0);
        botao("Recusar", false, () -> responder(null));
        botao("Ouvir de novo", false, this::ler);
        dizerEstado("");
        if (visivel) {
            conferir();
            lerSePuder();
        }
    }

    /** O texto inteiro precisa ter passado pela tela, por pelo menos {@link #ESPERA_MS}, antes de a digital ser oferecida. */
    private boolean pronto() { return pedido != null && !enviando && lido && SystemClock.elapsedRealtime() - mostradoEm >= ESPERA_MS; }

    private void conferir() {
        relogio.removeCallbacks(passo);
        if (!visivel || pedido == null) return;
        Guardiao.PedidoDoPc vivo = VigiaGuardiao.atual();
        if (!enviando && (vivo == null || !vivo.numero.equals(pedido.numero))) {
            mostrar(vivo);
            if (vivo == null) return;
        }
        // Só vale medir depois de o texto novo ter sido desenhado: antes disso a altura ainda é a do pedido anterior.
        if (rolagem.getHeight() > 0 && !texto.isLayoutRequested() && !rolagem.isLayoutRequested() && !rolagem.canScrollVertically(1)) lido = true;
        if (autorizar != null) {
            autorizar.setEnabled(pronto());
            autorizar.setText(!lido ? "Desça até o fim do texto" : pedido.passos == 1 ? "Autorizar com a digital" : passoAtual == 1 ? "Autorizar (1 de 2)" : "Autorizar mesmo assim, com a digital (2 de 2)");
        }
        relogio.postDelayed(passo, 300);
    }

    private void tocouAutorizar() {
        if (!pronto()) return;
        if (passoAtual < pedido.passos) {
            passoAtual++;
            mostradoEm = SystemClock.elapsedRealtime();
            conferir();
            return;
        }
        pedirDigital();
    }

    private void escutou(String t) {
        if (pedido == null) return;
        if (Guardiao.recusa(t)) responder(null);
        else if (Guardiao.querOuvirDeNovo(t)) ler();
        else if (Guardiao.querAutorizar(t)) {
            if (pronto()) tocouAutorizar();
            else dizerEstado("Antes, desça até o fim do texto.");
        }
    }

    // ---------------------------------------------------------------- digital

    private String faltaDigital() {
        BiometricManager b = getSystemService(BiometricManager.class);
        int r = Build.VERSION.SDK_INT >= 30 ? b.canAuthenticate(BiometricManager.Authenticators.BIOMETRIC_STRONG) : b.canAuthenticate();
        if (r == BiometricManager.BIOMETRIC_SUCCESS) return null;
        if (r == BiometricManager.BIOMETRIC_ERROR_NONE_ENROLLED) return "Cadastre uma digital nas configurações do celular e tente de novo.";
        if (r == BiometricManager.BIOMETRIC_ERROR_HW_UNAVAILABLE) return "O sensor de digital não respondeu. Tente de novo.";
        return "Este celular não tem um sensor que o Android aceite para isso. Continue usando os botões do guardião, no PC.";
    }

    private void pedirDigital() {
        if (digital != null || pedido == null) return;
        String falta = faltaDigital();
        if (falta != null) {
            dizerEstado(falta);
            return;
        }
        final Guardiao.PedidoDoPc p = pedido;
        Signature s;
        try {
            s = Guardiao.preparar();
        } catch (KeyPermanentlyInvalidatedException e) {
            dizerEstado("As digitais deste celular mudaram. Por segurança, cadastre o celular de novo, em Mais, Pedidos do PC. Este pedido segue na janela do PC.");
            return;
        } catch (GeneralSecurityException | IOException | RuntimeException e) {
            dizerEstado("A chave deste celular falhou. Responda na janela do PC e cadastre o celular de novo.");
            return;
        }
        calar();
        final CancellationSignal sinal = new CancellationSignal();
        digital = sinal;
        ouvido.conferir();
        BiometricPrompt.Builder b = new BiometricPrompt.Builder(this).setTitle(p.rotulo + " no PC").setDescription(p.texto.length() > 160 ? p.texto.substring(0, 160) + "…" : p.texto)
                .setConfirmationRequired(true).setNegativeButton("Voltar", getMainExecutor(), (d, q) -> soltarDigital(sinal));
        if (Build.VERSION.SDK_INT >= 30) b.setAllowedAuthenticators(BiometricManager.Authenticators.BIOMETRIC_STRONG);
        b.build().authenticate(new BiometricPrompt.CryptoObject(s), sinal, getMainExecutor(), new BiometricPrompt.AuthenticationCallback() {
            @Override public void onAuthenticationSucceeded(BiometricPrompt.AuthenticationResult r) {
                boolean minha = digital == sinal;
                soltarDigital(sinal);
                // Chegou outro pedido enquanto o dedo encostava: a digital era para o anterior.
                if (!minha || pedido != p || r.getCryptoObject() == null) return;
                try {
                    responder(Guardiao.assinar(r.getCryptoObject().getSignature(), p));
                } catch (GeneralSecurityException | RuntimeException e) {
                    dizerEstado("A assinatura falhou. Tente de novo ou responda na janela do PC.");
                }
            }
            @Override public void onAuthenticationError(int codigo, CharSequence motivo) {
                soltarDigital(sinal);
                if (pedido == p) dizerEstado(codigo == BiometricPrompt.BIOMETRIC_ERROR_USER_CANCELED ? "Nada foi autorizado." : "Nada foi autorizado. " + motivo);
            }
        });
    }

    private void soltarDigital(CancellationSignal s) { if (digital == s) digital = null; }

    private void fecharDigital() {
        CancellationSignal s = digital;
        digital = null;
        if (s != null) s.cancel();
    }

    // ---------------------------------------------------------------- resposta

    /** {@code assinatura} null = recusado. */
    private void responder(String assinatura) {
        final Guardiao.PedidoDoPc p = pedido;
        if (p == null || enviando) return;
        enviando = true;
        fecharDigital();
        calar();
        ouvido.desligar(null);
        for (int i = 0; i < botoes.getChildCount(); i++) botoes.getChildAt(i).setEnabled(false);
        dizerEstado("Enviando…");
        Context app = getApplicationContext();
        new Thread(() -> {
            String erro = null;
            try {
                JSONObject o = new JSONObject().put("acao", "responder").put("id", p.numero).put("decisao", assinatura == null ? "recusado" : "autorizado");
                if (assinatura != null) o.put("assinatura", assinatura);
                new Ponte(app).guardiao(o);
            } catch (Ponte.Falha e) {
                erro = e.getMessage();
            } catch (JSONException e) {
                erro = "Não consegui montar a resposta.";
            }
            String falhou = erro;
            relogio.post(() -> respondido(p, assinatura != null, falhou));
        }, "resposta-guardiao").start();
    }

    private void respondido(Guardiao.PedidoDoPc p, boolean sim, String erro) {
        VigiaGuardiao.esquecer(this, p.numero);
        enviando = false;
        pedido = null;
        botoes.removeAllViews();
        if (isDestroyed()) return;
        Guardiao.PedidoDoPc proximo = VigiaGuardiao.atual();
        if (proximo != null) {
            mostrar(proximo);
            if (erro != null) dizerEstado("A resposta anterior não chegou. Confira este novo pedido.");
            return;
        }
        titulo.setText(erro != null ? "A resposta não chegou" : sim ? "Resposta enviada ao PC" : "Recusado");
        // Quem confirma é o guardião; o celular só sabe que entregou.
        dizerEstado(erro != null ? erro + " Responda na janela do guardião, no PC." : sim ? "O guardião confere a sua digital e faz só este pedido." : "Nada será feito.");
        botao("Fechar", true, this::finish);
        if (erro == null) relogio.postDelayed(() -> { if (pedido == null && !configurando && VigiaGuardiao.atual() == null) finish(); }, 2500);
    }

    // ---------------------------------------------------------------- voz

    private final class Fim extends UtteranceProgressListener {
        private void acabou(String id) {
            relogio.post(() -> {
                if (!id.equals(String.valueOf(fala))) return;        // fim de uma leitura que já foi trocada por outra
                falando = false;
                escutar();
            });
        }
        @Override public void onStart(String id) {}
        @Override public void onDone(String id) { acabou(id); }
        @Override public void onError(String id) { acabou(id); }
    }

    /** Com o celular no silencioso ou só vibrando, não fala sozinho: há o botão "Ouvir de novo". */
    private void lerSePuder() {
        if (getSystemService(AudioManager.class).getRingerMode() == AudioManager.RINGER_MODE_NORMAL) ler();
        else escutar();
    }

    private void ler() {
        if (pedido == null || enviando) return;
        if (!vozPronta) {
            escutar();
            return;
        }
        // A escuta para antes: senão o celular ouve a própria voz dizendo "não".
        falando = true;
        ouvido.conferir();
        dizerEstado("Lendo em voz alta…");
        if (voz.speak(Guardiao.paraFalar(pedido), TextToSpeech.QUEUE_FLUSH, null, String.valueOf(++fala)) != TextToSpeech.SUCCESS) {
            falando = false;
            escutar();
        }
    }

    private void calar() {
        falando = false;
        if (voz != null) voz.stop();
    }

    private void escutar() {
        if (!visivel || pedido == null || falando || enviando) return;
        if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED || !Ouvido.existe(this)) {
            dizerEstado("Responda nos botões.");
            return;
        }
        ouvido.ligar();
    }

    @Override
    protected void onResume() {
        super.onResume();
        visivel = true;
        VigiaGuardiao.avisarTela(() -> { if (!configurando || VigiaGuardiao.atual() != null) mostrar(VigiaGuardiao.atual()); });
        if (configurando) configuracao(null);
        else if (pedido != null) {
            conferir();
            if (!falando) lerSePuder();
        } else if (!enviando && VigiaGuardiao.atual() != null) mostrar(VigiaGuardiao.atual());
    }

    @Override
    protected void onPause() {
        visivel = false;
        VigiaGuardiao.avisarTela(null);
        relogio.removeCallbacks(passo);
        calar();
        ouvido.desligar(null);
        super.onPause();
    }

    @Override
    protected void onDestroy() {
        fecharDigital();
        if (voz != null) voz.shutdown();
        super.onDestroy();
    }

    // ---------------------------------------------------------------- cadastro

    private void configuracao(String codigo) {
        if (codigo == null && codigoNaTela) return;
        pedido = null;
        boolean ligada = VigiaGuardiao.ligada(this) && Guardiao.temChaves();
        botoes.removeAllViews();
        titulo.setText("Autorizar pedidos do PC pelo celular");
        dizerEstado(recado);
        if (codigo != null) {
            texto.setText("Código deste celular:\n\n" + codigo + "\n\nNo PC, rode o cadastro nos próximos 10 minutos e digite este código quando a janela pedir. É só desta vez: depois, nada mais é digitado. Nunca use um código que não esteja nesta tela.");
        } else if (ligada) {
            texto.setText("Ligado. Quando o guardião do PC pedir algo, um aviso aparece em qualquer tela do celular. Você ouve o pedido, diz \"não\" para recusar ou usa a digital para autorizar.\n\n"
                    + "Para o aviso não atrasar com a tela apagada, deixe a bateria do QUANTUM sem restrição.");
        } else {
            texto.setText("Quando o guardião do PC pedir algo, um aviso aparece em qualquer tela do celular. Você ouve o pedido, diz \"não\" para recusar ou usa a digital para autorizar.\n\n"
                    + "Falar \"sim\" não autoriza: só a sua digital. O pedido vem cifrado do PC, passa pela sua ponte e não fica guardado no celular.\n\n"
                    + "Enquanto estiver ligado, fica um aviso fixo e discreto na lista de notificações. O pedido é lido em voz alta, a não ser com o celular no silencioso. "
                    + "Quem transforma a sua voz em texto é o serviço de voz do celular.");
        }
        if (ligada || codigo != null) {
            if (!getSystemService(PowerManager.class).isIgnoringBatteryOptimizations(getPackageName()))
                botao("Bateria sem restrição", true, () -> abrir(new Intent(Settings.ACTION_IGNORE_BATTERY_OPTIMIZATION_SETTINGS)));
            botao("Desligar neste celular", false, this::desligar);
        }
        botao(ligada || codigo != null ? "Cadastrar de novo" : "Ligar e cadastrar", !ligada && codigo == null, this::cadastrar);
        botao("Fechar", false, this::finish);
        if (cadastrando) travarBotoes();
    }

    private void travarBotoes() { for (int i = 0; i < botoes.getChildCount(); i++) botoes.getChildAt(i).setEnabled(false); }

    private boolean codigoNaTela;
    private boolean cadastrando;
    /** Sobrevive ao redesenho da tela quando ela volta de uma janela de permissão. */
    private String recado = "";

    private void abrir(Intent i) {
        try {
            startActivity(i);
        } catch (RuntimeException e) {
            dizerEstado("Não abri essa tela. O caminho é: Configurações, Apps, QUANTUM, Bateria, Sem restrição.");
        }
    }

    private void cadastrar() {
        String falta = new Ponte(this).endereco() == null ? "Antes, em Mais, Ajustes, ligue a IA: é a mesma ligação com a sua ponte." : faltaDigital();
        if (falta != null) {
            dizerEstado(falta);
            return;
        }
        List<String> pedir = new ArrayList<>();
        if (Build.VERSION.SDK_INT >= 33 && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) pedir.add(Manifest.permission.POST_NOTIFICATIONS);
        if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) pedir.add(Manifest.permission.RECORD_AUDIO);
        if (pedir.isEmpty()) mandarChaves();
        else requestPermissions(pedir.toArray(new String[0]), PERMISSOES);
    }

    @Override
    public void onRequestPermissionsResult(int pedidoDe, String[] nomes, int[] respostas) {
        super.onRequestPermissionsResult(pedidoDe, nomes, respostas);
        if (pedidoDe != PERMISSOES || respostas.length == 0) return;
        if (Build.VERSION.SDK_INT >= 33 && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) {
            recado = "Sem as notificações, o pedido não tem como aparecer. Para liberar: Configurações, Apps, QUANTUM, Notificações.";
            dizerEstado(recado);
            return;
        }
        mandarChaves();        // sem o microfone ainda funciona: recusar fica no botão
    }

    private void mandarChaves() {
        if (cadastrando) return;
        cadastrando = true;
        recado = "Criando as chaves…";
        dizerEstado(recado);
        travarBotoes();
        Context app = getApplicationContext();
        new Thread(() -> {
            String codigo = null;
            String erro = null;
            try {
                JSONObject chaves = Guardiao.criarChaves();
                new Ponte(app).guardiao(new JSONObject().put("acao", "cadastrar").put("chaves", chaves));
                codigo = Guardiao.codigo(chaves.getString("assina"), chaves.getString("cifra"));
            } catch (Ponte.Falha e) {
                erro = e.getMessage();
            } catch (GeneralSecurityException | IOException | JSONException | RuntimeException e) {
                erro = "O celular não conseguiu criar as chaves.";
            }
            String c = codigo;
            String f = erro;
            relogio.post(() -> {
                cadastrando = false;
                recado = f == null ? "" : f + " Este celular ficou desligado para os pedidos do PC. Tente cadastrar de novo.";
                // As chaves antigas já não existem: sem o cadastro novo, não adianta esperar pedidos.
                if (c == null) VigiaGuardiao.desligar(app);
                else if (!VigiaGuardiao.ligar(app)) recado = "O Android não deixou ligar a espera agora. Abra esta tela e toque em Cadastrar de novo.";
                if (isDestroyed()) return;
                codigoNaTela = c != null;
                if (configurando) configuracao(c);
            });
        }, "cadastro-guardiao").start();
    }

    private void desligar() {
        VigiaGuardiao.desligar(this);
        codigoNaTela = false;
        recado = "";
        try {
            Guardiao.apagarChaves();
        } catch (GeneralSecurityException | IOException e) {
            // Sem a vigia ligada, as chaves não são usadas; cadastrar de novo as troca.
        }
        configuracao(null);
        dizerEstado("Desligado. No PC, os botões do guardião continuam valendo.");
    }
}
