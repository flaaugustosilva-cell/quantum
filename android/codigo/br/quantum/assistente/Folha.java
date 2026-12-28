package br.quantum.assistente;

import android.app.Activity;
import android.app.Dialog;
import android.graphics.Insets;
import android.os.Build;
import android.text.InputFilter;
import android.text.InputType;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.view.Window;
import android.view.WindowInsets;
import android.view.WindowManager;
import android.view.inputmethod.EditorInfo;
import android.widget.Button;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

/** Painel que sobe de baixo, com botões grandes no lugar de comandos para decorar. Não guarda nada. */
final class Folha extends Dialog {
    private final Activity tela;
    private final Runnable aoTocar;
    private final LinearLayout corpo;
    private LinearLayout linha;
    private EditText campo;

    Folha(Activity tela, String titulo, Runnable aoTocar) {
        super(tela, R.style.Folha);
        setTitle(titulo);
        this.aoTocar = aoTocar;
        this.tela = tela;
        corpo = new LinearLayout(tela);
        corpo.setOrientation(LinearLayout.VERTICAL);
        corpo.setPadding(dp(20), dp(20), dp(20), dp(20));
        TextView t = letra(tela, titulo, 22, R.color.texto);
        t.setTypeface(t.getTypeface(), android.graphics.Typeface.BOLD);
        t.setAccessibilityHeading(true);
        corpo.addView(t);
        ScrollView rolagem = new ScrollView(tela);
        rolagem.setBackgroundResource(R.drawable.folha);
        rolagem.setClipToOutline(true);
        // Toque num espaço vazio da folha não a fecha.
        rolagem.setClickable(true);
        rolagem.addView(corpo);
        // Como na tela principal: nenhum assistente do Android lê as notas, os lembretes e o que ele escreve aqui.
        FrameLayout fundo = new FrameLayout(tela) {
            @Override public void dispatchProvideStructure(android.view.ViewStructure e) {}
        };
        fundo.setOnClickListener(v -> cancel());
        fundo.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
        FrameLayout.LayoutParams baixo = new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT, Gravity.BOTTOM);
        baixo.topMargin = dp(48);
        fundo.addView(rolagem, baixo);
        fundo.setOnApplyWindowInsetsListener((v, i) -> {
            if (Build.VERSION.SDK_INT >= 30) {
                Insets b = i.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout() | WindowInsets.Type.ime());
                v.setPadding(b.left, b.top, b.right, 0);
                corpo.setPadding(dp(20), dp(20), dp(20), dp(20) + b.bottom);
            }
            return i;
        });
        setContentView(fundo);
        Window w = getWindow();
        if (w == null) return;
        w.setLayout(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT);
        w.setDimAmount(0.5f);
        // Antes do Android 13, a tela principal usa a mesma proteção contra a miniatura dos recentes.
        if (Build.VERSION.SDK_INT < 33) w.addFlags(WindowManager.LayoutParams.FLAG_SECURE);
    }

    private int dp(int n) { return dp(tela, n); }

    static int dp(Activity tela, int n) { return Math.round(n * tela.getResources().getDisplayMetrics().density); }

    static TextView letra(Activity tela, String t, int tamanho, int cor) {
        TextView v = new TextView(tela);
        v.setText(t);
        v.setTextSize(tamanho);
        v.setTextColor(tela.getColor(cor));
        return v;
    }

    Folha texto(String t) {
        linha = null;
        TextView v = letra(tela, t, 16, R.color.suave);
        v.setPadding(0, dp(8), 0, dp(4));
        corpo.addView(v);
        return this;
    }

    Folha grupo(String t) {
        linha = null;
        TextView v = letra(tela, t, 14, R.color.suave);
        v.setAccessibilityHeading(true);
        v.setPadding(dp(4), dp(18), 0, dp(2));
        corpo.addView(v);
        return this;
    }

    /** Onde ele escreve. O microfone do próprio teclado também serve. */
    Folha campo(String dica, int maximo) {
        linha = null;
        campo = new EditText(tela);
        campo.setHint(dica);
        campo.setBackgroundResource(R.drawable.campo);
        campo.setTextColor(tela.getColor(R.color.texto));
        campo.setTextSize(17);
        campo.setPadding(dp(18), dp(12), dp(18), dp(12));
        campo.setMinHeight(dp(52));
        campo.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_CAP_SENTENCES | InputType.TYPE_TEXT_FLAG_MULTI_LINE);
        campo.setImeOptions(EditorInfo.IME_FLAG_NO_PERSONALIZED_LEARNING);
        campo.setImportantForAutofill(View.IMPORTANT_FOR_AUTOFILL_NO);
        campo.setFilters(new InputFilter[] {new InputFilter.LengthFilter(maximo)});
        campo.setMaxLines(4);
        LinearLayout.LayoutParams l = cheio();
        l.topMargin = dp(16);
        corpo.addView(campo, l);
        return this;
    }

    String escrito() { return campo == null ? "" : campo.getText().toString().trim(); }

    private LinearLayout.LayoutParams cheio() { return new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT); }

    /** Dois por linha. Com um campo na folha, o botão só vale depois de escrever. */
    Folha botao(String nome, Runnable r) {
        Button b = new Button(tela, null, 0, R.style.BotaoLeve);
        b.setText(nome);
        b.setBackgroundResource(R.drawable.atalho);
        b.setMinHeight(dp(56));
        b.setPadding(dp(12), dp(8), dp(12), dp(8));
        b.setOnClickListener(v -> tocar(r));
        if (linha == null || linha.getChildCount() == 2) {
            linha = new LinearLayout(tela);
            linha.setBaselineAligned(false);
            LinearLayout.LayoutParams l = cheio();
            l.topMargin = dp(10);
            corpo.addView(linha, l);
        }
        LinearLayout.LayoutParams l = new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.MATCH_PARENT, 1);
        if (linha.getChildCount() == 1) l.setMarginStart(dp(10));
        linha.addView(b, l);
        return this;
    }

    /** O botão principal da folha, na largura toda. */
    Folha principal(String nome, Runnable r) {
        linha = null;
        Button b = new Button(tela, null, 0, R.style.Botao);
        b.setText(nome);
        b.setMinHeight(dp(52));
        b.setOnClickListener(v -> tocar(r));
        LinearLayout.LayoutParams l = cheio();
        l.topMargin = dp(14);
        corpo.addView(b, l);
        return this;
    }

    /** Uma linha inteira por opção: para nomes compridos. */
    Folha opcao(String nome, Runnable r) {
        linha = null;
        Button b = new Button(tela, null, 0, R.style.BotaoLeve);
        b.setText(nome);
        b.setBackgroundResource(R.drawable.atalho);
        b.setGravity(Gravity.START | Gravity.CENTER_VERTICAL);
        b.setMinHeight(dp(56));
        b.setPadding(dp(18), dp(10), dp(18), dp(10));
        b.setOnClickListener(v -> tocar(r));
        LinearLayout.LayoutParams l = cheio();
        l.topMargin = dp(10);
        corpo.addView(b, l);
        return this;
    }

    private void tocar(Runnable r) {
        // Toque repetido enquanto a folha fecha não faz a ação duas vezes.
        if (!isShowing()) return;
        if (campo != null && escrito().isEmpty()) {
            campo.setError("Escreva primeiro");
            campo.requestFocus();
            return;
        }
        dismiss();
        aoTocar.run();
        r.run();
    }

    /** Mostra a folha. "Fechar", o fundo escuro e o voltar do celular fecham sem fazer nada. */
    void abrir() {
        linha = null;
        Button b = new Button(tela, null, 0, R.style.BotaoLeve);
        b.setText("Fechar");
        b.setOnClickListener(v -> cancel());
        LinearLayout.LayoutParams l = cheio();
        l.topMargin = dp(10);
        corpo.addView(b, l);
        if (campo != null) {
            campo.requestFocus();
            if (getWindow() != null) getWindow().setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_STATE_VISIBLE);
        }
        show();
    }

    /** Cartão da tela de início: desenho, nome e uma linha que diz o que ele faz. */
    static View atalho(Activity tela, int desenho, String nome, String sobre, Runnable r) {
        LinearLayout c = new LinearLayout(tela);
        c.setOrientation(LinearLayout.VERTICAL);
        c.setBackgroundResource(R.drawable.atalho);
        c.setPadding(dp(tela, 16), dp(tela, 16), dp(tela, 14), dp(tela, 14));
        c.setMinimumHeight(dp(tela, 118));
        TextView t = letra(tela, nome, 17, R.color.texto);
        t.setTypeface(t.getTypeface(), android.graphics.Typeface.BOLD);
        android.widget.ImageView i = new android.widget.ImageView(tela);
        i.setImageResource(desenho);
        LinearLayout.LayoutParams l = new LinearLayout.LayoutParams(dp(tela, 28), dp(tela, 28));
        l.bottomMargin = dp(tela, 10);
        c.addView(i, l);
        c.addView(t);
        c.addView(letra(tela, sobre, 14, R.color.suave));
        c.setClickable(true);
        c.setFocusable(true);
        c.setContentDescription(nome + ". " + sobre);
        c.setAccessibilityDelegate(new View.AccessibilityDelegate() {
            @Override public void onInitializeAccessibilityNodeInfo(View v, android.view.accessibility.AccessibilityNodeInfo no) {
                super.onInitializeAccessibilityNodeInfo(v, no);
                no.setClassName(Button.class.getName());
            }
        });
        c.setOnClickListener(v -> r.run());
        return c;
    }
}
