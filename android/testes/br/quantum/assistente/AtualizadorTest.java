package br.quantum.assistente;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;

import android.content.pm.PackageInfo;
import android.content.pm.Signature;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;
import org.robolectric.shadow.api.Shadow;
import org.robolectric.shadows.ShadowSigningInfo;

@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class AtualizadorTest {
    private static final String SHA = "a".repeat(64);

    private static String json(String versao, String nome, String arquivo, String sha) {
        return "{\"versao\":" + versao + ",\"nome\":\"" + nome + "\",\"arquivo\":\"" + arquivo + "\",\"sha256\":\"" + sha + "\"}";
    }

    private static PackageInfo pacote(String nome, long versao, String... chaves) {
        PackageInfo p = new PackageInfo();
        p.packageName = nome;
        p.setLongVersionCode(versao);
        p.signingInfo = Shadow.newInstanceOf(android.content.pm.SigningInfo.class);
        Signature[] s = new Signature[chaves.length];
        for (int i = 0; i < s.length; i++) s[i] = new Signature(chaves[i]);
        ((ShadowSigningInfo) Shadow.extract(p.signingInfo)).setSignatures(s);
        return p;
    }

    @Test public void anuncioSoNoFormatoCerto() {
        assertEquals("0.4", Atualizador.Versao.ler(json("4", "0.4", "QUANTUM-0.4.apk", SHA)).nome);
        assertNotNull(Atualizador.Versao.ler(json("4", "0.4.1", "QUANTUM-0.4.1.apk", SHA)));
        for (String ruim : new String[] {"", "[]", "<html>", json("0", "0.4", "QUANTUM-0.4.apk", SHA), json("4", "0.4", "../x.apk", SHA),
                json("4", "0.4", "https://mau.com/x.apk", SHA), json("4", "0.4/..", "QUANTUM-0.4/...apk", SHA), json("4", "0.4", "QUANTUM-0.4.apk", "abc")}) {
            assertNull(ruim, Atualizador.Versao.ler(ruim));
        }
    }

    @Test public void resultadoAusenteLiberaBuscaEMensagemAtrasadaNaoMudaOutraSessao() {
        Atualizador.terminar();
        try {
            assertTrue(Atualizador.iniciar());
            Atualizador.entregou(15);
            assertFalse(Atualizador.iniciar());
            org.robolectric.shadows.ShadowSystemClock.advanceBy(java.time.Duration.ofMillis(Atualizador.ESPERA_ANDROID_MS));
            assertFalse(Atualizador.emInstalacao());
            assertTrue(Atualizador.iniciar());
            Atualizador.entregou(16);
            new Atualizador.Resultado().onReceive(org.robolectric.RuntimeEnvironment.getApplication(),
                    new android.content.Intent().putExtra("sessao", 15));
            assertTrue(Atualizador.emInstalacao());
        } finally {
            Atualizador.terminar();
        }
    }

    @Test public void soAceitaMesmoAppMesmaChaveEMaisNovo() {
        PackageInfo atual = pacote("br.quantum.assistente", 3, "aa");
        assertTrue(Atualizador.aceito(pacote("br.quantum.assistente", 4, "aa"), atual, 4));
        assertFalse("outra chave", Atualizador.aceito(pacote("br.quantum.assistente", 4, "bb"), atual, 4));
        assertFalse("chave a mais", Atualizador.aceito(pacote("br.quantum.assistente", 4, "aa", "bb"), atual, 4));
        assertFalse("sem assinatura", Atualizador.aceito(pacote("br.quantum.assistente", 4), atual, 4));
        assertFalse("outro app", Atualizador.aceito(pacote("outro.app", 4, "aa"), atual, 4));
        assertFalse("mesma versão", Atualizador.aceito(pacote("br.quantum.assistente", 3, "aa"), atual, 3));
        assertFalse("versão diferente da anunciada", Atualizador.aceito(pacote("br.quantum.assistente", 5, "aa"), atual, 4));
        assertFalse("arquivo ilegível", Atualizador.aceito(null, atual, 4));
    }
}
