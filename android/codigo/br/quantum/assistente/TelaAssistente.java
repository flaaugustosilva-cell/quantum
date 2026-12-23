package br.quantum.assistente;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.ActivityNotFoundException;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.content.Intent;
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
import android.speech.tts.TextToSpeech;
import android.text.InputType;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowManager;
import android.view.inputmethod.EditorInfo;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import java.io.File;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** Tela única: conversa, cartão de confirmação e ajustes. Nada é guardado; fechar o app apaga a conversa. */
public final class TelaAssistente extends Activity {
    static final String ACAO_CHAMADO = "br.quantum.assistente.CHAMADO";
    private static final int FALAR = 1;

    private final Handler principal = new Handler(Looper.getMainLooper());
    private final ExecutorService fundo = Executors.newSingleThreadExecutor();
    private final Conversa conversa = new Conversa();
    private Ponte ponte;
    private Atualizador atualizador;
    private File atualizacao;
    private long versaoPronta;
    private boolean atualizacaoPedida;
    private boolean procurando;
    private static final long INTERVALO_MS = 6 * 3600_000L;
    private static long ultimaBusca;
    private static volatile boolean emUso;
    private Runnable aoCancelar;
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
    // Muda quando a conversa é apagada: resposta atrasada de uma conversa antiga é descartada.
    private int geracao;
    // Depois de uma resposta sobre a tela ou as notificações, as seguintes podem repetir o conteúdo: não são faladas.
    private boolean sensivel;
    private boolean porVoz;
    // Texto da tela ou de outro app: só acompanha uma pergunta, nunca é lido como comando.
    private TextoDaTela anexo;
    private TextToSpeech voz;
    private boolean vozPronta;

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
        findViewById(R.id.enviar).setOnClickListener(v -> digitado());
        entrada.setOnEditorActionListener((v, acao, tecla) -> {
            if (acao != EditorInfo.IME_ACTION_SEND) return false;
            digitado();
            return true;
        });
        findViewById(R.id.falar).setOnClickListener(v -> falar());
        // O botão diz o que faz e só abre uma tela: o próprio toque já é o "Fazer".
        findViewById(R.id.estudar).setOnClickListener(v -> quantum(aparelho.estudar()));
        findViewById(R.id.ajustes).setOnClickListener(v -> ajustes());
        findViewById(R.id.cancelar).setOnClickListener(v -> {
            Runnable r = aoCancelar;
            fecharCartao();
            if (r != null) r.run();
            anexo = null;
            quantum("Cancelado. Nada foi feito.");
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
        voz = new TextToSpeech(this, s -> {
            vozPronta = s == TextToSpeech.SUCCESS && voz.setLanguage(new Locale("pt", "BR")) >= TextToSpeech.LANG_AVAILABLE;
        });
        String nova = atualizador.acabouDeAtualizar();
        quantum((nova == null ? "Oi. " : "Oi. Agora estou na versão " + nova + ". ") + "Peça algo do celular ou faça uma pergunta. Digite \"ajuda\" para ver exemplos.");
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
        try {
            lerPedidoDeFora(i);
        } catch (RuntimeException e) {
            quantum("O outro app mandou algo que não consegui ler.");
        }
    }

    private void lerPedidoDeFora(Intent i) {
        String acao = i.getAction();
        // Só o serviço do próprio app deixa texto da tela; outro app que use esta ação não consegue pôr nada aqui.
        TextoDaTela daTela = TextoDaTela.pegar();
        if (ACAO_CHAMADO.equals(acao)) {
            if (daTela == null && anexo != null) return;
            fecharCartao();
            anexo = daTela;
            quantum(daTela == null ? "Oi. Não consegui ler a tela que estava aberta: ela pode estar protegida ou sem texto."
                    : "Li o texto da tela que estava aberta" + (daTela.cortado ? ", só o começo" : "")
                    + ". Ele ainda não saiu do celular. O que você quer saber? Por exemplo: resuma isto.");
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

    private void digitado() {
        porVoz = false;
        voz.stop();
        enviar();
    }

    private void enviar() {
        String t = entrada.getText().toString().trim();
        if (t.isEmpty() || ocupado) return;
        entrada.setText("");
        fecharCartao();
        linha("Você", t);
        Pedido p = Interprete.entender(t);
        if (p.soLeitura()) quantum(aparelho.ler(p));
        else if (p.tipo == Pedido.Tipo.PERGUNTA) proporPergunta(p.texto, anexo);
        else if (p.tipo == Pedido.Tipo.RESPONDER || p.tipo.name().startsWith("AVISOS_")) avisos(p);
        else {
            Aparelho.Acao a = aparelho.preparar(p);
            if (a == null) quantum("Não achei um app com o nome \"" + p.texto + "\".");
            else propor(a.descricao, () -> quantum(aparelho.executar(p, a)));
        }
    }

    private void avisos(Pedido p) {
        if (!Notificacoes.liberado(this)) {
            propor("Abrir a configuração para você liberar as notificações ao QUANTUM.\n\nEu só vou olhar quando você pedir, sem guardar nada. "
                    + "Se o Android disser que a configuração é restrita: abra Configurações, Apps, QUANTUM, toque em ⋮, Permitir configurações restritas, e tente de novo.",
                    this::abrirAcessoAvisos);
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
            case AVISOS_RESUMIR:
                proporPergunta("Resuma estas notificações em português, por ordem de importância. Diga o que parece pedir resposta minha.",
                        TextoDaTela.limitar("das notificações", lista));
                break;
            case AVISOS_ABRIR: {
                if (p.texto.isEmpty() && p.a == 0) {
                    quantum("De qual app? Por exemplo: abrir a notificação do WhatsApp.");
                    return;
                }
                Aviso a = Aviso.maisRecente(escolhidos);
                proporSemFalar("Abrir esta notificação:\n\n" + Aviso.todas(List.of(a)),
                        () -> quantum(Notificacoes.abrir(this, a) ? "Abri para você." : "Essa notificação mudou, saiu ou não abre nada."));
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
                break;
            }
            default:
                // Só na tela: não é lido em voz alta, porque pode haver gente por perto.
                linha("QUANTUM", lista);
        }
    }

    private void responder(Pedido p, List<Aviso> achadas, String antes) {
        if (achadas.isEmpty()) {
            quantum(antes + "Não achei uma notificação aberta " + (p.a == 1 ? "do grupo" : "de") + " \"" + p.quem + "\". Só consigo responder enquanto a notificação da conversa estiver aberta.");
            return;
        }
        if (achadas.size() > 1) {
            linha("QUANTUM", antes + "Achei mais de uma conversa com esse nome. Diga o nome inteiro e o app, ou responda no próprio app:\n\n" + Aviso.todas(achadas));
            return;
        }
        Aviso a = achadas.get(0);
        String motivo = a.motivoNaoResponder();
        if (motivo != null) {
            quantum(antes + "Não respondo essa por aqui: " + motivo + ". Você pode pedir para eu abrir a notificação.");
            return;
        }
        proporSemFalar(antes + "Enviar esta resposta. Depois de enviada, não dá para desfazer.\n\nPara: " + a.conversa + (a.grupo ? " (grupo)" : "") + ", no " + a.app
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
            quantum("Isso é uma pergunta para a IA, que ainda não está ligada neste app. Toque em Ajustes para ligar.");
            return;
        }
        String motivo = Privacidade.motivoBloqueio(t);
        if (motivo != null) {
            quantum("Não enviei: o texto tem " + motivo + ". Tire esse dado e pergunte de novo.");
            return;
        }
        // Com o texto da tela, a pergunta vai sozinha: assim a tela de um app não se mistura com a conversa anterior.
        int antes = junto != null ? 0 : (conversa.para(t).size() - 1) / 2;
        String descricao = "Enviar para a IA (sua ponte → Groq):\n\n" + t
                + (junto != null ? "\n\nVai junto este texto" + (junto.origem.isEmpty() ? "" : " " + junto.origem) + (junto.cortado ? ", só o começo, porque não coube tudo" : "") + ":\n" + junto.texto : "")
                + (antes > 0 ? "\n\nVão junto as últimas " + antes + " perguntas e respostas desta conversa." : "");
        proporSemFalar(descricao, () -> perguntar(t, junto));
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
                // Resposta sobre a tela não é falada: pode haver gente por perto.
                if (junto != null) sensivel = true;
                if (!sensivel) quantum(texto);
                else linha("QUANTUM", texto);
            });
        });
    }

    private void propor(String descricao, Runnable r) {
        proporSemFalar(descricao, r);
        dizer(descricao);
    }

    private void proporSemFalar(String descricao, Runnable r) {
        cartaoTexto.setText(descricao);
        confirmar = r;
        liberaEm = 0;
        // Texto longo rola dentro do cartão, sem empurrar os botões para fora da tela.
        cartao.getLayoutParams().height = descricao.length() > 300
                ? getResources().getDisplayMetrics().heightPixels / 3 : LinearLayout.LayoutParams.WRAP_CONTENT;
        cartao.setVisibility(View.VISIBLE);
        cartao.requestLayout();
    }

    private void fecharCartao() {
        confirmar = null;
        aoCancelar = null;
        cartao.setVisibility(View.GONE);
    }

    private TextView quantum(String t) {
        dizer(t);
        return linha("QUANTUM", t);
    }

    private TextView linha(String quem, String t) {
        TextView v = new TextView(this);
        boolean minha = quem.equals("Você");
        int dp = (int) getResources().getDisplayMetrics().density;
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
        rolagem.post(() -> rolagem.fullScroll(View.FOCUS_DOWN));
        return v;
    }

    /** Lê em voz alta só quando o pedido foi falado. */
    private void dizer(String t) {
        if (porVoz && vozPronta && visivel) voz.speak(t, TextToSpeech.QUEUE_FLUSH, null, "resposta");
    }

    @Override
    public void startActivityForResult(Intent i, int pedido, Bundle opcoes) {
        super.startActivityForResult(i, pedido, opcoes);
        if (pedido >= 0) esperandoRetorno = true;
    }

    private void falar() {
        if (voz != null) voz.stop();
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
        if (resultado != RESULT_OK || dados == null) return;
        if (pedido == FALAR) {
            ArrayList<String> r = dados.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS);
            if (r == null || r.isEmpty()) return;
            porVoz = true;
            entrada.setText(r.get(0));
            enviar();
        } else if (pedido == Aparelho.PEDIR_CONTATO && dados.getData() != null) {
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

    private void ajustes() {
        Map<String, Runnable> itens = new LinkedHashMap<>();
        itens.put("Escolher o QUANTUM como assistente do celular", this::abrirAssistentePadrao);
        itens.put("Procurar atualização", () -> procurarAtualizacao(true));
        if (ponte.endereco() == null) itens.put("Ligar a IA", this::pedirEndereco);
        else {
            itens.put("Testar a IA", this::testar);
            itens.put("Copiar a impressão deste aparelho", this::copiarImpressao);
            itens.put("Desligar a IA neste aparelho", this::desligar);
        }
        itens.put("Apagar esta conversa", this::apagarConversa);
        List<Runnable> acoes = new ArrayList<>(itens.values());
        new AlertDialog.Builder(this).setTitle("Ajustes · versão " + Atualizador.instalado(this).versionName)
                .setItems(itens.keySet().toArray(new String[0]), (d, i) -> acoes.get(i).run()).setNegativeButton("Fechar", null).show();
    }

    private void apagarConversa() {
        geracao++;
        sensivel = false;
        conversa.limpar();
        anexo = null;
        linhas.removeAllViews();
        fecharCartao();
        quantum("Conversa apagada.");
    }

    // ---------------------------------------------------------------- atualização

    /** Ao abrir, procura em silêncio, no máximo a cada {@link #INTERVALO_MS}. Pelos Ajustes, conta o que achou. */
    private void procurarAtualizacao(boolean pedida) {
        if (atualizacao != null) {
            atualizacaoPedida |= pedida;
            if (pedida) quantum("A versão nova já está pronta. Ela entra quando você sair do app.");
            return;
        }
        long agora = SystemClock.elapsedRealtime();
        if (procurando || (!pedida && ultimaBusca != 0 && agora - ultimaBusca < INTERVALO_MS)) return;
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
                    aviso = "Baixei e conferi a versão " + v.nome + ". Ela entra quando você sair do app."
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
                    atualizacao = pronto;
                    versaoPronta = versao;
                    atualizacaoPedida = pedida;
                }
                // Não atropela um cartão aberto nem o texto que ele trouxe da tela.
                if (precisaLiberar && confirmar == null && anexo == null) {
                    propor(texto, () -> {
                        ultimaBusca = 0; // ao voltar com a permissão, procura de novo
                        abrirOuAvisar(new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.fromParts("package", getPackageName(), null)));
                    });
                } else if (pedida) quantum(texto);
            });
        });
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
     * conversa, texto digitado, cartão aberto ou tela só apagada. Se ele pediu nos Ajustes, a conversa não segura.
     */
    private void instalarSePronto() {
        File f = atualizacao;
        PowerManager energia = (PowerManager) getSystemService(POWER_SERVICE);
        if (f == null || ocupado || esperandoRetorno || confirmar != null || anexo != null || isChangingConfigurations()
                || !energia.isInteractive() || entrada.getText().length() > 0 || (!atualizacaoPedida && conversa.anteriores() > 0)) return;
        long versao = versaoPronta;
        atualizacao = null;
        Atualizador.FILA.execute(() -> {
            boolean entregue = true;
            try {
                entregue = atualizador.instalar(f, versao, () -> !emUso);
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
                        + "\n\nNo painel da Cloudflare, na variável TOKENS_SHA256, ponha uma vírgula depois do que já está lá e cole. Não apague as outras. Depois volte em Ajustes, Testar a IA.");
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
        esperandoRetorno = false;
        emUso = true;
        Intent toque = Atualizador.verConfirmacao();
        if (toque == null) procurarAtualizacao(false);
        else if (confirmar == null && anexo == null) {
            propor("Tenho uma versão nova pronta, mas o Android pede um toque seu para instalar.", () -> {
                Atualizador.pedirToque(null);
                abrirOuAvisar(toque);
            });
            aoCancelar = () -> Atualizador.pedirToque(null);
        }
    }

    @Override
    protected void onStop() {
        super.onStop();
        visivel = false;
        emUso = false;
        if (voz != null) voz.stop();
        instalarSePronto();
    }

    @Override
    protected void onDestroy() {
        fundo.shutdownNow();
        voz.shutdown();
        super.onDestroy();
    }
}
