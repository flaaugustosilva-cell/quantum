package br.quantum.assistente;

import android.content.Context;
import android.util.AttributeSet;
import android.view.ViewStructure;
import android.widget.LinearLayout;

/** O conteúdo da tela do QUANTUM. Não entrega texto a nenhum assistente: ela mostra memória, agenda e notificações. */
public final class TelaReservada extends LinearLayout {
    public TelaReservada(Context c, AttributeSet a) { super(c, a); }

    @Override
    public void dispatchProvideStructure(ViewStructure e) {
        // De propósito sem super: nem este bloco nem o que está dentro dele entra no que o Android entrega ao assistente.
    }
}
