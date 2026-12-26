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
import android.speech.tts.TextToSpeech;
import android.text.InputType;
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
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** Tela única: conversa, cartão de confirmação e ajustes. Fechar o app apaga a conversa; só ficam guardados os lembretes, a memória e os pedidos falados. */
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
    // Muda quando a conversa é apagada: resposta atrasada de uma conversa antiga é descartada.
    private int geracao;
    // Depois de uma resposta sobre a tela ou as notificações, as seguintes podem repetir o conteúdo: não são faladas.
    private boolean sensivel;
    private boolean porVoz;
    // Texto da tela ou de outro app: só acompanha uma pergunta, nunca é lido como comando.
    private TextoDaTela anexo;
    /** A última pergunta que a memória respondeu, caso ele queira mandar também para a IA. */
    private String paraIa;
    private TextToSpeech voz;
    private boolean vozPronta;
    private Ouvido ouvido;
    /** A frase que está sendo atendida foi falada e é uma pergunta comum: pode ir para a IA sem cartão. */
    private boolean direto;
    private Button falar;
    private static final int SALVAR_PEDIDOS = 9;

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
        falar = findViewById(R.id.falar);
        falar.setOnClickListener(v -> alternarConversa());
        ouvido = new Ouvido(this, new Ouvido.Dono() {
            @Override public boolean podeOuvir() {
                return visivel && !ocupado && confirmar == null && permitido == null && !esperandoRetorno && hasWindowFocus() && entrada.getText().length() == 0;
            }
            @Override public void estado(String t) { entrada.setHint(t); }
            @Override public void ouviu(String t) {
                porVoz = false;
                atender(t, true);
            }
            @Override public void desligou(String motivo) {
                falar.setText("Falar");
                entrada.setHint("Peça ou pergunte");
                getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
                if (motivo != null) quantum(motivo);
            }
        });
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
            if (daTela != null && daTela.reservada) {
                anexo = null;
                quantum("Oi. Não li a tela que estava aberta, porque parece ser de banco, pagamento ou senhas.");
                return;
            }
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
        atender(t, false);
    }

    private void atender(String t, boolean falado) {
        fecharCartao();
        linha("Você", t);
        if (falado && Interprete.semCortesia(t).matches("(?:par(?:ar?|e)|encerr(?:ar?|e)|termin(?:ar?|e)|deslig(?:ar?|ue))(?: de ouvir| a conversa| a escuta| o microfone)?|chega|tchau|ate (?:logo|mais)|silencio|(?:e )?so isso")) {
            ouvido.desligar("Parei de ouvir.");
            return;
        }
        if (falado && Interprete.normalizar(t).matches("(?:(?:quantum|ok|oi|ta bom|certo) )*(?:muito )?(?:obrigad[oa]|valeu)(?: quantum| por favor)?")) {
            quantum("De nada.");
            return;
        }
        Pedido p = Interprete.entender(t);
        if (falado) Pedidos.anotar(this, p, t);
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
            else propor(a.descricao, () -> quantum(aparelho.executar(p, a)));
        }
    }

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
        // Só na tela: o que ele guardou não é lido em voz alta, porque pode haver gente por perto.
        if (l.isEmpty()) return false;
        boolean ia = ponte.endereco() != null;
        paraIa = ia ? pergunta : null;
        linha("QUANTUM", "Você me mandou guardar:\n" + Memoria.lista(l) + (ia ? "\n\nSe não era isso, diga \"perguntar à IA\"." : ""));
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
    }

    private void verMemoria(Pedido p) {
        if (!p.texto.isEmpty()) {
            // "O que você sabe sobre buracos negros?" sem nota nenhuma é pergunta para a IA.
            if (!mostrarNotas(p.texto, p.quem)) proporPergunta(p.quem, anexo);
            return;
        }
        List<Memoria.Nota> l = Memoria.todas(this);
        if (l.isEmpty()) quantum("Ainda não guardei nada. Diga, por exemplo: guarde que meu sapato é 42.");
        else linha("QUANTUM", "Você me mandou guardar:\n" + Memoria.lista(l));
    }

    private void esquecer(String assunto) {
        List<Memoria.Nota> l = assunto.isEmpty() ? Memoria.todas(this) : Memoria.sobre(this, assunto);
        if (l.isEmpty()) {
            quantum(assunto.isEmpty() ? "Não há nada guardado." : "Não achei nada guardado sobre \"" + assunto + "\". Diga \"ver a memória\" para conferir.");
            return;
        }
        proporSemFalar("Esquecer " + (l.size() == 1 ? "esta anotação" : "estas " + l.size() + " anotações") + ". Não dá para desfazer.\n\n" + Memoria.lista(l),
                () -> quantum(Memoria.esquecer(this, l) ? "Esqueci." : "Não consegui apagar agora. Tente de novo."));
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
    }

    /** Sem poder avisar, um lembrete não serve: pede a permissão antes de criar. */
    private void comAvisos(Runnable r) {
        if (Lembretes.podeAvisar(this)) r.run();
        else if (Build.VERSION.SDK_INT >= 33 && checkSelfPermission(android.Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) {
            pedirPermissao(android.Manifest.permission.POST_NOTIFICATIONS, r, "Sem a permissão de avisos o lembrete não apareceria. Nada foi criado. Para liberar: Configurações, Apps, QUANTUM, Notificações.");
        } else quantum("Os avisos do QUANTUM estão desligados, e o lembrete não apareceria. Nada foi criado. Para ligar: Configurações, Apps, QUANTUM, Notificações.");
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
        if (l.isEmpty()) quantum("Nenhum lembrete marcado.");
        else linha("QUANTUM", linhasDe(l));
    }

    private void apagarLembretes(Pedido p) {
        List<Lembretes.Lembrete> saem = new ArrayList<>();
        String alvo = Interprete.normalizar(p.texto);
        for (Lembretes.Lembrete l : Lembretes.todos(this)) if ((" " + Interprete.normalizar(l.texto) + " ").contains(alvo.isEmpty() ? "" : " " + alvo + " ")) saem.add(l);
        if (saem.isEmpty()) {
            quantum(p.texto.isEmpty() ? "Nenhum lembrete marcado." : "Nenhum lembrete com \"" + p.texto + "\". Diga \"ver os lembretes\" para conferir.");
            return;
        }
        proporSemFalar("Apagar " + (saem.size() == 1 ? "este lembrete" : "estes " + saem.size() + " lembretes") + ":\n\n" + linhasDe(saem), () -> {
            for (Lembretes.Lembrete l : saem) Lembretes.tirar(this, l.id);
            quantum("Apagado.");
        });
    }

    private void agenda(Pedido p) {
        if (checkSelfPermission(android.Manifest.permission.READ_CALENDAR) != PackageManager.PERMISSION_GRANTED) {
            propor("O Android vai perguntar se o QUANTUM pode ver a sua agenda. Eu só olho quando você pedir, mostro só na tela, e não gravo nem envio nada dela.",
                    () -> pedirPermissao(android.Manifest.permission.READ_CALENDAR, () -> mostrarAgenda(p), "Sem essa permissão não vejo a agenda. Para liberar depois: Configurações, Apps, QUANTUM, Permissões."));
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
                    + "O risco: é um acesso forte, o mesmo que golpes usam, porque permite ver e tocar em qualquer tela. O QUANTUM só o usa durante uma tarefa sua, nos apps da sua lista e com seu Fazer em cada passo. Se algum app de banco reclamar, desligue em Ajustes.\n\n"
                    + "Na próxima tela, toque em QUANTUM e ligue. Se aparecer configuração restrita: Configurações, Apps, QUANTUM, ⋮, Permitir configurações restritas. Se o Play Protect avisar, não o desligue: me conte.",
                    () -> abrirOuAvisar(new Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS)));
            dizer("Falta ligar o acesso. Leia o cartão.");
            return;
        }
        StringBuilder s = new StringBuilder("Abrir o " + app.nome + " e, lá, pedir seu toque antes de cada passo:\n");
        for (int i = 0; i < passos.size(); i++) s.append("\n").append(i + 1).append(". ").append(passos.get(i));
        for (Mexer.Passo x : passos) {
            if (x.verbo != Mexer.Verbo.DIGITAR || x.alvo.isEmpty()) continue;
            s.append("\n\nSe esse campo estiver escondido, toco antes no botão que o abre, com mais um Fazer.");
            break;
        }
        proporSemFalar(s + "\n\nO botão Parar fica à vista o tempo todo.", () -> {
            if (!Mao.comecar(app.pacote, app.nome, passos)) {
                quantum("O acesso caiu ou o app saiu da lista. Nada foi feito. Peça de novo.");
                return;
            }
            quantum("Abrindo o " + app.nome + ". Confira cada passo no cartão que aparece lá.");
            abrirOuAvisar(app.abrir);
        });
        dizer("Confira os passos no cartão.");
    }

    private void proporLiberar(Aparelho.App app, Runnable depois) {
        propor("Liberar o " + app.nome + " para o QUANTUM tocar e digitar nele?\n(" + app.pacote + ")\n\nCada passo ainda vai pedir seu Fazer. A lista fica só neste celular. Para tirar: tirar o " + app.nome + " da lista.", () -> {
            if (!Mexer.liberar(this, app.pacote, true)) quantum("Não consegui guardar a lista. Tente de novo.");
            else {
                quantum("O " + app.nome + " está liberado.");
                if (depois != null) depois.run();
                // Um toque duplo não pode aprovar o cartão seguinte sem ele ler.
                liberaEm = SystemClock.elapsedRealtime() + 1000;
            }
        });
    }

    private void liberar(Pedido p) {
        if (p.a < 0) {
            StringBuilder s = new StringBuilder();
            for (String pacote : Mexer.liberados(this)) s.append("\n• ").append(nomeDoPacote(pacote));
            quantum(s.length() == 0 ? "Nenhum app liberado. Diga, por exemplo: liberar o app Spotify." : "Só mexo nestes, com seu Fazer em cada passo:" + s);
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
        String avisos = !Notificacoes.liberado(this) ? "sem acesso. Diga \"ver as notificações\" para liberar."
                : abertas == null ? "o Android ainda está ligando o acesso. Tente de novo em alguns segundos."
                : Aviso.contagem(abertas).isEmpty() ? "nenhuma." : Aviso.contagem(abertas) + ". Diga \"ver as notificações\" para ler.";
        List<Lembretes.Lembrete> deHoje = new ArrayList<>();
        long fim = hoje.plusDays(1).atStartOfDay(java.time.ZoneId.systemDefault()).toInstant().toEpochMilli();
        for (Lembretes.Lembrete l : Lembretes.todos(this)) if (l.quando < fim) deHoje.add(l);
        int minha = geracao;
        fundo.execute(() -> {
            String t = podeAgenda ? Agenda.ler(c, hoje, 1) : null;
            String agenda = !podeAgenda ? " sem acesso. Diga \"o que tenho hoje?\" para liberar."
                    // A primeira linha é a data, que aqui sobraria.
                    : t == null ? " não consegui ler agora." : t.isEmpty() ? " nada marcado." : t.substring(t.indexOf('\n'));
            principal.post(() -> {
                if (isDestroyed() || minha != geracao) return;
                // Só na tela, sem voz: pode haver gente por perto.
                linha("QUANTUM", "Seu dia\n\nAgenda de hoje:" + agenda + "\n\nLembretes de hoje:" + (deHoje.isEmpty() ? " nenhum." : "\n" + linhasDe(deHoje))
                        + "\n\nNotificações abertas: " + avisos);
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
                // Só na tela: compromissos não são lidos em voz alta, porque pode haver gente por perto.
                else linha("QUANTUM", t);
            });
        });
    }

    /** O que venceu com os avisos desligados. Só sai da lista quando ele toca em "Fazer". */
    private void mostrarPerdidos() {
        List<Lembretes.Lembrete> l = Lembretes.perdidos(this);
        if (l.isEmpty() || confirmar != null || anexo != null || permitido != null) return;
        proporSemFalar("Estes lembretes passaram com os avisos do QUANTUM desligados:\n\n" + linhasDe(l) + "\n\nToque em \"Fazer\" para tirar da lista. Para voltar a avisar: Configurações, Apps, QUANTUM, Notificações.", () -> {
            for (Lembretes.Lembrete x : l) Lembretes.tirar(this, x.id);
            quantum("Tirei da lista.");
        });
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
            case AVISOS_RESUMIR: {
                List<Aviso> podem = new ArrayList<>();
                for (Aviso a : escolhidos) if (!a.reservado()) podem.add(a);
                int fora = escolhidos.size() - podem.size();
                lista = Aviso.lista(podem);
                if (lista.isEmpty()) {
                    quantum("Não há o que resumir: as notificações abertas parecem ser de banco, pagamento ou senha, e essas não vão para a IA. Diga \"ver as notificações\" para ler aqui.");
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
        if (junto == null && direto && !sensivel) {
            // Na conversa por voz ele escolheu mandar a pergunta direto. Texto da tela ou de notificações continua no cartão.
            perguntar(t, null);
            return;
        }
        int antes = junto != null ? 0 : (conversa.para(t).size() - 1) / 2;
        String descricao = "Enviar para a IA (sua ponte → Groq):\n\n" + t
                + (junto != null ? "\n\nVai junto este texto" + (junto.origem.isEmpty() ? "" : " " + junto.origem) + (junto.cortado ? ", só o começo, porque não coube tudo" : "") + ":\n" + junto.texto
                        + "\n\nA resposta fica nesta conversa e pode ir junto nas próximas perguntas. Para evitar, use Apagar esta conversa, no menu." : "")
                + (direto && sensivel ? "\n\nEste cartão aparece porque a conversa tem texto da tela ou das notificações. Para voltar a mandar direto, use Apagar esta conversa, em Ajustes." : "")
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
                CharSequence mostrado = certo ? TextoRico.montar(texto) : texto;
                if (!sensivel) quantum(mostrado);
                else linha("QUANTUM", mostrado);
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
        ouvido.conferir();
        liberaEm = 0;
        // Texto longo rola dentro do cartão, sem empurrar os botões para fora da tela.
        cartao.getLayoutParams().height = descricao.length() > 300
                ? getResources().getDisplayMetrics().heightPixels / 3 : LinearLayout.LayoutParams.WRAP_CONTENT;
        cartao.setVisibility(View.VISIBLE);
        cartao.requestLayout();
    }

    private void fecharCartao() {
        confirmar = null;
        trocar = null;
        aoCancelar = null;
        cartao.setVisibility(View.GONE);
    }

    private TextView quantum(CharSequence t) {
        dizer(t.toString());
        return linha("QUANTUM", t);
    }

    private TextView linha(String quem, CharSequence t) {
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

    /** Liga ou desliga a conversa por voz. Sem a permissão, o cartão explica antes de o Android perguntar. */
    private void alternarConversa() {
        if (voz != null) voz.stop();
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
        proporSemFalar("Ligar a conversa por voz. O Android vai pedir o microfone.\n\nEu ouço só com esta tela aberta e \"Ouvindo\" aparecendo, e respondo por escrito. "
                + "Toque em Parar ou diga \"parar\" para desligar. Depois de 2 minutos em silêncio ou em pausa, desligo sozinho.\n\n"
                + "Suas perguntas vão direto para a IA, com as últimas trocas da conversa e sem este cartão. Isso vale para qualquer pessoa que falar por perto. Recados, ligações e outras ações continuam pedindo seu toque.\n\n"
                + "Quem transforma a voz em texto é o celular ou o serviço de voz dele (em geral, do Google), e nesse caso o som pode sair do celular. Eu não gravo o som. Guardo só neste celular o texto de perguntas e pedidos simples, para treinar a TEIA; veja ou apague em Ajustes.",
                () -> pedirPermissao(android.Manifest.permission.RECORD_AUDIO, this::conversar, "Sem o microfone, a conversa por voz não funciona. Para liberar depois: Configurações, Apps, QUANTUM, Permissões."));
    }

    private void conversar() {
        falar.setText("Parar");
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        ouvido.ligar();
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
        propor("O ícone antigo da Universidade já pode sair, porque ela abre por aqui.\n\nSeu progresso apareceu e você já tocou em Salvar cópia? Se sim, toque em Fazer e depois em Desinstalar. "
                + "Se o celular oferecer apagar os dados do site, não aceite. Se não, toque em Cancelar.", () -> {
            String antigo = aparelho.iconeAntigo();
            if (antigo == null) quantum("O ícone antigo já saiu.");
            else abrirOuAvisar(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.fromParts("package", antigo, null)));
        });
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
            itens.put("Autorizar pedidos do PC pelo celular", () -> startActivity(new Intent(this, TelaGuardiao.class).setAction(TelaGuardiao.CONFIGURAR)));
            itens.put("Desligar a IA neste aparelho", this::desligar);
        }
        int pedidos = Pedidos.quantos(this);
        if (pedidos > 0) itens.put("Pedidos para a TEIA (" + pedidos + (Pedidos.cheio(this) ? ", cheio: salve e apague" : "") + ")", this::pedidosDaTeia);
        itens.put("Apagar esta conversa", this::apagarConversa);
        List<Runnable> acoes = new ArrayList<>(itens.values());
        new AlertDialog.Builder(this).setTitle("Ajustes · versão " + Atualizador.instalado(this).versionName)
                .setItems(itens.keySet().toArray(new String[0]), (d, i) -> acoes.get(i).run()).setNegativeButton("Fechar", null).show();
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
                        () -> quantum(Pedidos.apagar(this) ? "Apaguei os pedidos." : "Não consegui apagar agora.")))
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
        quantum("Conversa apagada." + (Pedidos.quantos(this) > 0 ? " Os pedidos para a TEIA continuam guardados; para apagar, use Ajustes." : ""));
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
                    if (confirmar == null && anexo == null && !ocupado && !ouvido.ligado() && entrada.getText().length() == 0) oferecerTroca();
                    else linha("QUANTUM", "Tem versão nova pronta. Ela entra quando você sair do app, e a conversa desta tela é apagada nessa hora.");
                    return;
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

    /** Com o toque dele, troca na hora, sem precisar sair do app. */
    void oferecerTroca() {
        propor("Tem versão nova pronta. Atualizar agora? O app fecha por alguns segundos e a conversa desta tela é apagada; depois é só abrir de novo.\n\nSe cancelar, ela entra quando você sair do app.", () -> {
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
        } else quantum("O Android não aceitou a versão nova agora. Tente de novo em Ajustes, Procurar atualização.");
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
                || !energia.isInteractive() || entrada.getText().length() > 0) return;
        long versao = versaoPronta;
        atualizacao = null;
        Atualizador.FILA.execute(() -> {
            boolean entregue = true;
            try {
                entregue = atualizador.instalar(f, versao, () -> !emUso && !Mao.ocupada());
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
        esperandoRetorno = false;
        emUso = true;
        Atualizador.aoResponder = this::respostaDaTroca;
        VigiaGuardiao.conferir(this);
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
        ouvido.desligar(null);
        emUso = false;
        Atualizador.aoResponder = null;
        if (voz != null) voz.stop();
        instalarSePronto();
    }

    @Override
    protected void onDestroy() {
        ouvido.desligar(null);
        aparelho.soltarChrome();
        fundo.shutdownNow();
        voz.shutdown();
        super.onDestroy();
    }
}
