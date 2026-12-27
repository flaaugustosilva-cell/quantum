package br.quantum.assistente;

import android.content.Context;
import java.io.File;
import java.io.IOException;
import java.io.InputStream;
import java.nio.file.Files;
import java.util.Arrays;
import java.util.List;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;
import org.vosk.LibVosk;
import org.vosk.LogLevel;
import org.vosk.Model;
import org.vosk.Recognizer;

/**
 * Segunda opinião sobre a chamada, no próprio aparelho: o detector é rápido e se engana, este reconhecedor é mais pesado e só
 * abre depois de um disparo. Conhece só as palavras da lista: não transcreve conversa.
 */
final class Conferencia {
    private static final String PALAVRAS = new JSONArray(Arrays.asList("quantum", "quanto", "quanta", "quantos", "quantas", "quando", "enquanto",
            "quântico", "quântica", "quânticos", "quânticas", "quantidade", "portanto", "tanto", "canto", "[unk]")).toString();
    /** Ele escreve "quanto" em metade dos "Quantum" bem ditos. Só com "quantum" a conferência recusaria mais da metade das chamadas. */
    private static final List<String> ACEITAS = Arrays.asList("quantum", "quanto", "quantos", "quando", "enquanto");
    private static final String[] ARQUIVOS = {"final.mdl", "HCLr.fst", "words.txt", "phones.txt", "word_boundary.int", "disambig_tid.int", "mfcc.conf",
            "ivector/final.dubm", "ivector/final.ie", "ivector/final.mat", "ivector/global_cmvn.stats", "ivector/online_cmvn.conf", "ivector/splice.conf"};
    private static final String NOME = "voz-frase-1";

    private final File pasta;

    /** O reconhecedor só lê de arquivos: na primeira vez, copia o modelo do instalador para a área privada do app. */
    Conferencia(Context c) throws IOException {
        pasta = new File(c.getNoBackupFilesDir(), NOME);
        if (pasta.isDirectory()) return;
        File meio = new File(c.getNoBackupFilesDir(), NOME + ".tmp");
        apagar(meio);
        if (!new File(meio, "ivector").mkdirs()) throw new IOException("modelo");
        for (String a : ARQUIVOS) {
            try (InputStream e = c.getAssets().open("voz/frase/" + a)) {
                Files.copy(e, new File(meio, a).toPath());
            }
        }
        if (!meio.renameTo(pasta)) throw new IOException("modelo");
    }

    static boolean existe(Context c) {
        try (InputStream e = c.getAssets().open("voz/frase/" + ARQUIVOS[0])) {
            return true;
        } catch (IOException e) {
            return false;
        }
    }

    private static void apagar(File f) {
        File[] l = f.listFiles();
        if (l != null) for (File x : l) apagar(x);
        f.delete();
    }

    /** O som é o do disparo, com um pouco antes e depois. Abre e fecha o modelo a cada vez, para não segurar uns 100 MB à toa. */
    boolean confirma(short[] som) throws IOException {
        try {
            LibVosk.setLogLevel(LogLevel.WARNINGS);
            try (Model m = new Model(pasta.getPath()); Recognizer r = new Recognizer(m, Palavra.TAXA, PALAVRAS)) {
                r.setWords(true);
                r.acceptWaveForm(som, som.length);
                return aceita(r.getFinalResult());
            }
        } catch (LinkageError | RuntimeException e) {
            throw new IOException("conferencia", e);
        }
    }

    static boolean aceita(String resposta) throws IOException {
        try {
            JSONArray l = new JSONObject(resposta).optJSONArray("result");
            for (int i = 0; l != null && i < l.length(); i++) if (ACEITAS.contains(l.getJSONObject(i).getString("word"))) return true;
            return false;
        } catch (JSONException e) {
            throw new IOException("conferencia", e);
        }
    }
}
