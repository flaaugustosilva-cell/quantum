package br.quantum.assistente;

import android.content.Intent;
import android.service.voice.VoiceInteractionService;

/**
 * Faz o Android oferecer o QUANTUM como assistente padrão. O Android o liga junto com o celular, e ele religa a espera pela palavra,
 * só se o Flavio a deixou ligada. Este serviço não ouve nada.
 */
public final class ServicoAssistente extends VoiceInteractionService {
    @Override
    public void onReady() {
        super.onReady();
        VigiaVoz.conferir(this);
    }

    /** Outro app virou o assistente: a espera para junto. */
    @Override
    public void onShutdown() {
        stopService(new Intent(this, VigiaVoz.class));
        super.onShutdown();
    }
}
