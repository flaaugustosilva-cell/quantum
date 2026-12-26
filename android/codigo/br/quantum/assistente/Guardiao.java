package br.quantum.assistente;

import android.security.keystore.KeyGenParameterSpec;
import android.security.keystore.KeyProperties;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.KeyPairGenerator;
import java.security.KeyStore;
import java.security.PrivateKey;
import java.security.Signature;
import java.security.interfaces.ECPublicKey;
import java.security.spec.ECGenParameterSpec;
import java.security.spec.MGF1ParameterSpec;
import java.util.Base64;
import javax.crypto.Cipher;
import javax.crypto.spec.GCMParameterSpec;
import javax.crypto.spec.OAEPParameterSpec;
import javax.crypto.spec.PSource;
import javax.crypto.spec.SecretKeySpec;
import org.json.JSONException;
import org.json.JSONObject;

/**
 * Autorização do guardião do PC pelo celular. Duas chaves nascem no cofre do Android e não podem ser copiadas para fora: uma
 * decifra o pedido; a outra assina, e só com a digital a cada uso. Quem confere a assinatura é o guardião, no PC.
 */
final class Guardiao {
    private Guardiao() {}

    static final String PREFIXO = "quantum-guardiao/autorizar/1\n";
    private static final String ASSINA = "quantum-guardiao-assina";
    private static final String CIFRA = "quantum-guardiao-cifra";
    /** O guardião dá 2 minutos. Conta desde a chegada, porque o relógio do celular pode estar diferente do relógio do PC. */
    static final long VALIDADE_MS = 120_000;
    private static final int MAX_FALADO = 600;

    /** O pedido como o guardião escreveu. {@code corpo} é o texto exato que vai assinado. */
    static final class PedidoDoPc {
        final String corpo;
        final String numero;
        final int passos;
        final String rotulo;
        final String texto;

        private PedidoDoPc(String corpo, String numero, int passos, String rotulo, String texto) {
            this.corpo = corpo;
            this.numero = numero;
            this.passos = passos;
            this.rotulo = rotulo;
            this.texto = texto;
        }

        /** Lista fechada de campos: se o guardião mandar algo que este app não mostra, a digital não pode assinar. */
        static PedidoDoPc ler(String corpo, String id) throws JSONException {
            JSONObject o = new JSONObject(corpo);
            if (o.length() != 6 || !"qa/1".equals(o.getString("v"))) throw new JSONException("versão");
            String n = o.getString("n");
            int passos = o.getInt("passos");
            String rotulo = o.getString("rotulo");
            String texto = o.getString("texto");
            o.getLong("ate");
            if (!n.equals(id) || !n.matches("[0-9a-f]{32}") || passos < 1 || passos > 2 || rotulo.isEmpty() || rotulo.length() > 60 || texto.trim().isEmpty())
                throw new JSONException("formato");
            return new PedidoDoPc(corpo, n, passos, rotulo, texto);
        }

        byte[] paraAssinar() { return (PREFIXO + corpo).getBytes(StandardCharsets.UTF_8); }
    }

    /** O que é lido em voz alta: o começo do pedido, sem senhas, códigos nem sequências que ninguém entende de ouvido. */
    static String paraFalar(PedidoDoPc p) {
        String t = Privacidade.mascarar(p.texto).replaceAll("\\S*[0-9a-fA-F]{16,}\\S*", " código ").replaceAll("https?://([^/\\s]+)\\S*", "$1")
                .replaceAll("[=*_#<>|{}\\[\\]\\\\-]{2,}", " ").replaceAll("[ \\t]+", " ").trim();
        boolean cortado = t.length() > MAX_FALADO;
        if (cortado) t = t.substring(0, MAX_FALADO).replaceFirst("\\s\\S*$", "") + ". O resto está na tela, leia antes de autorizar";
        return (p.passos == 2 ? "Atenção. Isto não pode ser desfeito ou usa a internet. " : "") + t + ". Para recusar, diga não. Para autorizar, use a digital.";
    }

    /** Na dúvida, recusa: "não" ou "pare" em qualquer lugar da frase. */
    static boolean recusa(String falado) {
        return Interprete.normalizar(falado).matches("(?:.* )?(?:nao|nem|nunca|par(?:a|e|ar)|recus\\w*|cancel\\w*|neg(?:a|ar|o|ue|ado))(?: .*)?");
    }

    /** Só abre a janela da digital. Falar "sim" nunca autoriza. */
    static boolean querAutorizar(String falado) {
        return !recusa(falado) && Interprete.normalizar(falado).matches("(?:quantum )?(?:sim|pode|pode sim|sim pode|pode fazer|(?:sim |eu )?autoriz\\w*|(?:usar? )?(?:a )?digital|ok|isso)(?: por favor| quantum)?");
    }

    static boolean querOuvirDeNovo(String falado) { return Interprete.normalizar(falado).matches("(?:.* )?(?:repet\\w*|de novo|outra vez|leia|ler)(?: .*)?"); }

    /** O Flavio compara este código com o da janela do PC. É calculado igual em cadastrar-celular-guardiao.ps1. */
    static String codigo(String assina, String cifra) {
        String h = Protocolo.hex(Protocolo.sha256(("quantum-guardiao/cadastro/1\n" + assina + "\n" + cifra).getBytes(StandardCharsets.US_ASCII))).substring(0, 20);
        return h.replaceAll("(.{4})(?=.)", "$1 ");
    }

    static String abrir(JSONObject dados, PrivateKey chave) throws GeneralSecurityException, JSONException {
        if (!"qe/1".equals(dados.getString("f"))) throw new JSONException("formato");
        Base64.Decoder d = Base64.getUrlDecoder();
        Cipher rsa = Cipher.getInstance("RSA/ECB/OAEPWithSHA-256AndMGF1Padding");
        rsa.init(Cipher.DECRYPT_MODE, chave, new OAEPParameterSpec("SHA-256", "MGF1", MGF1ParameterSpec.SHA1, PSource.PSpecified.DEFAULT));
        Cipher aes = Cipher.getInstance("AES/GCM/NoPadding");
        aes.init(Cipher.DECRYPT_MODE, new SecretKeySpec(rsa.doFinal(d.decode(dados.getString("k"))), "AES"), new GCMParameterSpec(128, d.decode(dados.getString("iv"))));
        aes.updateAAD("qe/1".getBytes(StandardCharsets.US_ASCII));
        return new String(aes.doFinal(d.decode(dados.getString("c"))), StandardCharsets.UTF_8);
    }

    // ---------------------------------------------------------------- cofre do Android

    private static KeyStore cofre() throws GeneralSecurityException, IOException {
        KeyStore k = KeyStore.getInstance("AndroidKeyStore");
        k.load(null);
        return k;
    }

    static boolean temChaves() {
        try {
            KeyStore k = cofre();
            return k.containsAlias(ASSINA) && k.containsAlias(CIFRA);
        } catch (GeneralSecurityException | IOException e) {
            return false;
        }
    }

    /** Sempre do zero: cadastrar de novo aposenta as chaves antigas. Devolve só as partes públicas. */
    static JSONObject criarChaves() throws GeneralSecurityException, IOException, JSONException {
        apagarChaves();
        KeyGenParameterSpec.Builder a = new KeyGenParameterSpec.Builder(ASSINA, KeyProperties.PURPOSE_SIGN)
                .setAlgorithmParameterSpec(new ECGenParameterSpec("secp256r1")).setDigests(KeyProperties.DIGEST_SHA256)
                // Digital a cada assinatura; digital nova cadastrada no celular inutiliza a chave.
                .setUserAuthenticationRequired(true).setInvalidatedByBiometricEnrollment(true);
        if (android.os.Build.VERSION.SDK_INT >= 30) a.setUserAuthenticationParameters(0, KeyProperties.AUTH_BIOMETRIC_STRONG);
        KeyPairGenerator g = KeyPairGenerator.getInstance(KeyProperties.KEY_ALGORITHM_EC, "AndroidKeyStore");
        g.initialize(a.build());
        ECPublicKey p = (ECPublicKey) g.generateKeyPair().getPublic();
        g = KeyPairGenerator.getInstance(KeyProperties.KEY_ALGORITHM_RSA, "AndroidKeyStore");
        g.initialize(new KeyGenParameterSpec.Builder(CIFRA, KeyProperties.PURPOSE_DECRYPT).setKeySize(2048)
                .setDigests(KeyProperties.DIGEST_SHA256, KeyProperties.DIGEST_SHA1).setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_RSA_OAEP).build());
        return new JSONObject().put("assina", Protocolo.b64url(Protocolo.publicaCrua(p.getW().getAffineX(), p.getW().getAffineY())))
                .put("cifra", Protocolo.b64url(g.generateKeyPair().getPublic().getEncoded()));
    }

    static void apagarChaves() throws GeneralSecurityException, IOException {
        KeyStore k = cofre();
        k.deleteEntry(ASSINA);
        k.deleteEntry(CIFRA);
    }

    static PedidoDoPc receber(JSONObject pedido) throws GeneralSecurityException, IOException, JSONException {
        return PedidoDoPc.ler(abrir(pedido.getJSONObject("dados"), (PrivateKey) cofre().getKey(CIFRA, null)), pedido.getString("id"));
    }

    /** Ainda não assina: só a digital libera o uso. Falha se as digitais do celular mudaram. */
    static Signature preparar() throws GeneralSecurityException, IOException {
        Signature s = Signature.getInstance("SHA256withECDSA");
        s.initSign((PrivateKey) cofre().getKey(ASSINA, null));
        return s;
    }

    static String assinar(Signature liberada, PedidoDoPc p) throws GeneralSecurityException {
        liberada.update(p.paraAssinar());
        return Protocolo.b64url(Protocolo.derParaCrua(liberada.sign()));
    }
}
