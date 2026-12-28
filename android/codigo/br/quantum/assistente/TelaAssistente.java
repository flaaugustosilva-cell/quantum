package br.quantum.assistente;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.ActivityNotFoundException;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.database.Cursor;
import android.graphics.Insets;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.os.PowerManager;
import android.os.SystemClock;
import android.provider.ContactsContract;
import android.provider.Settings;
import android.speech.RecognizerIntent;
import android.text.Editable;
import android.text.InputType;
import android.text.TextWatcher;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowManager;
import android.view.inputmethod.EditorInfo;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import java.io.File;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** Tela única: conversa, cartão de confirmação e ajustes. Fechar o app apaga a conversa; só ficam guardados os lembretes, a memória e os pedidos falados. */
public final class TelaAssistente extends Activity {
    static final String ACAO_CHAMADO = "br.quantum.assistente.CHAMADO";
    /** A palavra chamou, ou ele desbloqueou para continuar. O que vale é o que {@link VigiaVoz} guardou, não este nome. */
    static final String ACAO_VOZ = "br.quantum.assistente.VOZ";
    private static final int FALAR = 1;

    private final Handler principal = new Handler(Looper.getMainLooper());
    private final ExecutorService fundo = Executors.newSingleThreadExecutor();
    private final Conversa conversa = new Conversa();
    private Ponte ponte;
    private Atualizador atualizador;
    private File atualizacao;
    private long versaoPronta;
    /** O cartão "atualizar agora". Ele não segura a troca que acontece ao sair do app. */
    private Runnable trocar;
    private boolean trocando;
    private static boolean ofereceuRemover;
    private boolean procurando;
    /** Curto, porque o Android mantém o assistente vivo mesmo com o app fechado, e a consulta é de poucos bytes. */
    private static final long INTERVALO_MS = 10 * 60_000L;
    private static long ultimaBusca;
    private static volatile boolean emUso;
    private Runnable aoCancelar;
    private static final int PEDIR_PERMISSAO = 7;
    private Runnable permitido;
    private String negado;
    /** Até esta hora, "Fazer" não responde. */
    private long liberaEm;
    // Saiu só para falar ou escolher um contato: ele já volta, então não é hora de instalar.
    private boolean esperandoRetorno;
    private Aparelho aparelho;
    private LinearLayout linhas;
    private ScrollView rolagem;
    private View cartao;
    private TextView cartaoTexto;
    private EditText entrada;
    private Runnable confirmar;
    private boolean ocupado;
    private boolean visivel;
    private boolean falaAteOFim;
    /** O cartão aberto só tem ações simples, pedidas por voz: vale também o "sim" falado (escolha do Flavio em 28/12/2026). */
    private boolean simFalado;
    private int naoEntendi;
    /** O microfone foi aberto só para ouvir a resposta do cartão, e fecha com ele. */
    private boolean soResposta;
    /** Saiu da tela. Ao abrir, a resposta falada pode ficar pronta antes de a tela aparecer, e ela vale. */
    private boolean fora;
    // Muda quando a conversa é apagada: resposta atrasada de uma conversa antiga é descartada.
    private int geracao;
    // Depois de uma resposta sobre a tela ou as notificações, as seguintes podem repetir o conteúdo: não são faladas.
    private boolean sensivel;
    private boolean porVoz;
    // Texto da tela ou de outro app: só acompanha uma pergunta, nunca é lido como comando.
    private TextoDaTela anexo;
    /** A última pergunta que a memória respondeu, caso ele queira mandar também para a IA. */
    private String paraIa;
    private Fala voz;
    /** A última resposta que ficou só na tela, por ser pessoal: ele pode pedir para ouvir. */
    private String paraLer;
    private Ouvido ouvido;
    /** A frase que está sendo atendida foi falada e é uma pergunta comum: pode ir para a IA sem cartão. */
    private boolean direto;
    private Button falar;
    private LinearLayout inicio;
    private LinearLayout dicas;
    private Folha folha;
    private android.app.Dialog relogio;
    /** Versão que acabou de entrar, para contar uma vez no início. */
    private String nova;
    /** Último toque num atalho ou numa folha: o segundo toque de um toque duplo não pode cair no cartão que acabou de abrir. */
    private long atalhoEm = -TOQUE_DUPLO_MS;
    static final long TOQUE_DUPLO_MS = 800;
    private static final int SALVAR_PEDIDOS = 9;
    private static final String SEM_VOZ = "Este celular não tem uma voz em português que funcione sem internet, então respondo só na tela. Para instalar: Configurações, procure por \"conversão de texto em voz\", e baixe a voz em português do Brasil.";

    @Override
    protected void onCreate(Bundle estado) {
        super.onCreate(estado);
        // O Android guarda em disco a miniatura dos apps recentes; o texto da tela não pode ir parar lá.
        if (Build.VERSION.SDK_INT >= 33) setRecentsScreenshotEnabled(false);
        else getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        setContentView(R.layout.tela);
        ponte = new Ponte(this);
        atualizador = new Atualizador(this);
        aparelho = new Aparelho(this);
        linhas = findViewById(R.id.conversa);
        rolagem = findViewById(R.id.rolagem);
        cartao = findViewById(R.id.cartao);
        cartaoTexto = findViewById(R.id.cartaoTexto);
        entrada = findViewById(R.id.entrada);
        findViewById(R.id.raiz).setOnApplyWindowInsetsListener((v, i) -> {
            if (Build.VERSION.SDK_INT >= 30) {
                Insets b = i.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout() | WindowInsets.Type.ime());
                v.setPadding(b.left, b.top, b.right, b.bottom);
            }
            return i;
        });
        inicio = findViewById(R.id.inicio);
        dicas = findViewById(R.id.dicas);
        findViewById(R.id.enviar).setOnClickListener(v -> digitado());
        // Um botão por vez: "Enviar" só aparece quando há texto, no lugar de "Falar".
        entrada.addTextChangedListener(new TextWatcher() {
            @Override public void beforeTextChanged(CharSequence t, int a, int b, int c) {}
            @Override public void onTextChanged(CharSequence t, int a, int b, int c) {}
            @Override public void afterTextChanged(Editable t) { botaoCerto(); }
        });
        entrada.setOnEditorActionListener((v, acao, tecla) -> {
            if (acao != EditorInfo.IME_ACTION_SEND) return false;
            digitado();
            return true;
        });
        falar = findViewById(R.id.falar);
        voz = new Fala(this, () -> {
            ouvido.conferir();
            falar.setText(ouvido.ligado() || voz.falando() ? "Parar" : "Falar");
            botaoCerto();
            if (ouvido.ligado() && voz.falando()) entrada.setHint("Falando…");
            ouvirSim();
        });
        falar.setOnClickListener(v -> alternarConversa());
        ouvido = new Ouvido(this, new Ouvido.Dono() {
            @Override public boolean podeOuvir() {
                return visivel && !voz.falando() && !ocupado && (confirmar == null || simFalado) && permitido == null && !esperandoRetorno && hasWindowFocus() && entrada.getText().length() == 0;
            }
            @Override public void estado(String t) { entrada.setHint(simFalado && t.startsWith("Ouvindo") ? "Diga sim ou não" : t); }
            @Override public void ouviu(String t) {
                porVoz = true;
                if (confirmar != null && simFalado) responderCartao(t);
                else if (confirmar == null) atender(t, true);
            }
            @Override public void desligou(String motivo) {
                falar.setText("Falar");
                soResposta = false;
                entrada.setHint(R.string.escreva);
                getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
                if (motivo != null) {
                    boolean esperava = simFalado;
                    simFalado = false;
                    quantum(esperava ? "Parei de ouvir. O cartão continua aberto para o seu toque." : motivo);
                    porVoz = false;
                }
            }
        });
        findViewById(R.id.ajustes).setOnClickListener(v -> toque(this::mais));
        findViewById(R.id.voltarInicio).setOnClickListener(v -> {
            anexo = null;
            mostrarInicio(inicio.getVisibility() != View.VISIBLE);
        });
        findViewById(R.id.cancelar).setOnClickListener(v -> {
            Runnable r = aoCancelar;
            fecharCartao();
            if (r != null) r.run();
            anexo = null;
            quantum("Tudo bem, não fiz nada.");
        });
        // Recusa o toque se outra janela estiver cobrindo o cartão, mesmo que só em parte.
        findViewById(R.id.fazer).setOnTouchListener((v, e) ->
                (e.getFlags() & (MotionEvent.FLAG_WINDOW_IS_OBSCURED | MotionEvent.FLAG_WINDOW_IS_PARTIALLY_OBSCURED)) != 0);
        findViewById(R.id.fazer).setOnClickListener(v -> {
            if (SystemClock.elapsedRealtime() < liberaEm) return;
            Runnable r = confirmar;
            fecharCartao();
            if (r != null) r.run();
        });
        nova = atualizador.acabouDeAtualizar();
        montarInicio();
        receber(getIntent());
    }

    @Override
    protected void onNewIntent(Intent i) {
        super.onNewIntent(i);
        receber(i);
    }

    private void receber(Intent i) {
        // Consumido: se o Android recriar a tela, o texto cancelado não volta.
        setIntent(new Intent());
        fora = false;
        try {
            lerPedidoDeFora(i);
        } catch (RuntimeException e) {
            quantum("O outro app mandou algo que não consegui ler.");
        }
    }

    private void lerPedidoDeFora(Intent i) {
        String acao = i.getAction();
        if (ACAO_VOZ.equals(acao)) {
            chamadoPorVoz();
            return;
        }
        if (acao != null && !Intent.ACTION_MAIN.equals(acao)) fecharJanelas();
        // Só o serviço do próprio app deixa texto da tela; outro app que use esta ação não consegue pôr nada aqui.
        TextoDaTela daTela = TextoDaTela.pegar();
        if (ACAO_CHAMADO.equals(acao)) {
            if (daTela == null && anexo != null) return;
            fecharCartao();
            if (daTela != null && daTela.reservada) {
                anexo = null;
                quantum("Oi. Não li a tela que estava aberta, porque parece ser de banco, pagamento ou senhas.");
                return;
            }
            anexo = daTela;
            quantum(daTela == null ? "Oi. Não consegui ler a tela que estava aberta: ela pode estar protegida ou sem texto."
                    : "Li o texto da tela que estava aberta" + (daTela.cortado ? ", só o começo" : "")
                    + ". Ele ainda não saiu do celular. O que você quer saber?");
            if (daTela != null) dicas("Resumir", (Runnable) () -> atender("Resuma isto", false), "Explicar", (Runnable) () -> atender("Explique isto de um jeito simples", false),
                    "Sugerir resposta", (Runnable) () -> atender("Sugira uma resposta para isto", false));
            return;
        }
        CharSequence t = null;
        if (Intent.ACTION_SEND.equals(acao)) t = i.getCharSequenceExtra(Intent.EXTRA_TEXT);
        else if (Intent.ACTION_PROCESS_TEXT.equals(acao)) t = i.getCharSequenceExtra(Intent.EXTRA_PROCESS_TEXT);
        if (t == null || t.toString().trim().isEmpty()) return;
        fecharCartao();
        anexo = TextoDaTela.limitar("", t.toString().trim());
        entrada.setText("Explique este texto");
        quantum("Recebi o texto" + (anexo.cortado ? ", só o começo" : "") + ". Ele ainda não saiu do celular. Ajuste a pergunta e toque em Enviar.");
    }

    // ---------------------------------------------------------------- início e botões

    static String saudacao(int hora) { return hora >= 5 && hora < 12 ? "Bom dia!" : hora >= 12 && hora < 18 ? "Boa tarde!" : "Boa noite!"; }

    private void montarInicio() {
        inicio.removeAllViews();
        TextView oi = Folha.letra(this, saudacao(java.time.LocalTime.now().getHour()), 28, R.color.texto);
        oi.setTypeface(oi.getTypeface(), android.graphics.Typeface.BOLD);
        oi.setAccessibilityHeading(true);
        inicio.addView(oi);
        TextView pergunta = Folha.letra(this, (nova == null ? "" : "Me atualizei para a versão " + nova + ". ") + "O que você precisa? Toque, fale ou escreva do seu jeito.", 17, R.color.suave);
        pergunta.setPadding(0, Folha.dp(this, 4), 0, Folha.dp(this, 12));
        inicio.addView(pergunta);
        // O PC está esperando a digital dele: vem antes de tudo.
        if (VigiaGuardiao.atual() != null) fila(Folha.atalho(this, R.drawable.ic_digital, "O PC pede sua autorização", "Toque para ler e responder com a digital",
                () -> startActivity(new Intent(this, TelaGuardiao.class))), null);
        // O botão diz o que faz e só abre uma tela: o próprio toque já é o "sim".
        View estudar = Folha.atalho(this, R.drawable.ic_estudar, "Estudar", "Continuar na Universidade", () -> quantum(aparelho.estudar()));
        estudar.setId(R.id.estudar);
        fila(Folha.atalho(this, R.drawable.ic_dia, "Meu dia", "Agenda, lembretes e avisos", () -> toque(this::dia)), estudar);
        fila(Folha.atalho(this, R.drawable.ic_avisos, "Notificações", "Ler, resumir ou responder", () -> toque(() -> cumprir(Pedido.de(Pedido.Tipo.AVISOS_VER)))),
                Folha.atalho(this, R.drawable.ic_lembrete, "Lembrete", "Aviso você na hora certa", () -> toque(this::novoLembrete)));
        fila(Folha.atalho(this, R.drawable.ic_recado, "Mensagem", "Escreva e escolha para quem", () -> toque(this::novaMensagem)),
                Folha.atalho(this, R.drawable.ic_app, "Usar um app", "Pesquisar no YouTube e outros", () -> toque(this::usarApp)));
    }

    private void fila(View a, View b) {
        LinearLayout l = new LinearLayout(this);
        l.setBaselineAligned(false);
        l.addView(a, new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.MATCH_PARENT, 1));
        if (b != null) {
            LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.MATCH_PARENT, 1);
            p.setMarginStart(Folha.dp(this, 12));
            l.addView(b, p);
        }
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        p.topMargin = Folha.dp(this, 12);
        inicio.addView(l, p);
    }

    /** Troca entre os atalhos e a conversa. A conversa não se perde. */
    private void mostrarInicio(boolean sim) {
        boolean tem = linhas.getChildCount() > 0;
        if (!sim && !tem) return;
        if (sim) montarInicio();
        else nova = null;
        inicio.setVisibility(sim ? View.VISIBLE : View.GONE);
        linhas.setVisibility(sim ? View.GONE : View.VISIBLE);
        if (sim) dicas();
        TextView v = findViewById(R.id.voltarInicio);
        v.setVisibility(tem ? View.VISIBLE : View.GONE);
        v.setText(sim ? "Conversa" : "Início");
        rolagem.post(() -> { if (sim) rolagem.scrollTo(0, 0); else rolagem.fullScroll(View.FOCUS_DOWN); });
    }

    private void botaoCerto() {
        boolean escrito = entrada.getText().length() > 0;
        findViewById(R.id.enviar).setVisibility(escrito ? View.VISIBLE : View.GONE);
        // Enquanto o microfone estiver ligado, "Parar" fica sempre à vista.
        falar.setVisibility(escrito && !ouvido.ligado() && !voz.falando() ? View.GONE : View.VISIBLE);
    }

    /** Botão de atalho: começa um pedido novo, como se ele tivesse escrito. */
    private void toque(Runnable r) {
        // Atalho é assunto novo: o texto da tela ou de outro app, que esperava uma pergunta, não vai junto depois.
        anexo = null;
        comecar(r);
    }

    private void comecar(Runnable r) {
        long agora = SystemClock.elapsedRealtime();
        if (janelaAberta()) return;
        atalhoEm = agora;
        if (ocupado) {
            android.widget.Toast.makeText(this, "Espere a resposta chegar.", android.widget.Toast.LENGTH_SHORT).show();
            return;
        }
        // No meio da conversa por voz, a resposta de um botão também é falada.
        porVoz = ouvido.ligado() && !soResposta;
        // Antes de calar: o fim da fala abriria o microfone para o "sim".
        simFalado = false;
        voz.calar();
        fecharCartao();
        r.run();
    }

    /** Botões curtos com o próximo passo provável: nome e ação, em pares. Sem nada, some. */
    private void dicas(Object... passos) {
        dicas.removeAllViews();
        Object[] pares = passos;
        if (paraLer != null) {
            String t = paraLer;
            pares = java.util.Arrays.copyOf(passos, passos.length + 2);
            pares[passos.length] = "Ouvir";
            pares[passos.length + 1] = (Runnable) () -> ler(t);
        }
        for (int i = 0; i + 1 < pares.length; i += 2) {
            Button b = new Button(this, null, 0, R.style.BotaoLeve);
            Runnable r = (Runnable) pares[i + 1];
            b.setText((String) pares[i]);
            b.setBackgroundResource(R.drawable.pilula);
            b.setOnClickListener(v -> comecar(r));
            LinearLayout.LayoutParams l = new LinearLayout.LayoutParams(LinearLayout.LayoutParams.WRAP_CONTENT, LinearLayout.LayoutParams.WRAP_CONTENT);
            l.setMargins(Folha.dp(this, 4), Folha.dp(this, 4), Folha.dp(this, 4), Folha.dp(this, 4));
            dicas.addView(b, l);
        }
        View volta = findViewById(R.id.dicasRolagem);
        volta.setVisibility(dicas.getChildCount() == 0 ? View.GONE : View.VISIBLE);
        volta.scrollTo(0, 0);
    }

    /** Ele pediu para ouvir: vale mesmo com a voz em "Menos o pessoal" ou "Nada". */
    private void ler(String t) {
        paraLer = t;
        dicas();
        if (voz.semVoz()) quantum(SEM_VOZ);
        else voz.dizer(t);
    }

    private boolean janelaAberta() { return folha != null && folha.isShowing() || relogio != null && relogio.isShowing(); }

    private void fecharJanelas() {
        if (folha != null) folha.dismiss();
        if (relogio != null) relogio.dismiss();
    }

    private Folha folha(String titulo) {
        fecharJanelas();
        folha = new Folha(this, titulo, () -> atalhoEm = SystemClock.elapsedRealtime());
        return folha;
    }

    /** O botão tocado já diz a ação inteira, e ela só abre uma tela ou se desfaz com outro toque. */
    private void jaPedido(Pedido p) {
        Aparelho.Acao a = aparelho.preparar(p);
        if (a != null) quantum(aparelho.executar(p, a));
    }

    private void lanterna(boolean ligar) {
        Pedido p = Pedido.de(Pedido.Tipo.LANTERNA, ligar ? 1 : 0, 0);
        String r = aparelho.executar(p, aparelho.preparar(p));
        quantum(r);
        if (aparelho.lanternaLigada) dicas("Desligar a lanterna", (Runnable) () -> lanterna(false));
    }

    private void escrever(String titulo, String dica, int maximo, String botao, java.util.function.Consumer<String> r) {
        Folha f = folha(titulo).campo(dica, maximo);
        f.principal(botao, () -> r.accept(f.escrito())).abrir();
    }

    private void novaMensagem() {
        escrever("Mandar mensagem", "O que você quer dizer?", 1000, "Escolher para quem", t -> jaPedido(Pedido.de(Pedido.Tipo.MENSAGEM, t)));
    }

    private void novoLembrete() {
        Folha f = folha("Criar lembrete").campo("Do que eu lembro você?", Interprete.MAX_LEMBRETE);
        java.time.ZonedDateTime agora = java.time.ZonedDateTime.now();
        f.grupo("Toque na hora para criar")
                .botao("Em 30 minutos", () -> marcar(f.escrito(), System.currentTimeMillis() + 30 * 60_000L))
                .botao("Em 1 hora", () -> marcar(f.escrito(), System.currentTimeMillis() + 60 * 60_000L));
        if (agora.getHour() < 19) f.botao("Hoje, 19:00", () -> marcar(f.escrito(), as(0, 19, 0)));
        f.botao("Amanhã, 8:00", () -> marcar(f.escrito(), as(1, 8, 0)))
                .botao("Outra hora…", () -> escolherHora((h, m) -> marcar(f.escrito(), as(0, h, m) > System.currentTimeMillis() ? as(0, h, m) : as(1, h, m))))
                .abrir();
    }

    private static long as(int dias, int hora, int minuto) {
        return java.time.LocalDate.now().plusDays(dias).atTime(hora, minuto).atZone(java.time.ZoneId.systemDefault()).toInstant().toEpochMilli();
    }

    private interface Hora { void em(int hora, int minuto); }

    private void escolherHora(Hora r) {
        java.time.LocalTime t = java.time.LocalTime.now().plusHours(1);
        relogio = new android.app.TimePickerDialog(this, (v, h, m) -> {
            atalhoEm = SystemClock.elapsedRealtime();
            r.em(h, m);
        }, t.getHour(), 0, true);
        if (Build.VERSION.SDK_INT < 33 && relogio.getWindow() != null) relogio.getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        relogio.show();
    }

    /** O texto e a hora foram escolhidos por ele nesta tela: cria na hora e deixa desfazer. */
    private void marcar(String texto, long quando) {
        comAvisos(() -> {
            if (quando <= System.currentTimeMillis()) {
                quantum("Essa hora já passou. Não criei nada.");
                return;
            }
            if (!Lembretes.criar(this, quando, texto)) {
                quantum("Não consegui criar. O limite é de " + Lembretes.MAX + " lembretes: apague algum e tente de novo.");
                return;
            }
            Lembretes.Lembrete novo = null;
            for (Lembretes.Lembrete l : Lembretes.todos(this)) if (l.quando == quando && l.texto.equals(texto)) novo = l;
            Lembretes.Lembrete criado = novo;
            quantum("Combinado. Lembro você " + Lembretes.dia(quando) + ": " + texto);
            if (criado != null) dicas("Desfazer", (Runnable) () -> {
                Lembretes.tirar(this, criado.id);
                quantum("Tirei o lembrete.");
            }, "Ver lembretes", (Runnable) this::mostrarLembretes);
        });
    }

    /** Só nomes: escolher aqui leva ao mesmo cartão de sempre, e nada é feito sem a autorização. */
    private void usarApp() {
        Folha f = folha("Usar um app").texto("Escolha o app. Eu mostro todos os passos e espero a sua autorização.");
        List<String> meus = new ArrayList<>();
        for (String pacote : Mexer.liberados(this)) meus.add(nomeDoPacote(pacote));
        if (meus.isEmpty() && aparelho.achar("YouTube") != null) meus.add("YouTube");
        for (String nome : meus) f.botao(nome, () -> escrever("Pesquisar no " + nome, "O que você procura?", 200, "Pesquisar", t -> mexer(Pedido.mexer(nome, "pesquise \"" + t.replaceAll("[\"“”\\s]+", " ").trim() + "\""))));
        f.principal("Escolher outro app", this::escolherApp).abrir();
    }

    private void escolherApp() {
        TextView espera = linha("QUANTUM", "Vendo quais apps dá para usar…");
        // São muitas perguntas ao Android, uma por app: fora da tela, para ela não travar.
        fundo.execute(() -> {
            List<Aparelho.App> podem = new ArrayList<>();
            for (Aparelho.App a : aparelho.todos()) if (!Mexer.liberado(this, a.pacote) && Mexer.motivoDoApp(this, a.pacote, a.nome) == null) podem.add(a);
            principal.post(() -> {
                if (isDestroyed()) return;
                linhas.removeView(espera);
                if (linhas.getChildCount() == 0) mostrarInicio(true);
                if (!visivel || janelaAberta() || confirmar != null || ocupado) return;
                Folha f = folha("Qual app eu posso usar?").texto("Bancos, pagamentos, senhas e ajustes do celular não aparecem aqui: neles eu nunca mexo.");
                for (Aparelho.App a : podem) f.opcao(a.nome, () -> proporLiberar(a, null));
                f.abrir();
            });
        });
    }

    private void tirarApp() {
        Folha f = folha("Tirar qual app?");
        for (String pacote : Mexer.liberados(this)) {
            String nome = nomeDoPacote(pacote);
            f.opcao(nome, () -> quantum(Mexer.liberar(this, pacote, false) ? "Tirei o " + nome + " da lista. Não mexo mais nele." : "Não consegui mudar a lista. Tente de novo."));
        }
        f.abrir();
    }

    private void responderQual() {
        List<Aviso> todos = Notificacoes.liberado(this) ? Notificacoes.abertas(this) : null;
        Folha f = folha("Responder a quem?");
        boolean tem = false;
        if (todos != null) for (Aviso a : todos) {
            if (a.conversa.isEmpty() || a.motivoNaoResponder() != null) continue;
            tem = true;
            f.opcao(a.conversa + (a.grupo ? " (grupo)" : "") + " · " + a.app, () -> escrever("Responder a " + a.conversa, "Sua resposta", Interprete.MAX_RESPOSTA, "Ver antes de enviar",
                    // Fica só com esta conversa: outra de mesmo nome, em outro app, não entra.
                    t -> responder(Pedido.responder(a.conversa, a.grupo, t), List.of(a), "")));
        }
        if (tem) f.abrir();
        else quantum("Nenhuma notificação aberta dá para responder por aqui.");
    }

    private void apagarQual() {
        Folha f = folha("Apagar qual lembrete?");
        for (Lembretes.Lembrete l : Lembretes.todos(this)) f.opcao(l.toString(), () -> {
            Lembretes.tirar(this, l.id);
            quantum("Apaguei: " + l.texto);
            dicas("Desfazer", (Runnable) () -> quantum(l.quando <= System.currentTimeMillis() ? "Não deu para voltar: a hora já passou." : Lembretes.criar(this, l.quando, l.texto) ? "Pronto, o lembrete voltou." : "Não consegui criar o lembrete de novo."));
        });
        f.abrir();
    }

    private void esquecerQual() {
        Folha f = folha("Esquecer o quê?");
        for (Memoria.Nota n : Memoria.todas(this)) f.opcao(n.texto, () -> proporEsquecer(List.of(n)));
        f.abrir();
    }

    private void mais() {
        folha("Mais")
                .grupo("No celular")
                .botao(aparelho.lanternaLigada ? "Desligar lanterna" : "Lanterna", () -> lanterna(!aparelho.lanternaLigada))
                .botao("Câmera", () -> jaPedido(Pedido.de(Pedido.Tipo.CAMERA)))
                .botao("Ligar para alguém", () -> jaPedido(Pedido.de(Pedido.Tipo.LIGAR)))
                .botao("Alarme", () -> escolherHora((h, m) -> cumprir(Pedido.de(Pedido.Tipo.ALARME, h, m))))
                .botao("Como chegar", () -> escrever("Como chegar", "Para onde?", 200, "Abrir o mapa", t -> jaPedido(Pedido.de(Pedido.Tipo.ROTA, t))))
                .botao("Pesquisar na internet", () -> escrever("Pesquisar na internet", "O que você procura?", 200, "Pesquisar", t -> jaPedido(Pedido.de(Pedido.Tipo.PESQUISA, t))))
                .grupo("Música")
                .botao("Tocar…", () -> escrever("Tocar música", "Música ou artista", 200, "Tocar", t -> jaPedido(Pedido.de(Pedido.Tipo.TOCAR, t))))
                .botao("Pausar", () -> jaPedido(Pedido.de(Pedido.Tipo.MUSICA, android.view.KeyEvent.KEYCODE_MEDIA_PAUSE, 0)))
                .botao("Continuar", () -> jaPedido(Pedido.de(Pedido.Tipo.MUSICA, android.view.KeyEvent.KEYCODE_MEDIA_PLAY, 0)))
                .botao("Próxima", () -> jaPedido(Pedido.de(Pedido.Tipo.MUSICA, android.view.KeyEvent.KEYCODE_MEDIA_NEXT, 0)))
                .grupo("Suas coisas")
                .botao("Agenda da semana", () -> agenda(Pedido.de(Pedido.Tipo.AGENDA_VER, 0, 7)))
                .botao("Meus lembretes", this::mostrarLembretes)
                .botao("Memória", () -> verMemoria(Pedido.de(Pedido.Tipo.MEMORIA_VER)))
                .botao("Bateria e espaço", () -> quantum(aparelho.ler(Pedido.de(Pedido.Tipo.BATERIA)) + "\n" + aparelho.ler(Pedido.de(Pedido.Tipo.ESPACO))))
                .grupo("Autorizações")
                .botao("Pedidos do PC", this::autorizarPc)
                .botao("Apps que eu uso", () -> liberar(Pedido.liberar("", -1)))
                .grupo("Voz")
                .botao("Voz das respostas", this::vozDasRespostas)
                .botao(VigiaVoz.ligada(this) ? "Chamar por voz: ligado" : "Chamar por voz", this::chamarPorVoz)
                .principal("Ajustes", this::ajustes)
                .abrir();
    }

    private void autorizarPc() {
        if (ponte.endereco() == null) {
            quantum("Antes, ligue a IA: é por ela que o pedido do PC chega aqui.");
            dicas("Ligar a IA", (Runnable) this::pedirEndereco);
        } else startActivity(new Intent(this, TelaGuardiao.class).setAction(TelaGuardiao.CONFIGURAR));
    }

    private void digitado() {
        porVoz = ouvido.ligado() && !soResposta;
        // Antes de calar: o fim da fala abriria o microfone para o "sim".
        simFalado = false;
        voz.calar();
        enviar();
    }

    private void enviar() {
        String t = entrada.getText().toString().trim();
        if (t.isEmpty() || ocupado) return;
        entrada.setText("");
        atender(t, false);
    }

    private void atender(String t, boolean falado) { atender(t, falado, true); }

    /** Diz que a conversa acabou. */
    static boolean encerra(String t) {
        return Interprete.semCortesia(t).matches("(?:par(?:ar?|e)|encerr(?:ar?|e)|termin(?:ar?|e)|deslig(?:ar?|ue))(?: de ouvir| a conversa| a escuta| o microfone)?|chega|tchau|ate (?:logo|mais)|silencio|(?:e )?so isso");
    }

    /** Com anotar falso, a frase veio do celular bloqueado e pode ser de outra pessoa. */
    private void atender(String t, boolean falado, boolean anotar) {
        fecharCartao();
        String ler = paraLer;
        linha("Você", t);
        if (Interprete.desligarChamada(t)) {
            if (getSystemService(android.app.KeyguardManager.class).isKeyguardLocked()) {
                quantum("Desbloqueie o celular e repita o pedido.");
            } else {
                propor("Desligar a chamada por voz? A conversa atual continua.", () -> {
                    VigiaVoz.desligar(this);
                    quantum("Desliguei a chamada por voz.");
                });
            }
            return;
        }
        if (Interprete.todosOsApps(t)) {
            quantum("Nenhum acesso foi alterado. Escolha um app por vez em Mais, Apps que eu uso.");
            return;
        }
        if (ler != null && pedeLeitura(t)) {
            ler(ler);
            return;
        }
        if (anexo == null && pedeLeitura(t)) {
            quantum("Não há nada para eu ler agora.");
            return;
        }
        if (falado && encerra(t)) {
            ouvido.desligar("Parei de ouvir.");
            return;
        }
        if (falado && Interprete.normalizar(t).matches("(?:(?:quantum|ok|oi|ta bom|certo) )*(?:muito )?(?:obrigad[oa]|valeu)(?: quantum| por favor)?")) {
            quantum("De nada.");
            return;
        }
        // O texto da tela ou de outro app espera uma pergunta: aí a frase é uma só.
        Varios.Lista varios = anexo == null ? Varios.entender(t) : null;
        if (varios != null && variasTarefas(varios)) return;
        Pedido p = Interprete.entender(t);
        if (falado && anotar) Pedidos.anotar(this, p, t);
        direto = falado && p.tipo == Pedido.Tipo.PERGUNTA && (!Interprete.pareceAcao(t) || paraIa != null && pedeIa(t));
        cumprir(p);
        direto = false;
    }

    private static boolean pedeIa(String t) {
        return Interprete.semCortesia(t).matches("(?:pergunt(?:ar?|e)|mand(?:ar?|e)|envi(?:ar?|e)) (?:isso |tambem )*(?:para|pra|a) (?:a )?ia");
    }

    private void cumprir(Pedido p) {
        if (p.soLeitura()) quantum(aparelho.ler(p));
        else if (p.tipo == Pedido.Tipo.PERGUNTA) perguntaLivre(p.texto);
        else if (p.tipo == Pedido.Tipo.GUARDAR) guardar(p.texto);
        else if (p.tipo == Pedido.Tipo.MEMORIA_VER) verMemoria(p);
        else if (p.tipo == Pedido.Tipo.ESQUECER) esquecer(p.texto);
        else if (p.tipo == Pedido.Tipo.RESPONDER || p.tipo.name().startsWith("AVISOS_")) avisos(p);
        else if (p.tipo == Pedido.Tipo.LEMBRAR) lembrar(p);
        else if (p.tipo == Pedido.Tipo.LEMBRETES_VER) mostrarLembretes();
        else if (p.tipo == Pedido.Tipo.LEMBRETES_APAGAR) apagarLembretes(p);
        else if (p.tipo == Pedido.Tipo.AGENDA_VER) agenda(p);
        else if (p.tipo == Pedido.Tipo.DIA) dia();
        else if (p.tipo == Pedido.Tipo.MEXER) mexer(p);
        else if (p.tipo == Pedido.Tipo.LIBERAR) liberar(p);
        else {
            Aparelho.Acao a = aparelho.preparar(p);
            if (a == null) quantum("Não achei um app com o nome \"" + p.texto + "\".");
            else {
                propor(a.descricao, () -> quantum(aparelho.executar(p, a)));
                verbo(verboDe(p));
                aceitarSim(List.of(p));
            }
        }
    }

    /** Mostra todas as tarefas num cartão só. Falso se, olhando melhor, a frase é um pedido só. */
    private boolean variasTarefas(Varios.Lista l) {
        if (l.motivo != null) {
            quantum(l.motivo + " Não fiz nada. Peça de novo, separado.");
            return true;
        }
        StringBuilder s = new StringBuilder("Fazer tudo isto agora, uma tarefa depois da outra, com uma autorização só:\n");
        List<Runnable> tarefas = new ArrayList<>();
        List<String> feito = new ArrayList<>();
        boolean avisa = false, pessoal = false, soLer = true;
        for (Pedido p : l.tarefas) {
            String diz;
            Runnable faz;
            soLer &= Varios.leitura(p);
            if (Varios.leitura(p)) {
                diz = p.tipo == Pedido.Tipo.HORA ? "Dizer a hora" : p.tipo == Pedido.Tipo.CONTA ? "Dizer o resultado da conta" : p.tipo == Pedido.Tipo.BATERIA ? "Dizer a bateria" : "Dizer o espaço livre";
                faz = () -> feito.add(aparelho.ler(p));
            } else if (p.tipo == Pedido.Tipo.LEMBRAR) {
                long quando = Lembretes.quando(p, java.time.ZonedDateTime.now());
                if (quando < 0) {
                    quantum("A hora do lembrete já passou hoje. Não fiz nada. Diga outra hora ou \"amanhã\".");
                    return true;
                }
                avisa = true;
                diz = "Criar um lembrete para " + Lembretes.dia(quando) + ": " + p.texto;
                faz = () -> feito.add(quando <= System.currentTimeMillis() ? "A hora do lembrete passou enquanto o cartão estava aberto. Não criei."
                        : Lembretes.criar(this, quando, p.texto) ? "Lembrete criado para " + Lembretes.dia(quando) + "." : "Não consegui criar o lembrete. O limite é de " + Lembretes.MAX + ".");
            } else if (p.tipo == Pedido.Tipo.GUARDAR) {
                String motivo = Privacidade.motivoParaNaoGuardar(p.texto);
                if (motivo != null) {
                    quantum("Não guardo isso: " + motivo + ". Não fiz nada.");
                    return true;
                }
                pessoal = true;
                diz = "Guardar na memória, só neste celular: " + p.texto;
                faz = () -> feito.add(Memoria.guardar(this, p.texto) ? "Guardado." : "Não consegui guardar na memória. O limite é de " + Memoria.MAX + " anotações.");
            } else {
                Aparelho.Acao a = aparelho.preparar(p);
                if (a == null) {
                    if (Varios.podeSerUmSo(l.tarefas)) return false;
                    quantum("Não achei um app com o nome \"" + p.texto + "\". Não fiz nada.");
                    return true;
                }
                diz = a.descricao;
                faz = () -> feito.add(p.tipo == Pedido.Tipo.ALARME || p.tipo == Pedido.Tipo.TIMER ? aparelho.pedirAoRelogio(p, a) : aparelho.executar(p, a));
            }
            s.append("\n").append(tarefas.size() + 1).append(". ").append(diz.replaceAll("\\s*\n+\\s*", " "));
            tarefas.add(faz);
        }
        Runnable tudo = () -> {
            for (Runnable r : tarefas) r.run();
            quantum(String.join("\n", feito));
            // A última tarefa pode ter aberto outra tela: o resultado termina de ser falado mesmo assim.
            falaAteOFim = true;
        };
        // Dizer a hora e a bateria nunca pediu autorização.
        if (soLer) {
            for (Runnable r : tarefas) r.run();
            quantum(String.join("\n", feito));
            return true;
        }
        boolean precisaAvisar = avisa;
        Runnable vai = () -> { if (precisaAvisar) comAvisos(tudo); else tudo.run(); };
        if (pessoal) proporSemFalar(s.toString(), vai);
        else propor(s.toString(), vai);
        verbo("Fazer tudo");
        aceitarSim(l.tarefas);
        return true;
    }

    /** Lanterna, volume, música, alarme, timer, lembrete e abrir app: o que ele escolheu poder confirmar falando. */
    private static boolean simples(Pedido p) {
        switch (p.tipo) {
            case LANTERNA: case VOLUME: case MUSICA: case TOCAR: case ALARME: case TIMER: case LEMBRAR: case ABRIR_APP: return true;
            default: return Varios.leitura(p);
        }
    }

    private static final String DIGA = "Diga sim, ou toque no botão.";

    /** Depois do cartão pronto: se tudo nele é simples e foi pedido por voz, com o celular desbloqueado, ouve um "sim". */
    private void aceitarSim(List<Pedido> tarefas) {
        for (Pedido p : tarefas) if (!simples(p)) return;
        // Só com o cartão inteiro lido e o microfone liberado: ele precisa ouvir tudo o que está confirmando.
        if (!VigiaVoz.temMicrofone(this) || !Ouvido.existe(this) || !Fala.cabe(cartaoTexto.getText() + "\n" + DIGA)) return;
        if (!porVoz || confirmar == null || getSystemService(android.app.KeyguardManager.class).isKeyguardLocked()) return;
        if (fora || voz.semVoz() || Fala.modo(this) == Fala.NADA) return;
        Runnable pedido = confirmar;
        String conteudo = cartaoTexto.getText().toString();
        simFalado = false;
        voz.dizer(conteudo + "\n" + DIGA, () -> {
            if (pedido != confirmar || !conteudo.contentEquals(cartaoTexto.getText()) || !visivel || fora
                    || Fala.modo(this) == Fala.NADA || !porVoz
                    || getSystemService(android.app.KeyguardManager.class).isKeyguardLocked()) return;
            simFalado = true;
            naoEntendi = 0;
            ouvido.conferir();
            ouvirSim();
        });
    }

    /** Num pedido chamado pela palavra, o microfone já fechou: abre só para a resposta, depois de terminar de falar. */
    private void ouvirSim() {
        if (simFalado && visivel && !voz.falando() && !ouvido.ligado() && VigiaVoz.temMicrofone(this)) {
            conversar(true);
            soResposta = ouvido.ligado();
        }
    }

    /** Só uma resposta curta e inteira vale. Frase comprida com um "sim" no meio pode ser conversa com outra pessoa. */
    static int simOuNao(String t) {
        // "Pode?" é pergunta.
        if (t.trim().endsWith("?")) return 0;
        String n = Interprete.normalizar(t).replaceAll("^quantum | quantum$", "");
        if (n.matches("(?:sim|pode|pode sim|sim pode|pode fazer|sim pode fazer|confirmo|eu confirmo|sim por favor)")) return 1;
        return n.matches("(?:nao|agora nao|cancel[ae]r?|deixa|deixa pra la|para|pare)(?: .*)?") ? -1 : 0;
    }

    private void responderCartao(String t) {
        int r = simOuNao(t);
        if (r > 0 && !getSystemService(android.app.KeyguardManager.class).isKeyguardLocked()) {
            Runnable faz = confirmar;
            fecharCartao();
            linha("Você", t);
            faz.run();
        } else if (r < 0) findViewById(R.id.cancelar).performClick();
        else if (++naoEntendi < 2) {
            dizer("Não entendi. Diga sim ou não, ou toque no botão.");
            ouvirSim();
        } else {
            simFalado = false;
            dizer("Fico esperando o seu toque.");
            ouvido.conferir();
        }
    }

    private static String verboDe(Pedido p) {
        switch (p.tipo) {
            case ALARME: return "Criar alarme";
            case TIMER: return "Iniciar";
            case LANTERNA: return p.a == 1 ? "Ligar" : "Desligar";
            case VOLUME: return p.a > 0 ? "Aumentar" : "Diminuir";
            case MENSAGEM: return "Escolher para quem";
            case PESQUISA: return "Pesquisar";
            case TOCAR: return "Tocar";
            case MUSICA: return "Pode mudar";
            default: return "Abrir";
        }
    }

    /** O botão diz a ação, no lugar de um "Fazer" igual para tudo. */
    private void verbo(String t) { ((Button) findViewById(R.id.fazer)).setText(t); }

    /** Se ele mesmo guardou a resposta, ela basta. A pergunta só vai para a IA, sem a nota, se ele pedir. */
    private void perguntaLivre(String t) {
        String n = Interprete.semCortesia(t);
        if (pedeIa(t)) {
            if (paraIa == null) quantum("O que você quer perguntar? Escreva a pergunta inteira.");
            else proporPergunta(paraIa, null);
            return;
        }
        boolean achou = anexo == null && (n.matches("(?:qual|quais|quando|onde|quem|quanto|quantos|quanta|quantas)\\b.*") || n.matches("(?:como|(?:voce )?(?:sabe|lembra))\\b.* (?:meu|minha|meus|minhas|me|eu)\\b.*")) && mostrarNotas(n, t);
        if (!achou) proporPergunta(t, anexo);
    }

    private boolean mostrarNotas(String assunto, String pergunta) {
        List<Memoria.Nota> l = Memoria.sobre(this, assunto);
        // O que ele guardou é pessoal: só é lido em voz alta se ele quiser.
        if (l.isEmpty()) return false;
        boolean ia = ponte.endereco() != null;
        paraIa = ia ? pergunta : null;
        pessoal("Você me mandou guardar:\n" + Memoria.lista(l) + (ia ? "\n\nSe não era isso, pergunte à IA." : ""));
        if (ia) dicas("Perguntar à IA", (Runnable) () -> proporPergunta(pergunta, null));
        return true;
    }

    private void guardar(String t) {
        String motivo = Privacidade.motivoParaNaoGuardar(t);
        if (motivo != null) {
            quantum("Não guardo isso: " + motivo + ".");
            return;
        }
        for (Memoria.Nota n : Memoria.todas(this)) {
            if (Interprete.normalizar(n.texto).equals(Interprete.normalizar(t))) {
                quantum("Isso já está guardado.");
                return;
            }
        }
        proporSemFalar("Guardar na memória do QUANTUM:\n\n" + t + "\n\nFica só neste celular, até você mandar esquecer. Não vai para a IA.",
                () -> quantum(Memoria.guardar(this, t) ? "Guardado." : "Não consegui guardar. O limite é de " + Memoria.MAX + " anotações: esqueça alguma e tente de novo."));
        verbo("Guardar");
    }

    private void verMemoria(Pedido p) {
        if (!p.texto.isEmpty()) {
            // "O que você sabe sobre buracos negros?" sem nota nenhuma é pergunta para a IA.
            if (!mostrarNotas(p.texto, p.quem)) proporPergunta(p.quem, anexo);
            return;
        }
        List<Memoria.Nota> l = Memoria.todas(this);
        Runnable nova = () -> escrever("Guardar na memória", "Por exemplo: meu sapato é 42", Interprete.MAX_MEMORIA, "Ver antes de guardar", this::guardar);
        if (l.isEmpty()) {
            quantum("Ainda não guardei nada sobre você.");
            dicas("Guardar algo", nova);
        } else {
            pessoal("Você me mandou guardar:\n" + Memoria.lista(l));
            dicas("Guardar algo", nova, "Esquecer algo", (Runnable) this::esquecerQual);
        }
    }

    private void esquecer(String assunto) {
        List<Memoria.Nota> l = assunto.isEmpty() ? Memoria.todas(this) : Memoria.sobre(this, assunto);
        if (l.isEmpty()) {
            quantum(assunto.isEmpty() ? "Não há nada guardado." : "Não achei nada guardado sobre \"" + assunto + "\".");
            dicas("Ver a memória", (Runnable) () -> verMemoria(Pedido.de(Pedido.Tipo.MEMORIA_VER)));
            return;
        }
        proporEsquecer(l);
    }

    private void proporEsquecer(List<Memoria.Nota> l) {
        proporSemFalar("Esquecer " + (l.size() == 1 ? "esta anotação" : "estas " + l.size() + " anotações") + ". Não dá para desfazer.\n\n" + Memoria.lista(l),
                () -> quantum(Memoria.esquecer(this, l) ? "Esqueci." : "Não consegui apagar agora. Tente de novo."));
        verbo("Esquecer");
    }

    private void lembrar(Pedido p) {
        long quando = Lembretes.quando(p, java.time.ZonedDateTime.now());
        if (quando < 0) {
            quantum("Essa hora já passou hoje. Diga outra hora ou \"amanhã\".");
            return;
        }
        propor("Criar um lembrete para " + Lembretes.dia(quando) + ":\n\n" + p.texto + "\n\nFica gravado só neste celular até tocar.", () -> comAvisos(() -> {
            if (quando <= System.currentTimeMillis()) quantum("A hora passou enquanto o cartão estava aberto. Nada foi criado.");
            else if (Lembretes.criar(this, quando, p.texto)) quantum("Lembrete criado para " + Lembretes.dia(quando) + ".");
            else quantum("Não consegui criar. O limite é de " + Lembretes.MAX + " lembretes: apague algum e tente de novo.");
        }));
        verbo("Lembrar");
        aceitarSim(List.of(p));
    }

    /** Sem poder avisar, um lembrete não serve: pede a permissão antes de criar. */
    private void comAvisos(Runnable r) { comAvisos(Lembretes.podeAvisar(this), r); }

    private void comAvisos(boolean pode, Runnable r) {
        if (pode) r.run();
        else if (Build.VERSION.SDK_INT >= 33 && checkSelfPermission(android.Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) {
            pedirPermissao(android.Manifest.permission.POST_NOTIFICATIONS, r, "Sem a permissão de avisos não dá para fazer isso. Nada foi criado nem ligado. Para liberar: Configurações, Apps, QUANTUM, Notificações.");
        } else quantum("Os avisos do QUANTUM estão desligados, e isto depende deles. Nada foi criado nem ligado. Para ligar: Configurações, Apps, QUANTUM, Notificações.");
    }

    private void pedirPermissao(String qual, Runnable depois, String senao) {
        permitido = depois;
        negado = senao;
        requestPermissions(new String[] {qual}, PEDIR_PERMISSAO);
    }

    @Override
    public void onRequestPermissionsResult(int pedido, String[] quais, int[] respostas) {
        super.onRequestPermissionsResult(pedido, quais, respostas);
        Runnable r = permitido;
        permitido = null;
        if (pedido != PEDIR_PERMISSAO) return;
        if (r == null) {
            quantum("O pedido se perdeu no meio do caminho. Nada foi feito. Peça de novo.");
            return;
        }
        if (respostas.length > 0 && respostas[0] == PackageManager.PERMISSION_GRANTED) r.run();
        else quantum(negado);
    }

    private static String linhasDe(List<Lembretes.Lembrete> l) {
        StringBuilder s = new StringBuilder();
        for (Lembretes.Lembrete x : l) s.append(s.length() == 0 ? "" : "\n").append(x);
        return s.toString();
    }

    private void mostrarLembretes() {
        List<Lembretes.Lembrete> l = Lembretes.todos(this);
        if (l.isEmpty()) {
            quantum("Nenhum lembrete marcado.");
            dicas("Criar lembrete", (Runnable) this::novoLembrete);
        } else {
            pessoal(linhasDe(l));
            dicas("Criar lembrete", (Runnable) this::novoLembrete, "Apagar um", (Runnable) this::apagarQual);
        }
    }

    private void apagarLembretes(Pedido p) {
        List<Lembretes.Lembrete> saem = new ArrayList<>();
        String alvo = Interprete.normalizar(p.texto);
        for (Lembretes.Lembrete l : Lembretes.todos(this)) if ((" " + Interprete.normalizar(l.texto) + " ").contains(alvo.isEmpty() ? "" : " " + alvo + " ")) saem.add(l);
        if (saem.isEmpty()) {
            quantum(p.texto.isEmpty() ? "Nenhum lembrete marcado." : "Nenhum lembrete com \"" + p.texto + "\".");
            if (!p.texto.isEmpty()) dicas("Ver lembretes", (Runnable) this::mostrarLembretes);
            return;
        }
        proporSemFalar("Apagar " + (saem.size() == 1 ? "este lembrete" : "estes " + saem.size() + " lembretes") + ":\n\n" + linhasDe(saem), () -> {
            for (Lembretes.Lembrete l : saem) Lembretes.tirar(this, l.id);
            quantum("Apagado.");
        });
        verbo("Apagar");
    }

    private void agenda(Pedido p) {
        if (checkSelfPermission(android.Manifest.permission.READ_CALENDAR) != PackageManager.PERMISSION_GRANTED) {
            propor("O Android vai perguntar se o QUANTUM pode ver a sua agenda. Eu só olho quando você pedir, só leio em voz alta se você quiser, e não gravo nem envio nada dela.",
                    () -> pedirPermissao(android.Manifest.permission.READ_CALENDAR, () -> mostrarAgenda(p), "Sem essa permissão não vejo a agenda. Para liberar depois: Configurações, Apps, QUANTUM, Permissões."));
            verbo("Continuar");
        } else mostrarAgenda(p);
    }

    // ---------------------------------------------------------------- mexer em outros apps

    private void mexer(Pedido p) {
        List<Mexer.Passo> passos = Mexer.passos(p.texto);
        if (passos == null) {
            quantum("Não entendi todos os passos, então não faço nenhum. Diga, por exemplo: no YouTube, pesquise \"física quântica\". São até " + Mexer.MAX_PASSOS + " por vez.");
            return;
        }
        String palavra = Mexer.motivoDosPassos(passos);
        if (palavra != null) {
            quantum("Isso eu não faço: " + palavra + ".");
            return;
        }
        Aparelho.App app = aparelho.achar(p.quem);
        if (app == null) {
            quantum("Não achei um app com o nome \"" + p.quem + "\".");
            return;
        }
        String motivo = Mexer.motivoDoApp(this, app.pacote, app.nome);
        if (motivo != null) {
            quantum("No " + app.nome + " eu não mexo: " + motivo + ".");
            return;
        }
        if (!Mexer.liberado(this, app.pacote)) {
            proporLiberar(app, () -> mexer(p));
            return;
        }
        if (!Mao.ligado()) {
            proporSemFalar("Para tocar e digitar em outros apps, você precisa ligar o acesso do QUANTUM na Acessibilidade do Android. É uma vez só.\n\n"
                    + "O risco: é um acesso forte, o mesmo que golpes usam, porque permite ver e tocar em qualquer tela. O QUANTUM só o usa durante uma tarefa sua, nos apps da sua lista e depois da sua autorização. Se algum app de banco reclamar, desligue em Mais, Ajustes.\n\n"
                    + "Na próxima tela, toque em QUANTUM e ligue. Se aparecer configuração restrita: Configurações, Apps, QUANTUM, ⋮, Permitir configurações restritas. Se o Play Protect avisar, não o desligue: me conte.",
                    () -> abrirOuAvisar(new Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS)));
            verbo("Abrir");
            dizer("Falta ligar o acesso. Leia o cartão.");
            return;
        }
        boolean umaVez = !Mexer.cadaPasso(this);
        StringBuilder s = new StringBuilder("Abrir o " + app.nome + (umaVez ? " e, com esta autorização só, fazer lá:\n" : " e, lá, pedir seu toque antes de cada passo:\n"));
        for (int i = 0; i < passos.size(); i++) s.append("\n").append(i + 1).append(". ").append(passos.get(i));
        for (Mexer.Passo x : passos) {
            if (x.verbo != Mexer.Verbo.DIGITAR || x.alvo.isEmpty()) continue;
            s.append("\n\nSe esse campo estiver escondido, toco antes no botão que o abre.");
            break;
        }
        proporSemFalar(s + (umaVez ? "\n\nSigo sozinho só na pesquisa, nas abas e nos itens de lista com o mesmo nome. O resto, como enviar, publicar, apagar, ligar e escrever numa conversa, ainda espera o seu toque lá." : "") + "\n\nO botão Parar fica à vista o tempo todo.", () -> {
            if (!Mao.comecar(app.pacote, app.nome, passos, umaVez)) {
                quantum("O acesso caiu ou o app saiu da lista. Nada foi feito. Peça de novo.");
                return;
            }
            quantum("Abrindo o " + app.nome + ". " + (umaVez ? "Faço os passos e aviso se precisar do seu toque." : "Confira cada passo no cartão que aparece lá."));
            abrirOuAvisar(app.abrir);
        });
        verbo("Começar");
        dizer("Confira os passos no cartão.");
    }

    private void proporLiberar(Aparelho.App app, Runnable depois) {
        propor("Liberar o " + app.nome + " para o QUANTUM tocar e digitar nele?\n(" + app.pacote + ")\n\nCada pedido ainda vai pedir a sua autorização, e o que não tem volta, também o seu toque na hora. A lista fica só neste celular. Para tirar depois: Mais, Apps que eu uso.", () -> {
            if (!Mexer.liberar(this, app.pacote, true)) quantum("Não consegui guardar a lista. Tente de novo.");
            else {
                quantum("O " + app.nome + " está liberado.");
                if (depois != null) depois.run();
                // Um toque duplo não pode aprovar o cartão seguinte sem ele ler.
                liberaEm = SystemClock.elapsedRealtime() + 1000;
            }
        });
        verbo("Liberar");
    }

    private void liberar(Pedido p) {
        if (p.a < 0) {
            StringBuilder s = new StringBuilder();
            for (String pacote : Mexer.liberados(this)) s.append("\n• ").append(nomeDoPacote(pacote));
            quantum(s.length() == 0 ? "Ainda não posso mexer em nenhum app." : "Só mexo nestes, " + (Mexer.cadaPasso(this) ? "com seu toque em cada passo:" : "com uma autorização por pedido:") + s);
            if (s.length() == 0) dicas("Liberar um app", (Runnable) this::escolherApp);
            else dicas("Liberar um app", (Runnable) this::escolherApp, "Tirar um app", (Runnable) this::tirarApp,
                    Mexer.cadaPasso(this) ? "Autorizar uma vez só" : "Pedir em cada passo", (Runnable) () -> {
                        boolean cada = !Mexer.cadaPasso(this);
                        quantum(!Mexer.pedirCadaPasso(this, cada) ? "Não consegui mudar. Tente de novo." : cada ? "Certo. Peço seu toque em cada passo." : "Certo. Uma autorização vale para o pedido todo, menos para o que não tem volta.");
                    });
            return;
        }
        Aparelho.App app = aparelho.achar(p.quem);
        if (app == null) {
            quantum("Não achei um app com o nome \"" + p.quem + "\".");
            return;
        }
        if (p.a == 0) {
            // Tirar um acesso não precisa de cartão.
            boolean estava = Mexer.liberado(this, app.pacote);
            quantum(!estava ? "O " + app.nome + " não estava na lista." : Mexer.liberar(this, app.pacote, false) ? "Tirei o " + app.nome + " da lista. Não mexo mais nele." : "Não consegui mudar a lista. Tente de novo.");
            return;
        }
        String motivo = Mexer.motivoDoApp(this, app.pacote, app.nome);
        if (motivo != null) quantum("O " + app.nome + " não pode ser liberado: " + motivo + ".");
        else if (Mexer.liberado(this, app.pacote)) quantum("O " + app.nome + " já está liberado.");
        else proporLiberar(app, null);
    }

    private String nomeDoPacote(String pacote) {
        try {
            return getPackageManager().getApplicationInfo(pacote, 0).loadLabel(getPackageManager()).toString();
        } catch (PackageManager.NameNotFoundException e) {
            return pacote;
        }
    }

    /** Só junta o que já dá para ver separado. Não pede permissão, não grava e não manda nada para a IA. */
    private void dia() {
        Context c = getApplicationContext();
        java.time.LocalDate hoje = java.time.LocalDate.now();
        boolean podeAgenda = checkSelfPermission(android.Manifest.permission.READ_CALENDAR) == PackageManager.PERMISSION_GRANTED;
        List<Aviso> abertas = Notificacoes.liberado(this) ? Notificacoes.abertas(this) : null;
        String avisos = !Notificacoes.liberado(this) ? "ainda sem acesso."
                : abertas == null ? "o Android ainda está ligando o acesso. Tente de novo em alguns segundos."
                : Aviso.contagem(abertas).isEmpty() ? "nenhuma." : Aviso.contagem(abertas) + ".";
        List<Lembretes.Lembrete> deHoje = new ArrayList<>();
        long fim = hoje.plusDays(1).atStartOfDay(java.time.ZoneId.systemDefault()).toInstant().toEpochMilli();
        for (Lembretes.Lembrete l : Lembretes.todos(this)) if (l.quando < fim) deHoje.add(l);
        int minha = geracao;
        fundo.execute(() -> {
            String t = podeAgenda ? Agenda.ler(c, hoje, 1) : null;
            String agenda = !podeAgenda ? " ainda sem acesso."
                    // A primeira linha é a data, que aqui sobraria.
                    : t == null ? " não consegui ler agora." : t.isEmpty() ? " nada marcado." : t.substring(t.indexOf('\n'));
            principal.post(() -> {
                if (isDestroyed() || minha != geracao) return;
                // Pessoal: só é lido em voz alta se ele quiser.
                pessoal("Seu dia\n\nAgenda de hoje:" + agenda + "\n\nLembretes de hoje:" + (deHoje.isEmpty() ? " nenhum." : "\n" + linhasDe(deHoje))
                        + "\n\nNotificações abertas: " + avisos);
                Runnable ver = () -> cumprir(Pedido.de(Pedido.Tipo.AVISOS_VER));
                Runnable semana = () -> agenda(Pedido.de(Pedido.Tipo.AGENDA_VER, 0, podeAgenda ? 7 : 1));
                dicas(abertas == null ? "Liberar notificações" : "Ver notificações", ver, podeAgenda ? "Ver a semana" : "Liberar agenda", semana, "Criar lembrete", (Runnable) this::novoLembrete);
            });
        });
    }

    private void mostrarAgenda(Pedido p) {
        Context c = getApplicationContext();
        int minha = geracao;
        fundo.execute(() -> {
            String t = Agenda.ler(c, java.time.LocalDate.now().plusDays(p.a), p.b);
            principal.post(() -> {
                if (isDestroyed() || minha != geracao) return;
                if (t == null) quantum("Não consegui ler a agenda agora.");
                else if (t.isEmpty()) quantum("Nada na agenda " + (p.b > 1 ? "nos próximos 7 dias." : p.a == 0 ? "hoje." : p.a == 1 ? "amanhã." : "depois de amanhã."));
                // Pessoal: só é lido em voz alta se ele quiser.
                else pessoal(t);
                if (t != null) dicas("Criar lembrete", (Runnable) this::novoLembrete);
            });
        });
    }

    /** O que venceu com os avisos desligados. Só sai da lista quando ele toca em "Fazer". */
    private void mostrarPerdidos() {
        List<Lembretes.Lembrete> l = Lembretes.perdidos(this);
        if (l.isEmpty() || confirmar != null || anexo != null || permitido != null) return;
        proporSemFalar("Estes lembretes passaram com os avisos do QUANTUM desligados:\n\n" + linhasDe(l) + "\n\nToque em Tirar da lista quando tiver visto. Para voltar a avisar: Configurações, Apps, QUANTUM, Notificações.", () -> {
            for (Lembretes.Lembrete x : l) Lembretes.tirar(this, x.id);
            quantum("Tirei da lista.");
        });
        verbo("Tirar da lista");
    }

    private void avisos(Pedido p) {
        if (!Notificacoes.liberado(this)) {
            propor("Abrir a configuração para você liberar as notificações ao QUANTUM.\n\nEu só vou olhar quando você pedir, sem guardar nada. "
                    + "Se o Android disser que a configuração é restrita: abra Configurações, Apps, QUANTUM, toque em ⋮, Permitir configurações restritas, e tente de novo.",
                    this::abrirAcessoAvisos);
            verbo("Abrir");
            return;
        }
        List<Aviso> todos = Notificacoes.abertas(this);
        if (todos == null) {
            android.service.notification.NotificationListenerService.requestRebind(Notificacoes.nome(this));
            quantum("O Android ainda está ligando o acesso às notificações. Tente de novo em alguns segundos. Se continuar assim, desligue e ligue de novo o acesso do QUANTUM em Configurações, Acesso a notificações.");
            return;
        }
        if (p.tipo == Pedido.Tipo.RESPONDER) {
            responder(p, Aviso.comQuem(todos, p.quem, p.a == 1), "");
            return;
        }
        List<Aviso> escolhidos = Aviso.doApp(todos, p.texto);
        if (p.a == 1 && !escolhidos.isEmpty()) escolhidos = List.of(Aviso.maisRecente(escolhidos));
        String lista = Aviso.lista(escolhidos);
        if (escolhidos.isEmpty() || (lista.isEmpty() && p.tipo != Pedido.Tipo.AVISOS_LIMPAR && p.tipo != Pedido.Tipo.AVISOS_ABRIR)) {
            quantum(p.texto.isEmpty() ? "Nenhuma notificação para mostrar." : "Nenhuma notificação de \"" + p.texto + "\".");
            return;
        }
        switch (p.tipo) {
            case AVISOS_RESUMIR: {
                List<Aviso> podem = new ArrayList<>();
                for (Aviso a : escolhidos) if (!a.reservado()) podem.add(a);
                int fora = escolhidos.size() - podem.size();
                lista = Aviso.lista(podem);
                if (lista.isEmpty()) {
                    quantum("Não há o que resumir: as notificações abertas parecem ser de banco, pagamento ou senha, e essas não vão para a IA.");
                    return;
                }
                proporPergunta("Resuma estas notificações em português, por ordem de importância. Diga o que parece pedir resposta minha.",
                        TextoDaTela.limitar("das notificações" + (fora == 0 ? "" : " (ficou de fora: " + fora + " que parece" + (fora == 1 ? "" : "m") + " de banco, pagamento ou senha)"), lista));
                break;
            }
            case AVISOS_ABRIR: {
                if (p.texto.isEmpty() && p.a == 0) {
                    quantum("De qual app? Por exemplo: abrir a notificação do WhatsApp.");
                    return;
                }
                Aviso a = Aviso.maisRecente(escolhidos);
                proporSemFalar("Abrir esta notificação:\n\n" + Aviso.todas(List.of(a)),
                        () -> quantum(Notificacoes.abrir(this, a) ? "Abri para você." : "Essa notificação mudou, saiu ou não abre nada."));
                verbo("Abrir");
                break;
            }
            case AVISOS_LIMPAR: {
                List<Aviso> saem = new ArrayList<>();
                for (Aviso a : escolhidos) if (a.limpavel) saem.add(a);
                if (saem.isEmpty()) {
                    quantum("Essas o Android não deixa limpar.");
                    return;
                }
                proporSemFalar("Limpar " + (saem.size() == 1 ? "esta notificação" : "estas " + saem.size() + " notificações") + ". Não dá para desfazer.\n\n"
                                + Aviso.todas(saem),
                        () -> {
                            int n = Notificacoes.limpar(saem);
                            quantum(n == saem.size() ? "Pedi ao Android para limpar."
                                    : "Limpei " + n + " de " + saem.size() + ". As outras mudaram depois do cartão ou já tinham saído.");
                        });
                verbo("Limpar");
                break;
            }
            default:
                // Pessoal: só é lido em voz alta se ele quiser.
                pessoal(lista);
                dicas("Resumir", (Runnable) () -> avisos(Pedido.de(Pedido.Tipo.AVISOS_RESUMIR, p.texto)), "Responder", (Runnable) this::responderQual,
                        "Limpar", (Runnable) () -> avisos(Pedido.de(Pedido.Tipo.AVISOS_LIMPAR, p.texto)));
        }
    }

    private void responder(Pedido p, List<Aviso> achadas, String antes) {
        if (achadas.isEmpty()) {
            quantum(antes + "Não achei uma notificação aberta " + (p.a == 1 ? "do grupo" : "de") + " \"" + p.quem + "\". Só consigo responder enquanto a notificação da conversa estiver aberta.");
            return;
        }
        if (achadas.size() > 1) {
            pessoal(antes + "Achei mais de uma conversa com esse nome. Diga o nome inteiro e o app, ou responda no próprio app:\n\n" + Aviso.todas(achadas));
            return;
        }
        Aviso a = achadas.get(0);
        String motivo = a.motivoNaoResponder();
        if (motivo != null) {
            quantum(antes + "Não respondo essa por aqui: " + motivo + ". Você pode pedir para eu abrir a notificação.");
            return;
        }
        proporSemFalar(antes + "Enviar esta resposta. Depois de enviada, não dá para desfazer.\n\nPara: " + a.conversa + (a.grupo ? " (grupo)" : "") + ", no " + a.app
                + (a.resposta == null || a.resposta.botao.isEmpty() ? "" : ", pelo botão «" + a.resposta.botao + "»")
                + "\n\nTexto: " + p.texto + "\n\nÚltima mensagem: " + a.ultimaMensagem(), () -> {
            switch (Notificacoes.responder(this, a, p.texto)) {
                case ENTREGUE:
                    quantum(Build.VERSION.SDK_INT >= 31 ? "Entreguei a resposta ao " + a.app + ". Confira na conversa se ela saiu."
                            : "Pedi ao " + a.app + " para enviar, mas neste Android não consigo saber se ele aceitou. Confira na conversa.");
                    break;
                case MUDOU: {
                    List<Aviso> agora = Notificacoes.abertas(this);
                    List<Aviso> achou = agora == null ? List.of() : Aviso.comQuem(agora, p.quem, p.a == 1);
                    if (achou.size() == 1 && achou.get(0).chave.equals(a.chave)) {
                        responder(p, achou, "Nada foi enviado: a conversa mudou depois do cartão.\n\n");
                        // Um toque duplo não pode aprovar o cartão novo sem ele ler.
                        liberaEm = SystemClock.elapsedRealtime() + 1500;
                    } else quantum("Nada foi enviado: a notificação dessa conversa saiu ou mudou. Peça de novo.");
                    break;
                }
                case SEM_ACESSO:
                    quantum("O acesso às notificações caiu. Nada foi enviado. Tente de novo em alguns segundos.");
                    break;
                default:
                    quantum("O " + a.app + " não aceitou a resposta. Nada foi enviado por mim.");
            }
        });
        verbo("Enviar");
        // Mensagem de outra pessoa não é lida em voz alta: pode haver gente por perto.
        dizer("Confira no cartão para quem vai e o texto.");
    }

    private void abrirAcessoAvisos() {
        try {
            if (Build.VERSION.SDK_INT >= 30) {
                startActivity(new Intent(Settings.ACTION_NOTIFICATION_LISTENER_DETAIL_SETTINGS)
                        .putExtra(Settings.EXTRA_NOTIFICATION_LISTENER_COMPONENT_NAME, Notificacoes.nome(this).flattenToString()));
                return;
            }
        } catch (ActivityNotFoundException | SecurityException e) {
            // tenta a lista geral
        }
        try {
            startActivity(new Intent(Settings.ACTION_NOTIFICATION_LISTENER_SETTINGS));
        } catch (ActivityNotFoundException | SecurityException e) {
            quantum("Abra Configurações, Apps, Acesso especial, Acesso a notificações, e escolha QUANTUM.");
        }
    }

    private void proporPergunta(String t, TextoDaTela junto) {
        if (ponte.endereco() == null) {
            quantum("Isso é uma pergunta para a IA, que ainda não está ligada neste app.");
            dicas("Ligar a IA", (Runnable) this::pedirEndereco);
            return;
        }
        String motivo = Privacidade.motivoBloqueio(t);
        if (motivo != null) {
            quantum("Não enviei: o texto tem " + motivo + ". Tire esse dado e pergunte de novo.");
            return;
        }
        // Com o texto da tela, a pergunta vai sozinha: assim a tela de um app não se mistura com a conversa anterior.
        if (junto == null && direto && !sensivel) {
            // Na conversa por voz ele escolheu mandar a pergunta direto. Texto da tela ou de notificações continua no cartão.
            perguntar(t, null);
            return;
        }
        int antes = junto != null ? 0 : (conversa.para(t).size() - 1) / 2;
        String descricao = "Enviar para a IA (sua ponte → Groq):\n\n" + t
                + (junto != null ? "\n\nVai junto este texto" + (junto.origem.isEmpty() ? "" : " " + junto.origem) + (junto.cortado ? ", só o começo, porque não coube tudo" : "") + ":\n" + junto.texto
                        + "\n\nA resposta fica nesta conversa e pode ir junto nas próximas perguntas. Para evitar, use Apagar esta conversa, em Mais, Ajustes." : "")
                + (direto && sensivel ? "\n\nEste cartão aparece porque a conversa tem texto da tela ou das notificações. Para voltar a mandar direto, use Apagar esta conversa, em Mais, Ajustes." : "")
                + (antes > 0 ? "\n\nVão junto as últimas " + antes + " perguntas e respostas desta conversa." : "");
        proporSemFalar(descricao, () -> perguntar(t, junto));
        verbo("Perguntar à IA");
        // O texto da tela e das notificações não é lido em voz alta: pode haver gente por perto.
        dizer(junto == null ? descricao : "Confira no cartão o que vai ser enviado.");
    }

    private void perguntar(String t, TextoDaTela junto) {
        ocupado = true;
        int minha = geracao;
        TextView espera = quantum("Pensando…");
        List<Conversa.Mensagem> envio = junto == null ? conversa.para(t) : new Conversa().para(t);
        fundo.execute(() -> {
            String r;
            boolean ok = false;
            try {
                r = ponte.perguntar(envio, junto == null ? null : junto.texto);
                ok = true;
            } catch (Ponte.Falha e) {
                r = e.getMessage();
            }
            String texto = r;
            boolean certo = ok;
            principal.post(() -> {
                if (isDestroyed()) return;
                ocupado = false;
                linhas.removeView(espera);
                if (minha != geracao) return;
                if (certo) {
                    conversa.guardar(t, texto);
                    if (anexo == junto) anexo = null;
                }
                // Resposta sobre a tela é pessoal: só é lida em voz alta se ele quiser.
                if (junto != null) sensivel = true;
                CharSequence mostrado = certo ? TextoRico.montar(texto) : texto;
                if (!sensivel) quantum(mostrado);
                else pessoal(mostrado);
            });
        });
    }

    /** A voz não autoriza: ele precisa saber que falta o toque. */
    private static final String TOQUE = "Para confirmar, toque no botão.";

    private void propor(String descricao, Runnable r) {
        proporSemFalar(descricao, r);
        dizer(descricao + "\n" + TOQUE);
    }

    private void proporSemFalar(String descricao, Runnable r) {
        paraLer = null;
        dicas();
        verbo("Pode fazer");
        cartaoTexto.setText(descricao);
        confirmar = r;
        // O "sim" falado só vale para o cartão que o aceitou, nunca para outro que tomou o lugar.
        simFalado = false;
        if (soResposta) ouvido.desligar(null);
        ouvido.conferir();
        liberaEm = atalhoEm + TOQUE_DUPLO_MS;
        // Texto longo rola dentro do cartão, sem empurrar os botões para fora da tela.
        cartao.getLayoutParams().height = descricao.length() > 300
                ? getResources().getDisplayMetrics().heightPixels / 3 : LinearLayout.LayoutParams.WRAP_CONTENT;
        cartao.setVisibility(View.VISIBLE);
        cartao.requestLayout();
        dizer("Confira no cartão. " + TOQUE);
    }

    private void fecharCartao() {
        confirmar = null;
        simFalado = false;
        if (soResposta) ouvido.desligar(null);
        trocar = null;
        aoCancelar = null;
        cartao.setVisibility(View.GONE);
    }

    private TextView quantum(CharSequence t) {
        dizer(t.toString());
        return linha("QUANTUM", t);
    }

    private TextView linha(String quem, CharSequence t) {
        paraLer = null;
        dicas();
        TextView v = new TextView(this);
        boolean minha = quem.equals("Você");
        int dp = Folha.dp(this, 1);
        v.setText(t);
        // Para quem usa leitor de tela, a cor do balão não diz quem falou.
        v.setContentDescription(quem + ": " + t);
        v.setTextSize(17);
        v.setTextColor(getColor(R.color.texto));
        v.setBackgroundResource(minha ? R.drawable.fala_minha : R.drawable.fala);
        v.setTextIsSelectable(true);
        v.setPadding(14 * dp, 10 * dp, 14 * dp, 10 * dp);
        LinearLayout.LayoutParams lugar = new LinearLayout.LayoutParams(LinearLayout.LayoutParams.WRAP_CONTENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        lugar.gravity = minha ? Gravity.END : Gravity.START;
        lugar.setMargins(minha ? 40 * dp : 0, 0, minha ? 0 : 40 * dp, 10 * dp);
        linhas.addView(v, lugar);
        mostrarInicio(false);
        return v;
    }

    /** Lê em voz alta só quando o pedido foi falado. */
    private void dizer(String t) {
        falaAteOFim = false;
        if (porVoz && !fora && Fala.modo(this) != Fala.NADA) voz.dizer(t);
    }

    /** Agenda, memória, notificações e parecidos: pode haver gente por perto. Só fala sozinho se ele escolheu "Tudo". */
    private void pessoal(CharSequence t) {
        linha("QUANTUM", t);
        paraLer = t.toString();
        dicas();
        dizer(Fala.modo(this) == Fala.TUDO ? paraLer : ouvido.ligado() ? "Está na tela. Se quiser ouvir, diga: leia." : "Está na tela. Para ouvir, toque em Ouvir, ou me chame e diga: leia.");
    }

    private static boolean pedeLeitura(String t) {
        return Interprete.semCortesia(t).matches("(?:leia|ler|le|fala|fale)(?: (?:isso|tudo|para mim|pra mim|em voz alta|a resposta))*");
    }

    @Override
    public void startActivityForResult(Intent i, int pedido, Bundle opcoes) {
        super.startActivityForResult(i, pedido, opcoes);
        if (pedido >= 0) esperandoRetorno = true;
    }

    /** Liga ou desliga a conversa por voz. Sem a permissão, o cartão explica antes de o Android perguntar. */
    private void alternarConversa() {
        if (voz.falando() && !ouvido.ligado()) {
            simFalado = false;
            voz.calar();
            return;
        }
        voz.calar();
        if (ouvido.ligado()) {
            ouvido.desligar("Parei de ouvir.");
            return;
        }
        if (!Ouvido.existe(this)) {
            falar();
            return;
        }
        if (checkSelfPermission(android.Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) {
            conversar();
            return;
        }
        proporSemFalar("Ligar a conversa por voz. O Android vai pedir o microfone.\n\nEu ouço só com esta tela aberta e \"Ouvindo\" aparecendo, e respondo em voz alta. O que é pessoal, como agenda e notificações, fica só na tela até você pedir; mude em Mais, Voz das respostas. "
                + "Toque em Parar ou diga \"parar\" para desligar. Depois de 2 minutos em silêncio ou em pausa, desligo sozinho.\n\n"
                + "Suas perguntas vão direto para a IA, com as últimas trocas da conversa e sem este cartão. Isso vale para qualquer pessoa que falar por perto. Lanterna, volume, música, alarme, timer, lembrete e abrir app também aceitam o seu \"sim\" falado. Recados, ligações e outras ações continuam pedindo seu toque.\n\n"
                + "Quem transforma a voz em texto é o celular ou o serviço de voz dele (em geral, do Google), e nesse caso o som pode sair do celular. Eu não gravo o som. Guardo só neste celular o texto de perguntas e pedidos simples, para treinar a TEIA; veja ou apague em Mais, Ajustes.",
                () -> pedirPermissao(android.Manifest.permission.RECORD_AUDIO, this::conversar, "Sem o microfone, a conversa por voz não funciona. Para liberar depois: Configurações, Apps, QUANTUM, Permissões."));
        verbo("Ligar a conversa");
    }

    private void chamadoPorVoz() {
        String t = VigiaVoz.pegarPedido();
        boolean chamado = VigiaVoz.pegarChamado();
        if (t == null && !chamado) return;
        // Um cartão aberto espera resposta dele: a palavra não o fecha nem responde.
        if (ocupado || confirmar != null || permitido != null || janelaAberta()) {
            android.widget.Toast.makeText(this, "Termine o que está aberto e me chame de novo.", android.widget.Toast.LENGTH_LONG).show();
            return;
        }
        // Só fala depois de ouvir um pedido: um chamado por engano não faz barulho.
        porVoz = t != null;
        if (t != null) atender(t, true, false);
        else if (VigiaVoz.temMicrofone(this) && !ouvido.ligado()) {
            // Ele pode ter chamado para dizer "leia".
            String ler = paraLer;
            linha("QUANTUM", "Oi! O que você precisa?");
            paraLer = ler;
            dicas();
            conversar(true);
        }
    }

    // ---------------------------------------------------------------- chamar por voz

    private void chamarPorVoz() {
        boolean ligada = VigiaVoz.ligada(this);
        boolean economica = VigiaVoz.economica(this);
        Folha f = folha("Chamar por voz");
        if (!Palavra.existe(this)) {
            f.texto("Este celular não tem suporte para ouvir a palavra sozinho. O botão Falar continua funcionando.").abrir();
            return;
        }
        f.texto((!ligada ? "" : VigiaVoz.problema.isEmpty() ? "Está ligado. " : "Está ligado, mas " + VigiaVoz.problema + " ") + "Diga \"" + Palavra.CHAMADO + "\" com o app fechado e eu abro ouvindo o seu pedido.\n\n"
                + "Para isso, o microfone fica ligado, com o ponto verde e um aviso fixo com o botão Parar de ouvir. A palavra é reconhecida só neste celular, e o som não é gravado nem enviado. "
                + "O pedido que vem depois é ouvido como na conversa por voz: em geral, pelo serviço de voz do Google. Ouço um pedido por chamado. Pergunta vai direto para a IA, de quem quer que fale, e o texto de pedidos simples fica guardado neste celular para treinar a TEIA, menos com ele bloqueado.\n\n"
                + "A palavra não autoriza nada. Com o celular bloqueado, respondo só hora, bateria, contas e perguntas, em voz alta.");
        f.grupo("Quando ouvir");
        f.opcao((ligada && !economica ? "✓ " : "") + "Sempre, até com a tela apagada. Gasta mais bateria", () -> ligarVoz(false));
        f.opcao((ligada && economica ? "✓ " : "") + "Só com a tela ligada ou carregando. Gasta menos", () -> ligarVoz(true));
        if (ligada) {
            boolean atenta = VigiaVoz.atenta(this);
            f.grupo("Quando eu não atender");
            f.opcao((atenta ? "✓ " : "") + "Ficar mais atento. Abro mais vezes por engano", () -> {
                VigiaVoz.ficarAtenta(this, !atenta);
                quantum(atenta ? "Voltei ao normal: abro menos por engano." : "Fiquei mais atento. Se eu abrir à toa, desfaça em Mais, Chamar por voz.");
            });
        }
        if (ligada) f.principal("Desligar", () -> {
            VigiaVoz.desligar(this);
            quantum("Desliguei. Não estou mais esperando a palavra.");
        });
        f.abrir();
    }

    private void vozDasRespostas() {
        int modo = Fala.modo(this);
        Folha f = folha("Voz das respostas").texto((voz.semVoz() ? SEM_VOZ + "\n\n" : "") + "Quando você fala comigo, eu respondo em voz alta. A voz é feita neste celular. O volume é o de mídia.");
        f.opcao((modo == Fala.TUDO ? "✓ " : "") + "Tudo, até agenda, memória e notificações", () -> escolherVoz(Fala.TUDO, "Leio tudo em voz alta. Quem estiver por perto também ouve."));
        f.opcao((modo == Fala.MENOS_O_PESSOAL ? "✓ " : "") + "Tudo, menos o pessoal. Diga \"leia\" se quiser ouvir", () -> escolherVoz(Fala.MENOS_O_PESSOAL, "O que é pessoal fica na tela até você dizer: leia."));
        f.opcao((modo == Fala.NADA ? "✓ " : "") + "Nada. Só na tela", () -> escolherVoz(Fala.NADA, "Respondo só na tela."));
        f.abrir();
    }

    private void escolherVoz(int modo, String dito) { quantum(Fala.escolher(this, modo) ? dito : "Não consegui guardar a escolha. Tente de novo."); }

    private void ligarVoz(boolean economica) {
        if (!VigiaVoz.assistente(this)) {
            propor("Falta um passo: escolher o QUANTUM como assistente do celular. É o que o Android exige para eu ouvir com o app fechado. Depois, volte em Mais, Chamar por voz.", this::abrirAssistentePadrao);
            verbo("Abrir");
            return;
        }
        if (!VigiaVoz.temMicrofone(this)) {
            pedirPermissao(android.Manifest.permission.RECORD_AUDIO, () -> ligarVoz(economica), "Sem o microfone não consigo ouvir você chamar. Para liberar depois: Configurações, Apps, QUANTUM, Permissões.");
            return;
        }
        // Sem poder mostrar o aviso fixo, não liga: a escuta nunca fica escondida.
        comAvisos(VigiaVoz.podeMostrar(this), () -> {
            if (VigiaVoz.ligar(this, economica)) quantum("Ligado. Quando quiser, diga \"" + Palavra.CHAMADO + "\".");
            else quantum("O Android não deixou ligar agora. Tente de novo em Mais, Chamar por voz.");
        });
    }

    private void conversar() { conversar(false); }

    private void conversar(boolean umPedido) {
        falar.setText("Parar");
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        ouvido.ligar(umPedido);
    }

    private void falar() {
        voz.calar();
        try {
            // Quem ouve é o serviço de voz do celular. Por isso o QUANTUM não precisa da permissão de microfone.
            startActivityForResult(new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
                    .putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                    .putExtra(RecognizerIntent.EXTRA_LANGUAGE, "pt-BR"), FALAR);
        } catch (ActivityNotFoundException e) {
            quantum("Este celular não tem um serviço de voz disponível. Dá para usar o microfone do teclado.");
        }
    }

    @Override
    protected void onActivityResult(int pedido, int resultado, Intent dados) {
        super.onActivityResult(pedido, resultado, dados);
        esperandoRetorno = false;
        if (pedido == Aparelho.UNIVERSIDADE_ABERTA) {
            aparelho.soltarChrome();
            if (!ofereceuRemover && confirmar == null && anexo == null && aparelho.iconeAntigo() != null) {
                ofereceuRemover = true;
                removerIconeAntigo();
            }
            return;
        }
        if (resultado != RESULT_OK || dados == null) return;
        if (pedido == FALAR) {
            ArrayList<String> r = dados.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS);
            if (r == null || r.isEmpty()) return;
            porVoz = true;
            entrada.setText(r.get(0));
            enviar();
        } else if (pedido == SALVAR_PEDIDOS && dados.getData() != null) salvarPedidos(dados.getData());
        else if (pedido == Aparelho.PEDIR_CONTATO && dados.getData() != null) {
            String fone = telefoneDe(dados.getData());
            if (fone == null) quantum("Esse contato não tem telefone.");
            else {
                Pedido p = Pedido.de(Pedido.Tipo.LIGAR, fone);
                Aparelho.Acao a = Aparelho.discar(fone);
                // O toque no contato já foi a escolha; o discador ainda espera o toque em ligar.
                quantum(aparelho.executar(p, a));
            }
        }
    }

    private String telefoneDe(Uri u) {
        try (Cursor c = getContentResolver().query(u, new String[] {ContactsContract.CommonDataKinds.Phone.NUMBER}, null, null, null)) {
            return c != null && c.moveToFirst() ? c.getString(0) : null;
        } catch (RuntimeException e) {
            return null;
        }
    }

    // ---------------------------------------------------------------- ajustes

    /** Só abre a tela do Android; quem desinstala é o Flavio. */
    private void removerIconeAntigo() {
        propor("O ícone antigo da Universidade já pode sair, porque ela abre por aqui.\n\nSeu progresso apareceu e você já tocou em Salvar cópia? Se sim, toque em Continuar e depois em Desinstalar. "
                + "Se o celular oferecer apagar os dados do site, não aceite. Se não, toque em Agora não.", () -> {
            String antigo = aparelho.iconeAntigo();
            if (antigo == null) quantum("O ícone antigo já saiu.");
            else abrirOuAvisar(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.fromParts("package", antigo, null)));
        });
        verbo("Continuar");
    }

    private void ajustes() {
        Map<String, Runnable> itens = new LinkedHashMap<>();
        itens.put("Escolher o QUANTUM como assistente do celular", this::abrirAssistentePadrao);
        itens.put("Procurar atualização", () -> procurarAtualizacao(true));
        if (Mao.ligado()) itens.put("Desligar o tocar e digitar nos apps", () -> {
            Mao.desligar();
            quantum("Desliguei. Para voltar, ligue o QUANTUM na Acessibilidade do Android.");
        });
        if (aparelho.iconeAntigo() != null) itens.put("Remover o ícone antigo da Universidade", this::removerIconeAntigo);
        if (ponte.endereco() == null) itens.put("Ligar a IA", this::pedirEndereco);
        else {
            itens.put("Testar a IA", this::testar);
            itens.put("Copiar a impressão deste aparelho", this::copiarImpressao);
            itens.put("Autorizar pedidos do PC pelo celular", this::autorizarPc);
            itens.put("Desligar a IA neste aparelho", this::desligar);
        }
        int pedidos = Pedidos.quantos(this);
        if (pedidos > 0) itens.put("Pedidos para a TEIA (" + pedidos + (Pedidos.cheio(this) ? ", cheio: salve e apague" : "") + ")", this::pedidosDaTeia);
        itens.put("Apagar esta conversa", this::apagarConversa);
        Folha f = folha("Ajustes").texto("Versão " + Atualizador.instalado(this).versionName);
        itens.forEach(f::opcao);
        f.abrir();
    }

    private void pedidosDaTeia() {
        String t = Pedidos.tudo(this);
        // Mostra o fim, que é o mais recente; a cópia leva tudo.
        new AlertDialog.Builder(this).setTitle("Pedidos para a TEIA").setMessage((t.length() > 4000 ? "Os mais recentes:\n…" : "") + t.substring(Math.max(0, t.length() - 4000)))
                .setPositiveButton("Salvar cópia", (d, b) -> {
                    try {
                        startActivityForResult(new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("text/plain")
                                .putExtra(Intent.EXTRA_TITLE, "pedidos-teia-" + java.time.LocalDate.now() + ".txt"), SALVAR_PEDIDOS);
                    } catch (ActivityNotFoundException e) {
                        esperandoRetorno = false;
                        quantum("Este celular não abriu a tela de salvar arquivos.");
                    }
                })
                .setNeutralButton("Apagar", (d, b) -> propor("Apagar todos os pedidos guardados para a TEIA. Não dá para desfazer.",
                        () -> {
                            quantum(Pedidos.apagar(this) ? "Apaguei os pedidos." : "Não consegui apagar agora.");
                        }))
                .setNegativeButton("Fechar", null).show();
    }

    private void salvarPedidos(Uri onde) {
        try (java.io.OutputStream s = getContentResolver().openOutputStream(onde, "wt")) {
            if (s == null) throw new java.io.IOException("sem arquivo");
            s.write(Pedidos.tudo(this).getBytes(java.nio.charset.StandardCharsets.UTF_8));
            quantum("Salvei a cópia onde você escolheu. Os pedidos continuam aqui até você apagar.");
        } catch (java.io.IOException | RuntimeException e) {
            quantum("Não consegui salvar a cópia. Tente outra pasta.");
        }
    }

    private void apagarConversa() {
        geracao++;
        sensivel = false;
        conversa.limpar();
        anexo = null;
        paraIa = null;
        linhas.removeAllViews();
        fecharCartao();
        quantum("Conversa apagada." + (Pedidos.quantos(this) > 0 ? " Os pedidos para a TEIA continuam guardados; para apagar, use Mais, Ajustes." : ""));
    }

    // ---------------------------------------------------------------- atualização

    static boolean horaDeProcurar(long agora, long ultima) { return ultima == 0 || agora - ultima >= INTERVALO_MS; }

    /** Ao abrir, procura em silêncio, no máximo a cada {@link #INTERVALO_MS}. Pelos Ajustes, conta o que achou. */
    private void procurarAtualizacao(boolean pedida) {
        if (atualizacao != null) {
            if (pedida) oferecerTroca();
            return;
        }
        long agora = SystemClock.elapsedRealtime();
        if (procurando || (!pedida && !horaDeProcurar(agora, ultimaBusca))) return;
        procurando = true;
        ultimaBusca = agora;
        Atualizador.FILA.execute(() -> {
            String aviso;
            boolean liberar = false;
            File arquivo = null;
            long numero = 0;
            try {
                Atualizador.Versao v = atualizador.procurar();
                if (v == null) aviso = "Você já tem a versão mais nova.";
                else if (!pedida && atualizador.falhas(v.numero) >= Atualizador.MAX_FALHAS) aviso = "";
                else if (!atualizador.podeInstalar()) {
                    aviso = "Saiu a versão " + v.nome + ". Para eu me atualizar sozinho, libere \"Permitir desta fonte\" para o QUANTUM na tela que vou abrir. É uma vez só.";
                    liberar = true;
                } else {
                    arquivo = atualizador.preparar(v);
                    numero = v.numero;
                    int falhas = atualizador.falhas(v.numero);
                    aviso = "Baixei e conferi a versão " + v.nome + "."
                            + (falhas > 0 ? " O Android já recusou esta versão " + falhas + " vez(es); se continuar, será preciso instalar pelo PC." : "");
                }
            } catch (java.io.IOException | RuntimeException e) {
                aviso = "Não consegui atualizar agora. Confira a internet e tente de novo mais tarde.";
            }
            String texto = aviso;
            boolean precisaLiberar = liberar;
            File pronto = arquivo;
            long versao = numero;
            principal.post(() -> {
                procurando = false;
                if (isDestroyed()) return;
                if (pronto != null) {
                    guardarAtualizacao(pronto, versao);
                    if (pedida) quantum(texto);
                    // Não interrompe o que ele estiver fazendo: nesse caso, só avisa.
                    if (!janelaAberta() && confirmar == null && anexo == null && !ocupado && !ouvido.ligado() && entrada.getText().length() == 0) oferecerTroca();
                    else linha("QUANTUM", "Tem versão nova pronta. Ela entra quando você sair do app, e a conversa desta tela é apagada nessa hora.");
                    return;
                }
                // Não atropela um cartão aberto nem o texto que ele trouxe da tela.
                if (precisaLiberar && !janelaAberta() && confirmar == null && anexo == null) {
                    propor(texto, () -> {
                        ultimaBusca = 0; // ao voltar com a permissão, procura de novo
                        abrirOuAvisar(new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.fromParts("package", getPackageName(), null)));
                    });
                } else if (pedida) quantum(texto);
            });
        });
    }

    /** Com o toque dele, troca na hora, sem precisar sair do app. */
    void oferecerTroca() {
        propor("Tem versão nova pronta. Atualizar agora? O app fecha por alguns segundos e a conversa desta tela é apagada; depois é só abrir de novo.\n\nSe preferir depois, ela entra quando você sair do app.", () -> {
            File f = atualizacao;
            if (f == null) return;
            long versao = versaoPronta;
            atualizacao = null;
            trocando = true;
            quantum("Atualizando. Se o app fechar, abra de novo.");
            Atualizador.FILA.execute(() -> {
                try {
                    atualizador.instalar(f, versao, () -> true);
                } catch (java.io.IOException | RuntimeException e) {
                    Atualizador.anotarFalha(getApplicationContext(), versao);
                    principal.post(() -> respostaDaTroca(false));
                }
            });
        });
        verbo("Atualizar");
        trocar = confirmar;
    }

    /** Resposta do Android com o app aberto. Fora de uma troca pedida, fica para a próxima vez que ele abrir o app. */
    private void respostaDaTroca(boolean pedeToque) {
        if (!trocando || isDestroyed()) return;
        trocando = false;
        Intent toque = Atualizador.verConfirmacao();
        if (pedeToque && toque != null) {
            Atualizador.pedirToque(null);
            abrirOuAvisar(toque); // ele acabou de tocar em Fazer: não pede de novo no nosso cartão
        } else quantum("O Android não aceitou a versão nova agora. Tente de novo em Mais, Ajustes, Procurar atualização.");
    }

    /** Ele foi avisado de que a conversa se apaga; por isso ela não segura mais a troca. */
    void guardarAtualizacao(File pronto, long versao) {
        atualizacao = pronto;
        versaoPronta = versao;
    }

    private void abrirOuAvisar(Intent i) {
        try {
            startActivity(i);
        } catch (ActivityNotFoundException | SecurityException e) {
            quantum("O Android não abriu essa tela.");
        }
    }

    /**
     * Instala só quando ele sai do app, porque a troca fecha o QUANTUM e apaga a conversa. Espera se há algo a perder:
     * texto digitado, cartão aberto ou tela só apagada. A conversa não segura: o aviso já disse que ela se apaga.
     */
    private void instalarSePronto() {
        File f = atualizacao;
        PowerManager energia = (PowerManager) getSystemService(POWER_SERVICE);
        if (f == null || ocupado || Mao.ocupada() || esperandoRetorno || permitido != null || (confirmar != null && confirmar != trocar) || anexo != null || isChangingConfigurations()
                || janelaAberta() || !energia.isInteractive() || entrada.getText().length() > 0) return;
        long versao = versaoPronta;
        atualizacao = null;
        Atualizador.FILA.execute(() -> {
            boolean entregue = true;
            try {
                entregue = atualizador.instalar(f, versao, () -> !emUso && !TelaVoz.emUso && !Mao.ocupada());
            } catch (java.io.IOException | RuntimeException e) {
                Atualizador.anotarFalha(getApplicationContext(), versao);
            }
            if (!entregue) principal.post(() -> { if (atualizacao == null) atualizacao = f; });
        });
    }

    private void abrirAssistentePadrao() {
        for (String acao : new String[] {Settings.ACTION_VOICE_INPUT_SETTINGS, Settings.ACTION_MANAGE_DEFAULT_APPS_SETTINGS}) {
            try {
                startActivity(new Intent(acao));
                return;
            } catch (ActivityNotFoundException | SecurityException e) {
                // tenta a próxima tela
            }
        }
        quantum("Abra Configurações, Apps, Apps padrão, Assistente digital, e escolha QUANTUM.");
    }

    private void pedirEndereco() {
        EditText campo = new EditText(this);
        campo.setHint("https://….workers.dev");
        campo.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_URI);
        new AlertDialog.Builder(this).setTitle("Endereço da sua ponte")
                .setMessage("É o mesmo endereço que você colou no Q do App da Universidade.")
                .setView(campo).setNegativeButton("Cancelar", null)
                .setPositiveButton("Salvar", (d, b) -> {
                    if (ponte.configurar(campo.getText().toString())) copiarImpressao();
                    else quantum("Esse endereço não serve. Ele começa com https:// e termina em workers.dev.");
                }).show();
    }

    private void copiarImpressao() {
        fundo.execute(() -> {
            String t;
            try {
                t = ponte.impressao();
            } catch (java.security.GeneralSecurityException | java.io.IOException | RuntimeException e) {
                t = null;
            }
            String impressao = t;
            principal.post(() -> {
                if (isDestroyed()) return;
                if (impressao == null) {
                    quantum("O cofre do Android não criou a chave deste aparelho.");
                    return;
                }
                ((ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE)).setPrimaryClip(ClipData.newPlainText("Impressão", impressao));
                quantum("Impressão copiada (não é segredo):\n" + impressao
                        + "\n\nNo painel da Cloudflare, na variável TOKENS_SHA256, ponha uma vírgula depois do que já está lá e cole. Não apague as outras. Depois volte em Mais, Ajustes, Testar a IA.");
            });
        });
    }

    private void testar() {
        fundo.execute(() -> {
            String t;
            try {
                t = ponte.testar();
            } catch (Ponte.Falha e) {
                t = e.getMessage();
            }
            String texto = t;
            principal.post(() -> { if (!isDestroyed()) quantum(texto); });
        });
    }

    private void desligar() {
        if (ocupado) {
            quantum("Espere a resposta chegar e tente de novo.");
            return;
        }
        try {
            VigiaGuardiao.desligar(this);        // sem a ponte, o pedido do PC não tem como chegar
            ponte.desligar();
            conversa.limpar();
            anexo = null;
            fecharCartao();
            quantum("IA desligada neste aparelho. Os comandos do celular continuam. Para revogar na ponte, tire a impressão de TOKENS_SHA256.");
        } catch (java.security.GeneralSecurityException | java.io.IOException | RuntimeException e) {
            quantum("Apaguei o endereço, mas o Android não apagou a chave. Tire a impressão de TOKENS_SHA256 para revogar.");
        }
    }

    @Override
    protected void onStart() {
        super.onStart();
        visivel = true;
        fora = false;
        esperandoRetorno = false;
        emUso = true;
        Atualizador.aoResponder = this::respostaDaTroca;
        VigiaGuardiao.conferir(this);
        if (VigiaVoz.ligada(this)) VigiaVoz.conferir(this);
        if (inicio.getVisibility() == View.VISIBLE) montarInicio();
        Intent toque = Atualizador.verConfirmacao();
        if (toque == null) procurarAtualizacao(false);
        else if (confirmar == null && anexo == null) {
            propor("Tenho uma versão nova pronta, mas o Android pede um toque seu para instalar.", () -> {
                Atualizador.pedirToque(null);
                abrirOuAvisar(toque);
            });
            aoCancelar = () -> Atualizador.pedirToque(null);
        }
        String feito = Mao.pegarRecado();
        if (feito != null) linha("QUANTUM", feito);
        Lembretes.religar(this);
        mostrarPerdidos();
        ouvirSim();
    }

    @Override
    public void onUserInteraction() {
        super.onUserInteraction();
        ouvido.tocou();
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
        fora = true;
        ouvido.desligar(null);
        emUso = false;
        Atualizador.aoResponder = null;
        if (!falaAteOFim) voz.calar();
        falaAteOFim = false;
        porVoz = false;
        simFalado = false;
        instalarSePronto();
    }

    @Override
    protected void onDestroy() {
        fecharJanelas();
        ouvido.desligar(null);
        aparelho.soltarChrome();
        fundo.shutdownNow();
        voz.desligar();
        super.onDestroy();
    }
}
