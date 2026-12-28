package br.quantum.assistente;

import android.content.Context;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.time.OffsetDateTime;
import java.time.temporal.ChronoUnit;
import org.json.JSONException;
import org.json.JSONObject;

/**
 * O texto do que o Flavio fala na conversa por voz, para treinar a TEIA. Fica só na área privada do app, um JSON por linha,
 * até ele salvar uma cópia ou apagar. Nada é enviado daqui.
 */
final class Pedidos {
    private Pedidos() {}

    static final long MAX_BYTES = 1_000_000;

    private static File arquivo(Context c) { return new File(c.getFilesDir(), "pedidos.jsonl"); }

    /** Só entram perguntas e pedidos sobre o aparelho. Recado, lembrete, memória, endereço e dado pessoal evidente ficam de fora. */
    static boolean serve(Pedido p, String t) {
        switch (p.tipo) {
            case PERGUNTA:
                if (Interprete.pareceAcao(t)) return false;
                break;
            case CONTA: case MUSICA: case TOCAR: case CAMERA: case AJUDA: case HORA: case BATERIA: case ESPACO: case AJUSTES: case ALARME: case TIMER: case LANTERNA: case VOLUME: case ESTUDAR:
            case DIA: case AGENDA_VER: case LEMBRETES_VER:
                break;
            default:
                return false;
        }
        return t.length() <= 500 && Privacidade.motivoBloqueio(t) == null && Privacidade.motivoParaNaoGuardar(t) == null;
    }

    static synchronized void anotar(Context c, Pedido p, String t) {
        File f = arquivo(c);
        if (!serve(p, t) || cheio(c)) return;
        try (FileOutputStream s = new FileOutputStream(f, true)) {
            String linha = new JSONObject().put("v", 1).put("origem", "voz").put("quando", OffsetDateTime.now().truncatedTo(ChronoUnit.MINUTES).toString())
                    .put("texto", t).put("entendido", p.tipo.name()).toString();
            s.write((linha + "\n").getBytes(StandardCharsets.UTF_8));
        } catch (IOException | JSONException e) {
            // Perder um exemplo de treino não pode atrapalhar a conversa.
        }
    }

    /** Tudo o que está guardado, exatamente como iria para a cópia. */
    static synchronized String tudo(Context c) {
        try {
            File f = arquivo(c);
            return f.exists() ? new String(Files.readAllBytes(f.toPath()), StandardCharsets.UTF_8) : "";
        } catch (IOException e) {
            return "";
        }
    }

    static boolean cheio(Context c) { return arquivo(c).length() > MAX_BYTES; }

    static int quantos(Context c) {
        int n = 0;
        for (char x : tudo(c).toCharArray()) if (x == '\n') n++;
        return n;
    }

    static synchronized boolean apagar(Context c) { return !arquivo(c).exists() || arquivo(c).delete(); }
}
