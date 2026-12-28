package br.quantum.assistente;

import android.app.assist.AssistStructure;
import android.content.Intent;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.service.voice.VoiceInteractionSession;
import android.service.voice.VoiceInteractionSessionService;
import android.text.InputType;
import android.view.View;
import java.util.ArrayList;
import java.util.List;

/**
 * Quando o Flavio chama o assistente, o Android entrega o texto da tela que está aberta (menos nas telas protegidas).
 * O texto fica só na memória, sem ir a disco nem à internet, e a tela do QUANTUM abre para ele decidir o que perguntar.
 */
public final class ServicoSessao extends VoiceInteractionSessionService {
    private static final long ESPERA_MS = 1500;
    private static final int MAX_NOS = 5000;

    @Override
    public VoiceInteractionSession onNewSession(Bundle dados) { return new Sessao(this); }

    private static final class Sessao extends VoiceInteractionSession {
        private final Handler relogio = new Handler(Looper.getMainLooper());
        private final Runnable semTexto = () -> abrir(null);
        private boolean aberta;

        Sessao(android.content.Context c) { super(c); }

        @Override
        public void onPrepareShow(Bundle dados, int opcoes) {
            super.onPrepareShow(dados, opcoes);
            setUiEnabled(false);
        }

        @Override
        public void onShow(Bundle dados, int opcoes) {
            super.onShow(dados, opcoes);
            aberta = false;
            if ((opcoes & SHOW_WITH_ASSIST) == 0) abrir(null);
            else relogio.postDelayed(semTexto, ESPERA_MS);
        }

        @Override
        public void onHandleAssist(AssistState estado) {
            // Em tela dividida, vale só a janela em foco.
            if (aberta || !estado.isFocused()) return;
            AssistStructure e = estado.getAssistStructure();
            abrir(e == null ? null : new LeitorDeTela(getContext().getPackageName()).ler(e));
        }

        @Override
        public void onLockscreenShown() {
            relogio.removeCallbacks(semTexto);
            aberta = true;
            TextoDaTela.esquecer();
            hide();
        }

        @Override
        public void onHide() {
            relogio.removeCallbacks(semTexto);
            super.onHide();
        }

        private void abrir(TextoDaTela t) {
            if (aberta) return;
            aberta = true;
            relogio.removeCallbacks(semTexto);
            TextoDaTela.deixar(t);
            startAssistantActivity(new Intent(getContext(), TelaAssistente.class).setAction(TelaAssistente.ACAO_CHAMADO));
            finish();
        }
    }

    private static final class LeitorDeTela {
        private final List<String> partes = new ArrayList<>();
        private final String proprio;
        private int nos;

        LeitorDeTela(String proprio) { this.proprio = proprio; }

        TextoDaTela ler(AssistStructure e) {
            // A tela do próprio QUANTUM mostra memória, agenda e lembretes, que não vão para a IA.
            if (e.getActivityComponent() != null && proprio.equals(e.getActivityComponent().getPackageName())) return null;
            if (e.getActivityComponent() != null && Privacidade.appReservado(e.getActivityComponent().getPackageName())) return TextoDaTela.reservada();
            for (int i = 0; i < e.getWindowNodeCount(); i++) visitar(e.getWindowNodeAt(i).getRootViewNode(), 0);
            String app = e.getActivityComponent() == null ? "" : e.getActivityComponent().getPackageName();
            return TextoDaTela.montar(app.isEmpty() ? "da tela" : "da tela (" + app + ")", partes);
        }

        private void visitar(AssistStructure.ViewNode n, int fundo) {
            if (n == null || ++nos > MAX_NOS || fundo > 200 || n.getVisibility() != View.VISIBLE || n.isAssistBlocked() || senha(n.getInputType())) return;
            CharSequence t = n.getText();
            if (t == null || t.length() == 0) t = n.getContentDescription();
            if (t != null) partes.add(t.toString());
            for (int i = 0; i < n.getChildCount(); i++) visitar(n.getChildAt(i), fundo + 1);
        }

        private static boolean senha(int tipo) {
            int classe = tipo & InputType.TYPE_MASK_CLASS;
            int variacao = tipo & InputType.TYPE_MASK_VARIATION;
            return (classe == InputType.TYPE_CLASS_TEXT && (variacao == InputType.TYPE_TEXT_VARIATION_PASSWORD
                    || variacao == InputType.TYPE_TEXT_VARIATION_WEB_PASSWORD || variacao == InputType.TYPE_TEXT_VARIATION_VISIBLE_PASSWORD))
                    || (classe == InputType.TYPE_CLASS_NUMBER && variacao == InputType.TYPE_NUMBER_VARIATION_PASSWORD);
        }
    }
}
