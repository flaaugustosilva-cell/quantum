package br.quantum.assistente;

import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageInfo;
import android.content.pm.PackageInstaller;
import android.content.pm.PackageManager;
import android.content.pm.Signature;
import android.os.Build;
import android.os.SystemClock;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.Proxy;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.Arrays;
import java.util.HashSet;
import java.util.Set;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import org.json.JSONException;
import org.json.JSONObject;

/**
 * Atualiza o próprio QUANTUM. Busca só neste endereço fixo, sem mandar nada do Flavio, e só aceita um instalador do
 * mesmo app, mais novo e assinado com a mesma chave. O Android confere a assinatura outra vez ao instalar.
 */
final class Atualizador {
    static final String BASE = "https://flaaugustosilva-cell.github.io/universidade-pessoal-app/android/";
    static final int MAX_FALHAS = 3;
    private static final int MAX_APK = 40 * 1024 * 1024;

    /** O que o arquivo versao.json publicado diz. */
    static final class Versao {
        final long numero;
        final String nome;
        final String arquivo;
        final String sha256;

        private Versao(long numero, String nome, String arquivo, String sha256) {
            this.numero = numero;
            this.nome = nome;
            this.arquivo = arquivo;
            this.sha256 = sha256;
        }

        /** Null se algo estiver fora do formato. */
        static Versao ler(String json) {
            try {
                JSONObject o = new JSONObject(json);
                Versao v = new Versao(o.getLong("versao"), o.getString("nome"), o.getString("arquivo"), o.getString("sha256"));
                return v.numero > 0 && v.nome.matches("\\d+(?:\\.\\d+){1,2}") && v.arquivo.equals("QUANTUM-" + v.nome + ".apk")
                        && v.sha256.matches("[0-9a-f]{64}") ? v : null;
            } catch (JSONException e) {
                return null;
            }
        }
    }

    /** Fila própria: baixar não atrasa a IA, e fechar a tela não corta uma instalação no meio. */
    static final ExecutorService FILA = Executors.newSingleThreadExecutor();

    // Tela de confirmação do Android, depois que o estudante pede a atualização.
    private static Intent confirmacao;
    private static final String VERSAO = "versao";
    private static final String SESSAO = "sessao";
    private static final String ENTREGOU_EM = "entregouEm";
    static final long ESPERA_ANDROID_MS = 120_000;
    private static int sessao = -1;
    private static boolean tentouNesteProcesso;
    private static long entregouEm = -1;

    private final Context contexto;

    Atualizador(Context c) { contexto = c.getApplicationContext(); }

    /** Avisa a tela aberta do resultado: true se o Android pede um toque, false se a troca falhou. Só na linha principal. */
    static java.util.function.Consumer<Boolean> aoResponder;

    /** Entre entregar a versão nova e a resposta do Android, o app pode fechar a qualquer momento. */
    private static boolean instalando;

    static synchronized boolean emInstalacao() {
        if (instalando && entregouEm >= 0 && SystemClock.elapsedRealtime() - entregouEm >= ESPERA_ANDROID_MS) {
            terminar();
        }
        return instalando;
    }

    static synchronized boolean iniciar() {
        if (emInstalacao()) return false;
        terminar();
        tentouNesteProcesso = true;
        instalando = true;
        return true;
    }

    static synchronized void terminar() {
        instalando = false;
        sessao = -1;
        entregouEm = -1;
    }

    static synchronized void entregou(int id) {
        sessao = id;
        entregouEm = SystemClock.elapsedRealtime();
    }

    private static synchronized boolean recebeu(Context c, int id, long desde, boolean pedeToque) {
        emInstalacao();
        if (id < 0) return false;
        if (!tentouNesteProcesso && pedeToque) {
            // Depois de o processo fechar, só o Android pode comprovar que a sessão continua viva.
            long espera = SystemClock.elapsedRealtime() - desde;
            if (desde < 0 || espera < 0 || espera >= ESPERA_ANDROID_MS) return false;
            PackageInstaller.SessionInfo info = c.getPackageManager().getPackageInstaller().getSessionInfo(id);
            return info != null && c.getPackageName().equals(info.getAppPackageName())
                    && c.getPackageName().equals(info.getInstallerPackageName());
        }
        if (sessao != id) return false;
        if (pedeToque) {
            if (!instalando) return false;
            instalando = false;
        } else terminar();
        return true;
    }

    static synchronized void pedirToque(Intent i) { confirmacao = i; }

    /** Só olha. Quem usa ou recusa chama {@link #pedirToque} com null, para a confirmação não se perder no caminho. */
    static synchronized Intent verConfirmacao() { return confirmacao; }

    private static SharedPreferences memoria(Context c) { return c.getSharedPreferences("atualizacao", Context.MODE_PRIVATE); }

    /** Quantas vezes o Android recusou esta versão. Depois de {@link #MAX_FALHAS}, só tenta de novo a pedido. */
    int falhas(long versao) { return memoria(contexto).getLong("versao", 0) == versao ? memoria(contexto).getInt("falhas", 0) : 0; }

    static void anotarFalha(Context c, long versao) {
        SharedPreferences m = memoria(c);
        int n = m.getLong("versao", 0) == versao ? m.getInt("falhas", 0) : 0;
        m.edit().putLong("versao", versao).putInt("falhas", n + 1).apply();
    }

    static PackageInfo instalado(Context c) {
        try {
            return c.getPackageManager().getPackageInfo(c.getPackageName(), PackageManager.GET_SIGNING_CERTIFICATES);
        } catch (PackageManager.NameNotFoundException e) {
            throw new IllegalStateException(e);
        }
    }

    /** O nome da versão, só na primeira abertura depois de uma atualização; senão null. */
    String acabouDeAtualizar() {
        PackageInfo eu = instalado(contexto);
        long vista = memoria(contexto).getLong("vista", 0);
        if (vista == eu.getLongVersionCode()) return null;
        memoria(contexto).edit().putLong("vista", eu.getLongVersionCode()).apply();
        return vista != 0 || eu.lastUpdateTime > eu.firstInstallTime ? eu.versionName : null;
    }

    boolean podeInstalar() { return contexto.getPackageManager().canRequestPackageInstalls(); }

    /** A versão publicada, se for mais nova que a instalada; senão null. */
    Versao procurar() throws IOException {
        Versao v = Versao.ler(new String(baixar("versao.json", 4096), StandardCharsets.UTF_8));
        if (v == null) throw new IOException("formato");
        return v.numero > instalado(contexto).getLongVersionCode() ? v : null;
    }

    /** Baixa e confere. O arquivo fica na área temporária do app e é apagado depois de entregue ao Android. */
    @SuppressWarnings({"deprecation", "PackageManagerGetSignatures"})
    File preparar(Versao v) throws IOException {
        File[] antigos = contexto.getCacheDir().listFiles((d, n) -> n.startsWith("atualizacao"));
        if (antigos != null) for (File x : antigos) apagar(x);
        byte[] apk = baixar(v.arquivo, MAX_APK);
        if (!MessageDigest.isEqual(Protocolo.sha256(apk), deHex(v.sha256))) throw new IOException("arquivo diferente do anunciado");
        File f = File.createTempFile("atualizacao", ".apk", contexto.getCacheDir());
        try (FileOutputStream s = new FileOutputStream(f)) {
            s.write(apk);
        }
        // GET_SIGNATURES só faz o Android 10 preencher signingInfo de um arquivo; a comparação usa só signingInfo.
        PackageInfo novo = contexto.getPackageManager().getPackageArchiveInfo(f.getPath(),
                PackageManager.GET_SIGNING_CERTIFICATES | PackageManager.GET_SIGNATURES);
        if (!aceito(novo, instalado(contexto), v.numero)) {
            apagar(f);
            throw new IOException("assinatura, app ou versão não conferem");
        }
        return f;
    }

    /** Mesmo app, versão anunciada e mais nova, e exatamente as mesmas chaves de assinatura. */
    static boolean aceito(PackageInfo novo, PackageInfo atual, long anunciada) {
        if (novo == null || novo.signingInfo == null || atual.signingInfo == null) return false;
        Set<Signature> a = new HashSet<>(Arrays.asList(assinaturas(novo)));
        Set<Signature> b = new HashSet<>(Arrays.asList(assinaturas(atual)));
        return !a.isEmpty() && a.equals(b) && atual.packageName.equals(novo.packageName)
                && novo.getLongVersionCode() == anunciada && anunciada > atual.getLongVersionCode();
    }

    private static Signature[] assinaturas(PackageInfo p) {
        Signature[] s = p.signingInfo.getApkContentsSigners();
        return s == null ? new Signature[0] : s;
    }

    /** Entrega ao Android depois do toque em Atualizar. */
    void instalar(File f, long versao) throws IOException {
        PackageInstaller pi = contexto.getPackageManager().getPackageInstaller();
        pedirToque(null);
        for (PackageInstaller.SessionInfo velha : pi.getMySessions()) {
            try {
                pi.abandonSession(velha.getSessionId());
            } catch (RuntimeException e) {
                // já tinha acabado
            }
        }
        PackageInstaller.SessionParams p = new PackageInstaller.SessionParams(PackageInstaller.SessionParams.MODE_FULL_INSTALL);
        p.setAppPackageName(contexto.getPackageName());
        p.setSize(f.length());
        if (Build.VERSION.SDK_INT >= 31) p.setRequireUserAction(PackageInstaller.SessionParams.USER_ACTION_REQUIRED);
        int id = pi.createSession(p);
        try (PackageInstaller.Session s = pi.openSession(id)) {
            try (InputStream e = new FileInputStream(f); OutputStream o = s.openWrite("quantum", 0, f.length())) {
                byte[] b = new byte[65536];
                for (int n; (n = e.read(b)) > 0; ) o.write(b, 0, n);
                s.fsync(o);
            }
            // O Android escreve o resultado neste pedido; por isso ele é mutável, e aponta só para o nosso receptor interno.
            int tipo = PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= 31 ? PendingIntent.FLAG_MUTABLE : 0);
            entregou(id);
            Intent retorno = new Intent(contexto, Resultado.class).putExtra(VERSAO, versao)
                    .putExtra(SESSAO, id).putExtra(ENTREGOU_EM, SystemClock.elapsedRealtime());
            s.commit(PendingIntent.getBroadcast(contexto, id, retorno, tipo).getIntentSender());
        } catch (IOException | RuntimeException e) {
            try {
                pi.abandonSession(id);
            } catch (RuntimeException x) {
                // a sessão já tinha acabado
            }
            apagar(f);
            throw e;
        }
        apagar(f);
    }

    static void apagar(File f) {
        if (f.exists() && !f.delete()) f.setWritable(true); // a próxima busca limpa
    }

    /** Recebe do Android o resultado da instalação. Não é acessível a outros apps. */
    public static final class Resultado extends BroadcastReceiver {
        @Override
        @SuppressWarnings("deprecation")
        public void onReceive(Context c, Intent i) {
            int estado = i.getIntExtra(PackageInstaller.EXTRA_STATUS, PackageInstaller.STATUS_FAILURE);
            if (!recebeu(c, i.getIntExtra(SESSAO, -1), i.getLongExtra(ENTREGOU_EM, -1), estado == PackageInstaller.STATUS_PENDING_USER_ACTION)) return;
            if (estado == PackageInstaller.STATUS_PENDING_USER_ACTION) pedirToque(i.getParcelableExtra(Intent.EXTRA_INTENT));
            // "Abortada" é ele mesmo recusando ou nós desistindo da sessão: não é defeito.
            else if (estado != PackageInstaller.STATUS_SUCCESS && estado != PackageInstaller.STATUS_FAILURE_ABORTED) anotarFalha(c, i.getLongExtra(VERSAO, 0));
            if (aoResponder != null && estado != PackageInstaller.STATUS_SUCCESS) aoResponder.accept(estado == PackageInstaller.STATUS_PENDING_USER_ACTION);
        }
    }

    private static byte[] deHex(String s) {
        byte[] r = new byte[s.length() / 2];
        for (int i = 0; i < r.length; i++) r[i] = (byte) Integer.parseInt(s.substring(2 * i, 2 * i + 2), 16);
        return r;
    }

    private static byte[] baixar(String nome, int maximo) throws IOException {
        HttpURLConnection c = (HttpURLConnection) new URL(BASE + nome).openConnection(Proxy.NO_PROXY);
        try {
            c.setInstanceFollowRedirects(false);
            c.setUseCaches(false);
            // Sem isto o Android contaria o modelo do celular ao servidor.
            c.setRequestProperty("User-Agent", "QUANTUM");
            c.setRequestProperty("Cache-Control", "no-cache");
            c.setConnectTimeout(15_000);
            c.setReadTimeout(30_000);
            if (c.getResponseCode() != 200) throw new IOException("código " + c.getResponseCode());
            try (InputStream e = c.getInputStream()) {
                java.io.ByteArrayOutputStream s = new java.io.ByteArrayOutputStream();
                byte[] b = new byte[16384];
                for (int n; (n = e.read(b)) > 0; ) {
                    s.write(b, 0, n);
                    if (s.size() > maximo) throw new IOException("grande demais");
                }
                return s.toByteArray();
            }
        } finally {
            c.disconnect();
        }
    }
}
