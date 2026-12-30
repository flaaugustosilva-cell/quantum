package br.quantum.assistente;

import android.accessibilityservice.AccessibilityService;
import android.annotation.SuppressLint;
import android.app.KeyguardManager;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.graphics.PixelFormat;
import android.graphics.Rect;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.os.PowerManager;
import android.os.SystemClock;
import android.view.ContextThemeWrapper;
import android.view.Gravity;
import android.view.LayoutInflater;
import android.view.MotionEvent;
import android.view.View;
import android.view.WindowManager;
import android.view.accessibility.AccessibilityEvent;
import android.view.accessibility.AccessibilityNodeInfo;
import android.view.accessibility.AccessibilityWindowInfo;
import android.widget.TextView;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.Executor;
import java.util.concurrent.Executors;
import java.util.function.Consumer;

/**
 * Toca e digita em outro app, um passo por vez. A autorização dada no começo vale para os passos que ele leu, quando a tela mostra
 * exatamente aquilo; os sem volta e os que mudaram esperam o "Fazer" num cartão por cima desse app. O Flavio liga este acesso nas configurações do Android. Parado, não lê nada: a tela só é olhada durante uma tarefa pedida, com "Parar" à vista.
 * O que lê fica no celular, não é gravado e não vai para a IA.
 */
public final class Mao extends AccessibilityService {
    private static final long PASSO_MS = 400;
    private static final long PROCURA_MS = 8_000;
    private static final long DUVIDA_MS = 2_000;
    private static final long VIGIA_MS = 700;
    private static final long CARTAO_MS = 90_000;
    private static final long FIM_MS = 10_000;
    private static final long FEITO_MS = 4_000;
    /** Antes de abrir um campo por conta do pedido, dá tempo de a tela carregar. */
    private static final long ABRIR_MS = 1_200;
    static final long TRAVA_MS = 700;
    /** Antes de cada passo coberto pela autorização única: tempo de ver o contorno e tocar em Parar. */
    static final long AVISO_MS = 1_500;
    /** A tela que não para de mudar volta a pedir o toque. */
    private static final int MAX_MUDANCAS = 2;

    /** Uma linha própria: um app travado não pode travar o "Parar". */
    static Executor fila = Executors.newSingleThreadExecutor();
    private static volatile Mao ligada;
    private static String recado;

    private final Handler relogio = new Handler(Looper.getMainLooper());
    private String pacote;
    private String nome;
    private volatile List<Mexer.Passo> passos;
    /** Muda a cada tarefa que começa ou para. */
    private volatile int geracao;
    private String aviso = "";
    /** Uma autorização para o pedido todo. */
    private boolean umaVez;
    private int mudancas;
    private boolean escutando;
    private final BroadcastReceiver apagou = new BroadcastReceiver() {
        @Override public void onReceive(Context c, Intent i) { bloqueou(); }
    };
    private int indice;
    private int feitos;
    private long limite;
    private long liberaEm;
    private long comecouPasso;
    private Mexer.Achado achado;
    private int teclado;
    private View cartao;
    private View moldura;

    @Override protected void onServiceConnected() { ligada = this; }

    @Override public void onAccessibilityEvent(AccessibilityEvent e) { /* não reage a nada do que acontece no celular */ }

    @Override public void onInterrupt() { if (ocupada()) acabar("Parei: o Android interrompeu"); }

    @Override
    public boolean onUnbind(Intent i) {
        largar();
        if (ligada == this) ligada = null;
        return super.onUnbind(i);
    }

    @Override
    public void onDestroy() {
        largar();
        if (ligada == this) ligada = null;
        super.onDestroy();
    }

    static boolean ligado() { return ligada != null; }

    static boolean ocupada() {
        Mao m = ligada;
        return m != null && m.passos != null;
    }

    /** Desliga o acesso no próprio Android. Para religar, só o Flavio, nas configurações. */
    static void desligar() {
        Mao m = ligada;
        if (m == null) return;
        m.largar();
        ligada = null;
        m.disableSelf();
    }

    /** O que aconteceu na última tarefa, para a conversa. Entregue uma vez. */
    static String pegarRecado() {
        String r = recado;
        recado = null;
        return r;
    }

    /** Com umaVez, ele autorizou o pedido inteiro no cartão que mostrou todos os passos. */
    static boolean comecar(String pacote, String nome, List<Mexer.Passo> passos, boolean umaVez) {
        Mao m = ligada;
        if (m == null || Atualizador.emInstalacao() || passos.isEmpty() || !Mexer.liberado(m, pacote) || Mexer.motivoDoApp(m, pacote, nome) != null || Mexer.motivoDosPassos(passos) != null) return false;
        m.largar();
        recado = null;
        m.pacote = pacote;
        m.nome = nome;
        m.passos = new ArrayList<>(passos);
        m.indice = 0;
        m.feitos = 0;
        m.teclado = 0;
        m.umaVez = umaVez;
        m.mudancas = 0;
        // O cartão fica por cima até da tela de bloqueio: sai na hora em que a tela apaga.
        m.registerReceiver(m.apagou, new IntentFilter(Intent.ACTION_SCREEN_OFF));
        m.escutando = true;
        m.procurarDepois(PASSO_MS, "");
        return true;
    }

    // ---------------------------------------------------------------- um passo

    private Mexer.Passo atual() { return passos.get(indice); }

    private void procurarDepois(long ms, String antes) {
        achado = null;
        aviso = antes;
        comecouPasso = SystemClock.elapsedRealtime();
        limite = comecouPasso + PROCURA_MS;
        mostrar("Procurando no " + nome + ": " + atual(), false);
        relogio.postDelayed(this::procurar, ms);
    }

    /** O que se viu na tela, já conferido contra as regras. */
    private static final class Visto {
        /** O app não está na frente, ou a tela não deu para ler inteira. */
        String espera;
        /** Não se age nesta tela. */
        String proibida;
        Mexer.Achado achado;
        /** O botão que faz o campo aparecer. */
        Mexer.Passo abrir;
        /** Onde começa o teclado, ou 0. */
        int teclado;
    }

    /** Lê fora da linha da tela, para o "Parar" responder sempre. O resultado de uma tarefa parada é jogado fora. */
    private void olhar(Consumer<Visto> depois) {
        int minha = geracao;
        String app = pacote;
        Mexer.Passo p = atual();
        fila.execute(() -> {
            Visto v = minha == geracao ? ver(app, p) : null;
            if (v != null) relogio.post(() -> { if (minha == geracao && passos != null) depois.accept(v); });
        });
    }

    private Visto ver(String app, Mexer.Passo p) {
        Visto v = new Visto();
        try {
            // Sem isto o Android pode responder com a tela de um instante atrás.
            if (Build.VERSION.SDK_INT >= 33) clearCache();
            AccessibilityNodeInfo raiz = null;
            List<AccessibilityNodeInfo> outras = new ArrayList<>();
            for (AccessibilityWindowInfo w : getWindows()) {
                if (w.getType() == AccessibilityWindowInfo.TYPE_INPUT_METHOD) {
                    Rect b = new Rect();
                    w.getBoundsInScreen(b);
                    if (!b.isEmpty() && b.top > altura() / 3) v.teclado = b.top;
                }
                if (w.getType() != AccessibilityWindowInfo.TYPE_APPLICATION) continue;
                AccessibilityNodeInfo r = w.getRoot();
                if (r == null) {
                    v.espera = "não consegui conferir a tela inteira";
                    return v;
                }
                if (Build.VERSION.SDK_INT < 33) r.refresh();
                boolean dele = app.contentEquals(r.getPackageName() == null ? "" : r.getPackageName());
                if (w.isFocused() && dele) raiz = r;
                else if (dele) outras.add(r);
            }
            if (raiz == null) {
                v.espera = "o app não está na frente";
                return v;
            }
            // Um "Confirmar?" pode estar por cima da tela de pagamento do mesmo app.
            List<Mexer.Leitura> lidas = new ArrayList<>();
            for (AccessibilityNodeInfo r : outras) {
                Mexer.Leitura l = new Mexer.Leitura(r);
                lidas.add(l);
                if (!l.completa) v.espera = "não consegui conferir a tela inteira";
            }
            Mexer.Leitura l = new Mexer.Leitura(raiz);
            lidas.add(l);
            v.proibida = Mexer.motivoDaTela(lidas);
            if (!l.completa) v.espera = "não consegui conferir a tela inteira";
            if (v.proibida == null && v.espera == null) {
                v.achado = Mexer.achar(l, p);
                if (v.achado.erro != null) v.abrir = Mexer.abrir(l, p);
            }
        } catch (RuntimeException e) {
            v.espera = "o Android não deixou ler a tela";
        }
        return v;
    }

    private void procurar() {
        if (passos == null || travado()) return;
        olhar(v -> {
            long agora = SystemClock.elapsedRealtime();
            teclado = v.teclado;
            if (v.proibida != null) acabar("Parei: " + v.proibida + ". Aqui quem mexe é você");
            else if (v.espera == null && v.abrir != null && podeAbrir(v) && agora >= comecouPasso + ABRIR_MS) {
                Mexer.Passo p = atual();
                passos.set(indice, new Mexer.Passo(p.verbo, p.alvo, p.texto, true));
                passos.add(indice, v.abrir);
                procurarDepois(0, "");
            } else if (v.espera != null || v.achado.erro != null) {
                // A tela pode ainda estar abrindo: só desiste depois de esperar.
                if (agora < (v.espera == null && v.achado.certo ? comecouPasso + DUVIDA_MS : limite)) relogio.postDelayed(this::procurar, PASSO_MS);
                else acabar("Parei: " + (v.espera != null ? v.espera : v.achado.erro));
            } else {
                achado = v.achado;
                limite = agora + CARTAO_MS;
                if (umaVez && mudancas <= MAX_MUDANCAS && Mexer.cobertoPeloSim(atual(), achado)) {
                    liberaEm = agora + AVISO_MS;
                    mostrar("Vou fazer: " + descrever(achado).replaceFirst("\\?(?=\n|$)", ""), false);
                    emoldurar(achado.no);
                    // O cartão pode ter mudado de lugar: a espera conta de novo, para o Parar ficar parado sob o dedo.
                    liberaEm = Math.max(liberaEm, SystemClock.elapsedRealtime() + AVISO_MS);
                    // A folga evita chegar um instante antes da hora e não fazer nada.
                    relogio.postDelayed(this::fazer, liberaEm - SystemClock.elapsedRealtime() + 50);
                    return;
                }
                liberaEm = agora + TRAVA_MS;
                mostrar(aviso + descrever(achado), true);
                emoldurar(achado.no);
                relogio.postDelayed(this::vigiar, PASSO_MS);
            }
        });
    }

    /** "Digite oi", sem dizer onde, só abre a pesquisa se for o começo do pedido e a tela não tiver nenhum campo. */
    private boolean podeAbrir(Visto v) { return !atual().alvo.isEmpty() || indice == 0 && !v.achado.certo; }

    private String descrever(Mexer.Achado a) {
        Mexer.Passo p = atual();
        String oQue = p.verbo == Mexer.Verbo.TOCAR ? "Tocar em «" + a.nome + "»?" + (a.inclui.isEmpty() ? "" : "\nTudo o que há nesse lugar: " + a.inclui)
                : p.verbo == Mexer.Verbo.DIGITAR ? "Escrever «" + p.texto + "»" + (a.nome.isEmpty() ? "" : " em «" + a.nome + "»") + (temTexto(a.no) ? ", no lugar do que está escrito" : "") + "?"
                : p + (p.verbo == Mexer.Verbo.CONFIRMAR && !a.nome.isEmpty() ? ", em «" + a.nome + "»" : "") + "?";
        return oQue + (a.onde.isEmpty() ? "" : "\nNesta tela: " + a.onde) + "\n" + nome + (passos.size() > 1 ? " · passo " + (indice + 1) + " de " + passos.size() : "");
    }

    private static boolean temTexto(AccessibilityNodeInfo n) { return n.getText() != null && n.getText().length() > 0 && !n.isShowingHintText(); }

    /** Com o cartão aberto, confere se tudo continua igual. Se o alvo mudou, pede de novo; se ele saiu do app, tira tudo da tela. */
    private void vigiar() {
        if (passos == null || achado == null || travado()) return;
        if (SystemClock.elapsedRealtime() > limite) {
            acabar("Parei: o cartão ficou aberto tempo demais");
            return;
        }
        olhar(v -> {
            if (achado == null) return;
            if (!continua(v, achado)) return;
            teclado = v.teclado;
            colocar(achado.no);
            relogio.postDelayed(this::vigiar, VIGIA_MS);
        });
    }

    /** False se a tela já não é a do cartão; nesse caso, já cuidou do que mostrar. */
    private boolean continua(Visto v, Mexer.Achado visto) {
        if (v.proibida != null) acabar("Parei: " + v.proibida + ". Aqui quem mexe é você");
        else if (v.espera != null && v.espera.startsWith("o app")) acabar("Parei: você saiu do " + nome);
        else if (v.espera != null || v.achado.erro != null || !v.achado.marca.equals(visto.marca)) {
            mudancas++;
            procurarDepois(PASSO_MS, "A tela mudou. Confira de novo.\n\n");
        } else return true;
        return false;
    }

    private void fazer() {
        if (passos == null || achado == null || SystemClock.elapsedRealtime() < liberaEm || travado()) return;
        Mexer.Achado visto = achado;
        achado = null;
        relogio.removeCallbacksAndMessages(null);
        if (!Mexer.liberado(this, pacote)) {
            acabar("Parei: o " + nome + " não está mais liberado");
            return;
        }
        mostrar("Fazendo: " + atual(), false);
        int minha = geracao;
        String app = pacote;
        Mexer.Passo p = atual();
        fila.execute(() -> {
            if (minha != geracao) return;
            Visto v = ver(app, p);
            boolean igual = v.achado != null && v.achado.erro == null && v.achado.marca.equals(visto.marca);
            // Sem o foco, a tecla de confirmar do passo seguinte não teria efeito. O pedido de foco pode demorar: depois dele, tudo é conferido de novo.
            boolean focou = true;
            if (igual && p.verbo == Mexer.Verbo.DIGITAR && !v.achado.no.isFocused()) {
                boolean aceitou = vale(minha) && fazerNo(v.achado.no, AccessibilityNodeInfo.ACTION_FOCUS);
                if (!vale(minha)) focou = false;
                else {
                    v = ver(app, p);
                    igual = v.achado != null && v.achado.erro == null && v.achado.quem.equals(visto.quem);
                    // O campo pode ter ganhado o foco sozinho, e então o Android recusa o pedido.
                    focou = aceitou || igual && v.achado.no.isFocused();
                }
            }
            // Última conferência antes de agir: "Parar" muda a geração, e a tela apagada também encerra.
            boolean fez = igual && focou && vale(minha) && agir(p, v.achado.no);
            concluir(minha, v, visto, igual, fez, p);
        });
    }

    /** Pode ser chamado fora da linha principal: só olha, não mexe em nada. */
    private boolean vale(int minha) { return minha == geracao && !bloqueada(); }

    private static boolean fazerNo(AccessibilityNodeInfo n, int acao) {
        try {
            return n.performAction(acao);
        } catch (RuntimeException e) {
            return false;
        }
    }

    private void concluir(int minha, Visto v, Mexer.Achado visto, boolean igual, boolean fez, Mexer.Passo p) {
        relogio.post(() -> {
            if (minha != geracao || passos == null || travado()) return;
            if (!igual) {
                if (continua(v, visto)) acabar("Parei: a tela mudou");
            } else if (!fez) acabar("O " + nome + " não aceitou: " + p);
            else {
                feitos++;
                mudancas = 0;
                if (++indice < passos.size()) procurarDepois(900, "");
                else terminar();
            }
        });
    }

    /** O toque pode ter aberto o teclado: espera ele aparecer, para o aviso não ficar em cima dele. */
    private void terminar() {
        String fim = feitos == 1 ? "Feito. Confira na tela" : "Fiz os " + feitos + " passos. Confira na tela";
        indice = passos.size() - 1;
        relogio.postDelayed(() -> olhar(v -> {
            teclado = v.teclado;
            indice = passos.size();
            acabar(fim);
        }), 800);
    }

    private boolean agir(Mexer.Passo p, AccessibilityNodeInfo n) {
        try {
            switch (p.verbo) {
                case TOCAR: return n.performAction(AccessibilityNodeInfo.ACTION_CLICK);
                case DIGITAR: {
                    Bundle b = new Bundle();
                    b.putCharSequence(AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE, p.texto);
                    return n.performAction(AccessibilityNodeInfo.ACTION_SET_TEXT, b);
                }
                case CONFIRMAR: return Build.VERSION.SDK_INT >= 30 && n.performAction(AccessibilityNodeInfo.AccessibilityAction.ACTION_IME_ENTER.getId());
                case DESCER: return n.performAction(AccessibilityNodeInfo.ACTION_SCROLL_FORWARD);
                case SUBIR: return n.performAction(AccessibilityNodeInfo.ACTION_SCROLL_BACKWARD);
                default: return performGlobalAction(GLOBAL_ACTION_BACK);
            }
        } catch (RuntimeException e) {
            return false;
        }
    }

    /** Tela apagada ou bloqueada encerra a tarefa, sem deixar nada à vista. */
    private boolean travado() {
        if (!bloqueada()) return false;
        bloqueou();
        return true;
    }

    private boolean bloqueada() {
        return !((PowerManager) getSystemService(Context.POWER_SERVICE)).isInteractive() || ((KeyguardManager) getSystemService(Context.KEYGUARD_SERVICE)).isKeyguardLocked();
    }

    private void bloqueou() {
        boolean tinha = passos != null;
        largar();
        if (tinha) recado = "Parei: a tela foi bloqueada.";
    }

    // ---------------------------------------------------------------- o que aparece por cima do app

    private WindowManager janelas() { return (WindowManager) getSystemService(Context.WINDOW_SERVICE); }

    private static WindowManager.LayoutParams lugar(int largura, int altura, int mais) {
        return new WindowManager.LayoutParams(largura, altura, WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,
                WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE | mais, PixelFormat.TRANSLUCENT);
    }

    @SuppressLint({"InflateParams", "ClickableViewAccessibility"})
    private void mostrar(String t, boolean comFazer) {
        tirarMoldura();
        if (cartao == null) {
            View v = LayoutInflater.from(new ContextThemeWrapper(this, R.style.Tema)).inflate(R.layout.mao, null);
            v.findViewById(R.id.maoParar).setOnClickListener(x -> {
                if (passos == null) largar();
                else acabar("Parei a seu pedido");
            });
            v.findViewById(R.id.maoFazer).setOnTouchListener((x, e) -> {
                boolean coberto = (e.getFlags() & (MotionEvent.FLAG_WINDOW_IS_OBSCURED | MotionEvent.FLAG_WINDOW_IS_PARTIALLY_OBSCURED)) != 0;
                if (coberto && e.getAction() == MotionEvent.ACTION_DOWN) ((TextView) v.findViewById(R.id.maoTexto)).setText("Outro app está desenhando por cima, como um filtro de luz ou uma bolha. Por segurança, o Fazer não vale assim. Feche-o e toque de novo.");
                return coberto;
            });
            v.findViewById(R.id.maoFazer).setOnClickListener(x -> fazer());
            WindowManager.LayoutParams l = lugar(WindowManager.LayoutParams.MATCH_PARENT, WindowManager.LayoutParams.WRAP_CONTENT, 0);
            l.gravity = Gravity.BOTTOM;
            try {
                janelas().addView(v, l);
            } catch (RuntimeException e) {
                // Sem o cartão não há "Parar" à vista: a tarefa não segue.
                boolean tinha = passos != null;
                esquecer();
                if (tinha) recado = "Parei: o Android não deixou mostrar o cartão por cima do app.";
                return;
            }
            cartao = v;
        }
        ((TextView) cartao.findViewById(R.id.maoTexto)).setText(t);
        // Texto longo rola dentro do cartão: os botões ficam sempre à vista.
        View rolagem = cartao.findViewById(R.id.maoRolagem);
        rolagem.getLayoutParams().height = t.length() > 160 ? getResources().getDisplayMetrics().heightPixels / 4 : WindowManager.LayoutParams.WRAP_CONTENT;
        rolagem.requestLayout();
        cartao.findViewById(R.id.maoFazer).setVisibility(comFazer ? View.VISIBLE : View.GONE);
        ((TextView) cartao.findViewById(R.id.maoParar)).setText(passos == null ? "Fechar" : "Parar");
        if (!comFazer) colocar(null);
    }

    /** A tela inteira, com as barras do sistema. */
    int altura() {
        int a;
        if (Build.VERSION.SDK_INT >= 30) a = janelas().getMaximumWindowMetrics().getBounds().height();
        else {
            android.graphics.Point p = new android.graphics.Point();
            janelas().getDefaultDisplay().getRealSize(p);
            a = p.y;
        }
        return a > 0 ? a : getResources().getDisplayMetrics().heightPixels;
    }

    /** Embaixo, logo acima do teclado; no alto só se o alvo estiver na metade de baixo. Assim não cobre nem o campo nem as teclas. */
    private void colocar(AccessibilityNodeInfo alvo) {
        if (cartao == null) return;
        int tudo = altura(), livre = teclado > 0 ? teclado : tudo;
        Rect b = new Rect();
        if (alvo != null) alvo.getBoundsInScreen(b);
        boolean noAlto = !b.isEmpty() && b.centerY() > livre / 2;
        WindowManager.LayoutParams l = (WindowManager.LayoutParams) cartao.getLayoutParams();
        int lado = noAlto ? Gravity.TOP : Gravity.BOTTOM, y = noAlto ? 0 : tudo - livre;
        if (l.gravity == lado && l.y == y) return;
        l.gravity = lado;
        l.y = y;
        try {
            janelas().updateViewLayout(cartao, l);
        } catch (RuntimeException e) {
            // continua onde estava
        }
        // O botão mudou de lugar: um toque que já vinha não pode cair nele.
        liberaEm = Math.max(liberaEm, SystemClock.elapsedRealtime() + TRAVA_MS);
    }

    /** Contorna o alvo e deixa o cartão longe dele, para o Flavio ver onde será o toque. */
    private void emoldurar(AccessibilityNodeInfo n) {
        if (n == null || cartao == null) return;
        Rect b = new Rect();
        n.getBoundsInScreen(b);
        if (b.isEmpty()) {
            tirarMoldura();
            return;
        }
        WindowManager.LayoutParams l = lugar(b.width(), b.height(), WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE | WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN | WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS);
        l.gravity = Gravity.TOP | Gravity.START;
        l.x = b.left;
        l.y = b.top;
        if (Build.VERSION.SDK_INT >= 30) l.setFitInsetsTypes(0);
        try {
            View v = new View(this);
            v.setBackgroundResource(R.drawable.moldura);
            janelas().addView(v, l);
            moldura = v;
        } catch (RuntimeException e) {
            // Sem a moldura, o cartão ainda diz o nome do alvo.
        }
        colocar(n);
    }

    private void tirar(View v) {
        if (v == null) return;
        try {
            janelas().removeView(v);
        } catch (RuntimeException e) {
            // já tinha saído
        }
    }

    private void tirarMoldura() {
        tirar(moldura);
        moldura = null;
    }

    /** Fim da tarefa: nada mais é lido. O aviso some sozinho. */
    private void acabar(String t) {
        boolean certo = passos != null && indice >= passos.size();
        String fim = t + "." + (feitos > 0 && indice < passos.size() ? " Passos feitos: " + feitos + " de " + passos.size() + "." : "");
        esquecer();
        recado = fim;
        mostrar(fim, false);
        relogio.postDelayed(this::largar, certo ? FEITO_MS : FIM_MS);
    }

    private void esquecer() {
        geracao++;
        relogio.removeCallbacksAndMessages(null);
        if (escutando) unregisterReceiver(apagou);
        escutando = false;
        passos = null;
        achado = null;
        pacote = null;
    }

    private void largar() {
        esquecer();
        tirarMoldura();
        tirar(cartao);
        cartao = null;
    }
}
