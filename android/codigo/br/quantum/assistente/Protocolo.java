package br.quantum.assistente;

import java.math.BigInteger;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.Base64;

/** Partes puras do protocolo da ponte (assinatura QP2). Iguais às de ponte/worker.js e ferramentas/conta_pc.py. */
final class Protocolo {
    private Protocolo() {}

    static String hex(byte[] b) {
        StringBuilder s = new StringBuilder();
        for (byte x : b) s.append(Character.forDigit((x >> 4) & 15, 16)).append(Character.forDigit(x & 15, 16));
        return s.toString();
    }

    static byte[] sha256(byte[] b) {
        try {
            return MessageDigest.getInstance("SHA-256").digest(b);
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }

    static String b64url(byte[] b) { return Base64.getUrlEncoder().withoutPadding().encodeToString(b); }

    static byte[] fixo32(BigInteger n) {
        byte[] bruto = n.toByteArray();
        byte[] r = new byte[32];
        int pular = Math.max(0, bruto.length - 32);
        System.arraycopy(bruto, pular, r, 32 - (bruto.length - pular), bruto.length - pular);
        return r;
    }

    /** Chave pública no formato cru: 04 + X + Y (65 bytes). */
    static byte[] publicaCrua(BigInteger x, BigInteger y) {
        byte[] r = new byte[65];
        r[0] = 4;
        System.arraycopy(fixo32(x), 0, r, 1, 32);
        System.arraycopy(fixo32(y), 0, r, 33, 32);
        return r;
    }

    /** Converte a assinatura DER (o que o Android devolve) em r + s de 64 bytes (o que a ponte espera). */
    static byte[] derParaCrua(byte[] der) {
        if (der.length < 8 || der[0] != 0x30 || der[1] != der.length - 2 || der[2] != 2) throw new IllegalArgumentException("assinatura");
        int tr = der[3];
        int ps = 4 + tr;
        if (tr < 1 || ps + 2 > der.length || der[ps] != 2 || ps + 2 + der[ps + 1] != der.length) throw new IllegalArgumentException("assinatura");
        BigInteger r = new BigInteger(1, java.util.Arrays.copyOfRange(der, 4, ps));
        BigInteger s = new BigInteger(1, java.util.Arrays.copyOfRange(der, ps + 2, der.length));
        byte[] fim = new byte[64];
        System.arraycopy(fixo32(r), 0, fim, 0, 32);
        System.arraycopy(fixo32(s), 0, fim, 32, 32);
        return fim;
    }

    static String textoAssinado(String metodo, String caminho, String segundos, String nonce, String corpo) {
        return "qp2\n" + metodo + "\n" + caminho + "\n" + segundos + "\n" + nonce + "\n"
                + hex(sha256(corpo.getBytes(StandardCharsets.UTF_8)));
    }

    /** Só https com domínio, sem porta, usuário, consulta ou IP. Devolve o endereço limpo ou null. */
    static String enderecoValido(String t) {
        try {
            URI u = new URI(t.trim());
            String h = u.getHost();
            if (!"https".equalsIgnoreCase(u.getScheme()) || h == null || u.getUserInfo() != null || u.getPort() != -1
                    || u.getQuery() != null || u.getFragment() != null) return null;
            if (!h.matches("(?i)(?:[a-z0-9-]+\\.)+[a-z]{2,}")) return null;
            String p = u.getPath();
            if (p != null && !p.isEmpty() && !p.equals("/")) return null;
            return "https://" + h.toLowerCase(java.util.Locale.ROOT);
        } catch (java.net.URISyntaxException e) {
            return null;
        }
    }
}
