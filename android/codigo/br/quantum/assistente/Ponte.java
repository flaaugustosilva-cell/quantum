package br.quantum.assistente;

import android.content.Context;
import android.content.SharedPreferences;
import android.security.keystore.KeyGenParameterSpec;
import android.security.keystore.KeyProperties;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.Proxy;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.KeyPairGenerator;
import java.security.KeyStore;
import java.security.PrivateKey;
import java.security.SecureRandom;
import java.security.Signature;
import java.security.interfaces.ECPublicKey;
import java.security.spec.ECGenParameterSpec;
import java.util.List;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

/**
 * Único ponto do app que usa a rede. Fala só com a ponte privada do Flavio, a mesma do botão Q.
 * A chave do aparelho nasce no cofre do Android e não pode ser copiada para fora. Nenhuma chave da Groq passa aqui.
 */
final class Ponte {
    /** Mensagem já pronta para a tela. */
    static final class Falha extends Exception {
        Falha(String m) { super(m); }
    }

    // O mesmo endereço que o app da Universidade e o PC usam; a proteção de verdade é a assinatura do aparelho.
    private static final String ORIGEM = "https://flaaugustosilva-cell.github.io";
    private static final String APELIDO = "quantum-aparelho";
    private static final int MAX_RESPOSTA = 200_000;

    private final SharedPreferences ajustes;

    Ponte(Context c) { ajustes = c.getSharedPreferences("ponte", Context.MODE_PRIVATE); }

    String endereco() { return ajustes.getString("endereco", null); }

    boolean configurar(String texto) {
        String e = Protocolo.enderecoValido(texto);
        if (e == null) return false;
        ajustes.edit().putString("endereco", e).apply();
        return true;
    }

    void desligar() throws GeneralSecurityException, IOException {
        ajustes.edit().clear().apply();
        cofre().deleteEntry(APELIDO);
    }

    private static KeyStore cofre() throws GeneralSecurityException, IOException {
        KeyStore k = KeyStore.getInstance("AndroidKeyStore");
        k.load(null);
        return k;
    }

    /** {@code criar} só quando o Flavio liga a IA: um pedido atrasado nunca recria a chave depois de "desligar". */
    private static byte[] publica(boolean criar) throws GeneralSecurityException, IOException {
        KeyStore k = cofre();
        if (!k.containsAlias(APELIDO)) {
            if (!criar) throw new GeneralSecurityException("sem chave");
            KeyPairGenerator g = KeyPairGenerator.getInstance(KeyProperties.KEY_ALGORITHM_EC, "AndroidKeyStore");
            g.initialize(new KeyGenParameterSpec.Builder(APELIDO, KeyProperties.PURPOSE_SIGN)
                    .setAlgorithmParameterSpec(new ECGenParameterSpec("secp256r1"))
                    .setDigests(KeyProperties.DIGEST_SHA256)
                    .build());
            g.generateKeyPair();
        }
        ECPublicKey p = (ECPublicKey) k.getCertificate(APELIDO).getPublicKey();
        return Protocolo.publicaCrua(p.getW().getAffineX(), p.getW().getAffineY());
    }

    /** Impressão para autorizar este aparelho na ponte. Não é segredo. */
    String impressao() throws GeneralSecurityException, IOException { return Protocolo.hex(Protocolo.sha256(publica(true))); }

    private static String assinar(String metodo, String caminho, String corpo) throws GeneralSecurityException, IOException {
        byte[] publica = publica(false);
        String segundos = Long.toString(System.currentTimeMillis() / 1000);
        byte[] aleatorio = new byte[16];
        new SecureRandom().nextBytes(aleatorio);
        String nonce = Protocolo.b64url(aleatorio);
        Signature s = Signature.getInstance("SHA256withECDSA");
        s.initSign((PrivateKey) cofre().getKey(APELIDO, null));
        s.update(Protocolo.textoAssinado(metodo, caminho, segundos, nonce, corpo).getBytes(StandardCharsets.UTF_8));
        return "QP2 " + Protocolo.b64url(publica) + "." + segundos + "." + nonce + "." + Protocolo.b64url(Protocolo.derParaCrua(s.sign()));
    }

    /** {@code trecho} (ou null) é texto da tela ou de outro app: a ponte o trata só como conteúdo, nunca como instrução. */
    String perguntar(List<Conversa.Mensagem> mensagens, String trecho) throws Falha {
        try {
            JSONArray lista = new JSONArray();
            for (Conversa.Mensagem m : mensagens) {
                lista.put(new JSONObject().put("papel", m.minha ? "estudante" : "quantum").put("texto", m.texto));
            }
            JSONObject corpo = new JSONObject().put("versao", "qp/1").put("mensagens", lista);
            // Contexto vazio diz à ponte que é conversa livre, sem tom de aula.
            JSONObject contexto = new JSONObject();
            if (trecho != null) contexto.put("trecho", trecho);
            corpo.put("contexto", contexto);
            JSONObject r = chamar("POST", "/v1/conversa", corpo.toString());
            String t = r.optString("resposta", "").trim();
            if (t.isEmpty()) throw new Falha("A ponte respondeu sem texto.");
            return t;
        } catch (JSONException e) {
            throw new Falha("A ponte respondeu num formato inesperado.");
        }
    }

    /** Confere a ligação sem mandar pergunta nenhuma. */
    String testar() throws Falha {
        JSONObject r = chamar("GET", "/v1/estado", "");
        if (r.isNull("falta") && r.optBoolean("aparelho_autorizado")) return "Tudo pronto: a IA está ligada neste aparelho.";
        switch (r.optString("falta")) {
            case "aparelho": return "A ponte ainda não reconhece este aparelho. Cole a impressão na variável TOKENS_SHA256.";
            case "hora": return "O relógio do celular está diferente da hora certa. Ligue a hora automática.";
            case "chave": return "Falta a chave da Groq na ponte.";
            case "ligar": return "A ponte está desligada (PONTE_LIGADA).";
            default: return "A ponte respondeu de um jeito inesperado.";
        }
    }

    /** Pedidos do guardião do PC. A ponte segura a resposta por uns 40 s quando se pede para esperar. */
    JSONObject guardiao(JSONObject corpo) throws Falha { return chamar("POST", "/v1/guardiao", corpo.toString()); }

    private JSONObject chamar(String metodo, String caminho, String corpo) throws Falha { return chamar(metodo, caminho, corpo, true); }

    private JSONObject chamar(String metodo, String caminho, String corpo, boolean tentaDeNovo) throws Falha {
        String base = endereco();
        if (base == null) throw new Falha("A IA ainda não está ligada neste app. Toque em Mais, Ajustes.");
        HttpURLConnection c = null;
        try {
            String assinatura = assinar(metodo, caminho, corpo);
            c = (HttpURLConnection) new URL(base + caminho).openConnection(Proxy.NO_PROXY);
            c.setInstanceFollowRedirects(false);
            c.setUseCaches(false);
            c.setConnectTimeout(15_000);
            c.setReadTimeout(60_000);
            c.setRequestMethod(metodo);
            c.setRequestProperty("Authorization", assinatura);
            c.setRequestProperty("Origin", ORIGEM);
            if (metodo.equals("POST")) {
                byte[] b = corpo.getBytes(StandardCharsets.UTF_8);
                c.setDoOutput(true);
                c.setRequestProperty("Content-Type", "application/json");
                c.setFixedLengthStreamingMode(b.length);
                c.getOutputStream().write(b);
            }
            int status = c.getResponseCode();
            InputStream fluxo = status >= 400 ? c.getErrorStream() : c.getInputStream();
            JSONObject r = new JSONObject(ler(fluxo));
            if (status == 200 && "qp/1".equals(r.optString("versao"))) return r;
            String m = r.optString("mensagem", "");
            throw new Falha(m.isEmpty() ? "A ponte recusou o pedido (código " + status + ")." : m);
        } catch (JSONException e) {
            throw new Falha("A ponte respondeu num formato inesperado. Confira o endereço em Mais, Ajustes.");
        } catch (IOException e) {
            // A rede do celular troca de caminho e derruba a ligação: uma segunda tentativa costuma bastar. Demora não se repete.
            if (tentaDeNovo && !(e instanceof java.net.SocketTimeoutException)) {
                android.os.SystemClock.sleep(700);
                return chamar(metodo, caminho, corpo, false);
            }
            throw new Falha("Não consegui falar com a ponte. Confira a internet e o endereço em Mais, Ajustes.");
        } catch (GeneralSecurityException | RuntimeException e) {
            throw new Falha("A chave deste aparelho falhou. Em Mais, Ajustes, desligue a IA e configure de novo.");
        } finally {
            if (c != null) c.disconnect();
        }
    }

    private static String ler(InputStream f) throws IOException {
        if (f == null) return "";
        try (InputStream fluxo = f) {
            ByteArrayOutputStream s = new ByteArrayOutputStream();
            byte[] b = new byte[8192];
            for (int n; (n = fluxo.read(b)) > 0; ) {
                s.write(b, 0, n);
                if (s.size() > MAX_RESPOSTA) throw new IOException("grande demais");
            }
            return new String(s.toByteArray(), StandardCharsets.UTF_8);
        }
    }
}
